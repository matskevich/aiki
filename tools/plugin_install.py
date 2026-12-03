"""Install/update an isolated aiki wheel; keep one launcher and private state."""

import argparse
import fcntl
import hashlib
import json
import os
import re
import shlex
import shutil
import subprocess
import sysconfig
import tempfile
import venv
import zipfile
from contextlib import contextmanager
from pathlib import Path
from urllib.parse import urljoin, urlsplit
from urllib.request import HTTPRedirectHandler, build_opener

MODULES = {"__init__.py", "aiki_plugin.py", "capabilities.py", "capability_service.py", "mcp_server.py", "codex_mcp.py"}
OPTIONAL_MODULES = {"aiki_host.py"}
MAX_WHEEL = 5 * 1024 * 1024


def write(path, value):
    fd, temporary = tempfile.mkstemp(prefix=".aiki-", dir=path.parent)
    try:
        with os.fdopen(fd, "w") as stream:
            json.dump(value, stream, indent=2)
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temporary, path)
    finally:
        if os.path.exists(temporary):
            os.unlink(temporary)


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None


def read_source(source, maximum):
    url = urlsplit(source)
    if not url.scheme:
        if Path(source).stat().st_size > maximum:
            raise ValueError("artifact_too_large")
        return Path(source).read_bytes()
    if url.scheme != "https" or url.username or url.password or url.query or url.fragment:
        raise ValueError("use_https_without_credentials_or_query")
    with build_opener(NoRedirect()).open(source, timeout=30) as response:
        body = response.read(maximum + 1)
    if len(body) > maximum:
        raise ValueError("artifact_too_large")
    return body


def channel(source):
    value = json.loads(read_source(source, 64 * 1024))
    if set(value) != {"schema_version", "version", "wheel", "sha256"} or value["schema_version"] != 1:
        raise ValueError("unsupported_channel")
    if not re.fullmatch(r"[a-zA-Z0-9._+-]{1,80}", value["version"]):
        raise ValueError("invalid_release_version")
    if not re.fullmatch(r"[0-9a-f]{64}", value["sha256"]):
        raise ValueError("invalid_digest")
    if not isinstance(value["wheel"], str) or not value["wheel"]:
        raise ValueError("invalid_wheel_source")
    if urlsplit(source).scheme:
        target = urljoin(source, value["wheel"])
        if urlsplit(target).netloc != urlsplit(source).netloc:
            raise ValueError("cross_origin_wheel_refused")
    else:
        if urlsplit(value["wheel"]).scheme:
            raise ValueError("local_channel_requires_local_wheel")
        target = str((Path(source).parent / value["wheel"]).resolve())
    value["resolved_wheel"] = target
    return value


def inspect_wheel(path):
    with zipfile.ZipFile(path) as archive:
        names = archive.namelist()
        if len(set(names)) != len(names) or sum(i.file_size for i in archive.infolist()) > MAX_WHEEL:
            raise ValueError("invalid_wheel_contents")
        actual = set()
        metadata = []
        for name in names:
            parts = name.split("/")
            if (re.fullmatch(r"agent_connectors/skills/[a-z0-9]+(?:-[a-z0-9]+)*/SKILL\.md", name)
                    or name == "agent_connectors/skills/attention-and-authority/references/messaging-targets.md"):
                continue
            if len(parts) != 2 or parts[1] in {"", ".", ".."}:
                raise ValueError("unexpected_wheel_path")
            if parts[0] == "agent_connectors" and parts[1] in MODULES | OPTIONAL_MODULES:
                actual.add(parts[1])
            elif re.fullmatch(r"aiki_plugin-[a-zA-Z0-9._+]+\.dist-info", parts[0]):
                if parts[1] not in {"METADATA", "WHEEL", "entry_points.txt", "RECORD"}:
                    raise ValueError("unexpected_wheel_metadata")
                if parts[1] == "METADATA":
                    metadata.append(archive.read(name).decode())
            else:
                raise ValueError("wheel_outside_reviewed_plugin_boundary")
        if not MODULES <= actual or len(metadata) != 1 or "\nName: aiki-plugin\n" not in "\n" + metadata[0]:
            raise ValueError("incomplete_plugin_wheel")


@contextmanager
def locked(home):
    home.mkdir(parents=True, exist_ok=True, mode=0o700)
    with (home / "installation.lock").open("a") as lock:
        os.chmod(lock.name, 0o600)
        fcntl.flock(lock, fcntl.LOCK_EX)
        yield


def point(home, target):
    temporary = home / ".current-new"
    temporary.unlink(missing_ok=True)
    temporary.symlink_to(target, target_is_directory=True)
    os.replace(temporary, home / "current")


def recover_activation(home):
    journal = home / "activation.json"
    if not journal.exists():
        return
    transition = json.loads(journal.read_text())
    active = str((home / "current").resolve()) if (home / "current").exists() else None
    if active == transition["after"]["current"]:
        write(home / "installation.json", transition["after"])
    elif active == transition["before"].get("current"):
        if transition["before"]:
            write(home / "installation.json", transition["before"])
        else:
            (home / "installation.json").unlink(missing_ok=True)
    else:
        raise ValueError("activation_requires_reconciliation")
    journal.unlink()


def activate(home, before, after):
    write(home / "activation.json", {"before": before, "after": after})
    point(home, Path(after["current"]))
    write(home / "installation.json", after)
    (home / "activation.json").unlink()


