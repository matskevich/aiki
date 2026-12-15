"""TG_SESSION_RUNTIME_MODE=memory: no per-process session files, auth key in RAM only."""
import os
import sqlite3
from pathlib import Path

os.environ.setdefault("TG_API_ID", "1")
os.environ.setdefault("TG_API_HASH", "testhash")

import pytest
from telethon.sessions import MemorySession, SQLiteSession

from tganalytics.infra import tele_client

KEY = bytes(range(256))


def _real_session(path: Path, with_entities: bool = True) -> Path:
    """Write a source session with Telethon's own SQLiteSession schema."""
    session = SQLiteSession(str(path.with_suffix("")))
    session.set_dc(2, "149.154.167.51", 443)
    from telethon.crypto import AuthKey

    session.auth_key = AuthKey(data=KEY)
    if with_entities:
        session._execute(
            "insert or replace into entities values (?,?,?,?,?,?)",
            42, 777, "someone", None, "Some One", 0,
        )
    session.save()
    session.close()
    return path


def _snapshot(directory: Path) -> dict:
    return {
        p.name: p.stat().st_mtime_ns for p in directory.rglob("*") if p.is_file()
    }


@pytest.fixture
def memory_mode(monkeypatch, tmp_path):
    monkeypatch.setattr(tele_client, "SESSION_RUNTIME_MODE", "memory")
    monkeypatch.setattr(tele_client, "AUTH_BOOTSTRAP_ENABLED", False)
    monkeypatch.setattr(tele_client, "SESSION_RUNTIME_DIR", tmp_path / "runtime")
    monkeypatch.setattr(tele_client, "_clients_by_path", {})
    monkeypatch.setattr(tele_client, "_runtime_session_files", set())
    monkeypatch.setattr(tele_client, "_client", None)
    captured = {}

    class DummyClient:
        def __init__(self, session, api_id, api_hash, **kwargs):
            captured.setdefault("sessions", []).append(session)
            captured["kwargs"] = kwargs

    monkeypatch.setattr(tele_client, "GuardedTelegramClient", DummyClient)
    return captured


def test_build_memory_session_loads_key_dc_and_entities(tmp_path):
    source = _real_session(tmp_path / "acct_ro.session")
    session = tele_client.build_memory_session(source)
    assert isinstance(session, MemorySession)
    assert session.auth_key.key == KEY
    assert (session.dc_id, session.server_address, session.port) == (2, "149.154.167.51", 443)
    assert session.get_entity_rows_by_id(42) == (42, 777)
    assert session.get_entity_rows_by_username("someone") == (42, 777)


def test_build_memory_session_never_writes_source(tmp_path):
    source = _real_session(tmp_path / "acct_ro.session")
    before = _snapshot(tmp_path)
    os.chmod(source, 0o400)  # a write attempt would raise
    try:
        tele_client.build_memory_session(source)
    finally:
        os.chmod(source, 0o600)
    assert _snapshot(tmp_path) == before


def test_build_memory_session_supports_legacy_five_column_schema(tmp_path):
    source = tmp_path / "legacy.session"
    with sqlite3.connect(source) as conn:
        conn.execute("create table version (version integer primary key)")
        conn.execute("insert into version values (7)")
        conn.execute(
            "create table sessions (dc_id integer primary key, server_address text,"
            " port integer, auth_key blob, takeout_id integer)"
        )
        conn.execute("insert into sessions values (4, '149.154.167.91', 443, ?, null)", (KEY,))
    session = tele_client.build_memory_session(source)
    assert session.auth_key.key == KEY and session.dc_id == 4


def test_build_memory_session_rejects_unauthorized_source(tmp_path):
    source = tmp_path / "empty.session"
    SQLiteSession(str(source.with_suffix(""))).close()
    with pytest.raises(ValueError):
        tele_client.build_memory_session(source)


def test_get_client_for_session_memory_creates_no_runtime_files(memory_mode, tmp_path):
    source = _real_session(tmp_path / "acct_ro.session")
    before = _snapshot(tmp_path)

    client = tele_client.get_client_for_session(str(source))
    again = tele_client.get_client_for_session(str(source))

    assert client is again
    session = memory_mode["sessions"][0]
    assert isinstance(session, MemorySession) and session.auth_key.key == KEY
    assert _snapshot(tmp_path) == before
    assert not (tmp_path / "runtime").exists()


def test_get_client_memory_mode(memory_mode, monkeypatch, tmp_path):
    source = _real_session(tmp_path / "acct_ro.session")
    monkeypatch.setattr(tele_client, "session_path", str(source.with_suffix("")))
    tele_client.get_client()
    assert isinstance(memory_mode["sessions"][0], MemorySession)
    assert not (tmp_path / "runtime").exists()


def test_memory_identity_is_per_process_and_virtual(memory_mode, tmp_path):
    source = _real_session(tmp_path / "acct_ro.session")
    target = tele_client.describe_session_target(str(source))
    assert target["mode"] == "memory"
    assert target["source_session_file"] == str(source.resolve())
    effective = Path(target["effective_session_file"])
    assert effective != source.resolve()
    assert f"__mem{os.getpid()}" in effective.name
    assert not tele_client._RUNTIME_COPY_RE.search(effective.name)
    assert not effective.exists()


def test_unauthorized_source_falls_back_to_copy(memory_mode, tmp_path, monkeypatch):
    monkeypatch.setattr(tele_client, "_acquire_session_lock", lambda *_: None)
    source = tmp_path / "empty.session"
    SQLiteSession(str(source.with_suffix(""))).close()
    tele_client.get_client_for_session(str(source))
    session = memory_mode["sessions"][0]
    assert isinstance(session, str) and "__pid" in session


def test_auth_bootstrap_never_uses_memory(memory_mode, tmp_path, monkeypatch):
    monkeypatch.setattr(tele_client, "AUTH_BOOTSTRAP_ENABLED", True)
    source = _real_session(tmp_path / "acct.session")
    target = tele_client.describe_session_target(str(source))
    assert target["effective_session_file"] == str(source.resolve())


def test_missing_source_uses_direct_path(memory_mode, tmp_path):
    source = tmp_path / "new.session"
    target = tele_client.describe_session_target(str(source))
    assert target["effective_session_file"] == str(source.resolve())


def test_copy_flag_still_available(monkeypatch, tmp_path):
    monkeypatch.setattr(tele_client, "SESSION_RUNTIME_MODE", "copy")
    monkeypatch.setattr(tele_client, "SESSION_RUNTIME_DIR", tmp_path / "runtime")
    source = _real_session(tmp_path / "acct_ro.session")
    target = tele_client.describe_session_target(str(source))
    assert "__pid" in target["effective_session_file"]


def test_read_server_defaults_to_memory():
    text = (Path(__file__).resolve().parents[1] / "tganalytics/mcp_server_read.py").read_text()
    assert 'os.environ.setdefault("TG_SESSION_RUNTIME_MODE", "memory")' in text