def install(home, source, digest, *, offline=False):
    if not re.fullmatch(r"[0-9a-f]{64}", digest):
        raise ValueError("invalid_digest")
    data = read_source(source, MAX_WHEEL)
    if hashlib.sha256(data).hexdigest() != digest:
        raise ValueError("artifact_digest_mismatch")
    name = Path(urlsplit(source).path).name
    if not re.fullmatch(r"aiki_plugin-[a-zA-Z0-9._+]+-py3-none-any\.whl", name):
        raise ValueError("invalid_wheel_filename")
    with locked(home), tempfile.TemporaryDirectory(prefix="aiki-package-") as temporary:
        recover_activation(home)
        wheel = Path(temporary) / name
        wheel.write_bytes(data)
        inspect_wheel(wheel)
        releases = home / "releases"
        releases.mkdir(exist_ok=True, mode=0o700)
        target = releases / digest
        if not (target / "accepted.json").is_file():
            if target.exists():
                shutil.rmtree(target)
            try:
                venv.EnvBuilder(with_pip=True, symlinks=True).create(target)
                # offline mode explicitly reuses only the operator interpreter's dependency installation.
                command = [str(target / "bin/python"), "-m", "pip", "install", "--disable-pip-version-check"]
                if offline:
                    command.extend(["--no-index", "--no-deps"])
                environment = {"PATH": os.environ.get("PATH", "/usr/bin:/bin"), "HOME": temporary,
                               "PYTHONNOUSERSITE": "1", "LANG": "C.UTF-8"}
                subprocess.run(command + [str(wheel)], env=environment, capture_output=True, check=True, timeout=180)
                if offline:
                    site = json.loads(subprocess.check_output(
                        [str(target / "bin/python"), "-I", "-c",
                         "import json,sysconfig; print(json.dumps(sysconfig.get_path('purelib')))"],
                        env=environment, timeout=15))
                    dependencies = sorted({sysconfig.get_path("purelib"), sysconfig.get_path("platlib")})
                    (Path(site) / "aiki-offline-dependencies.pth").write_text("\n".join(dependencies) + "\n")
                subprocess.run([str(target / "bin/python"), "-I", "-m", "agent_connectors.aiki_plugin",
                                "--home", str(home), "init"], env=environment, capture_output=True,
                               check=True, timeout=30)
                write(target / "accepted.json", {"sha256": digest, "state_schema": 1})
            except BaseException:
                shutil.rmtree(target, ignore_errors=True)
                raise
        prior = (home / "current").resolve() if (home / "current").exists() else None
        receipt = json.loads((home / "installation.json").read_text()) if (home / "installation.json").exists() else {}
        (home / "bin").mkdir(exist_ok=True, mode=0o700)
        launcher = home / "bin/aiki"
        script = "#!/bin/sh\nexec " + shlex.quote(str(home / "current/bin/python")) + \
                 " -I -m agent_connectors.aiki_plugin \"$@\"\n"
        fd, staging_launcher = tempfile.mkstemp(prefix=".launcher-", dir=launcher.parent)
        try:
            with os.fdopen(fd, "w") as stream:
                stream.write(script)
                stream.flush()
                os.fsync(stream.fileno())
            os.chmod(staging_launcher, 0o700)
            os.replace(staging_launcher, launcher)
        finally:
            if os.path.exists(staging_launcher):
                os.unlink(staging_launcher)
        if prior != target:
            after = {"previous": str(prior) if prior else None, "current": str(target),
                     "sha256": digest, "state_schema": 1}
            activate(home, receipt, after)
    return {"plugin": "aiki", "launcher": str(launcher), "sha256": digest,
            "state_preserved": True, "running_clients": "existing process retained; new process uses selected release"}


def main(argv=None):
    os.umask(0o077)
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--home", type=Path, default=Path.home() / ".local/share/aiki")
    parser.add_argument("--offline", action="store_true", help="use interpreter's installed dependencies; no index")
    sub = parser.add_subparsers(dest="command", required=True)
    direct = sub.add_parser("install")
    direct.add_argument("--wheel", required=True)
    direct.add_argument("--sha256", required=True)
    subscribe = sub.add_parser("subscribe")
    subscribe.add_argument("--channel", required=True, help="trusted local file or HTTPS release channel")
    sub.add_parser("update")
    sub.add_parser("rollback")
    args = parser.parse_args(argv)
    home = args.home.expanduser().resolve()
    try:
        if args.command == "rollback":
            with locked(home):
                recover_activation(home)
                receipt = json.loads((home / "installation.json").read_text())
                previous = Path(receipt["previous"])
                if previous.parent != home / "releases" or not (previous / "accepted.json").is_file():
                    raise ValueError("previous_release_unavailable")
                after = {**receipt, "current": str(previous), "previous": receipt["current"],
                         "sha256": json.loads((previous / "accepted.json").read_text())["sha256"]}
                activate(home, receipt, after)
            result = {"rolled_back": True, "state_preserved": True}
        elif args.command == "install":
            result = install(home, args.wheel, args.sha256, offline=args.offline)
        else:
            source = args.channel if args.command == "subscribe" else json.loads((home / "channel.json").read_text())["source"]
            if not urlsplit(source).scheme:
                source = str(Path(source).expanduser().resolve())
            release = channel(source)
            result = install(home, release["resolved_wheel"], release["sha256"], offline=args.offline)
            with locked(home):
                write(home / "channel.json", {"source": source})
            result["channel_version"] = release["version"]
        print(json.dumps(result))
    except Exception:  # noqa: BLE001 - never echo private transport/configuration or installer output
        parser.exit(1, "aiki install: operation failed; inspect local installation state before retry\n")


if __name__ == "__main__":
    main()
