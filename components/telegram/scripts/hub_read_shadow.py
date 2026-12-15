#!/usr/bin/env python3
"""tg-hub shadow: compare receiver read rpc with a direct read MCP. Logs diffs only.

Consumers are not switched. For each peer this reads the same bounded window
through the receiver socket (`get_messages` rpc) and through the existing read
MCP (`tg_get_messages`), then appends one JSON line per peer with counts,
latencies and differing message ids/fields. Message text is never logged; text
equality is compared by digest in memory.
"""

from __future__ import annotations

import argparse
import asyncio
import hashlib
import json
import os
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def _digest(text):
    return hashlib.sha256((text or "").encode("utf-8")).hexdigest()[:16]


def normalize_hub(record):
    return {
        "sender_id": record.get("sender_id"),
        "text": _digest(record.get("text")),
        "reply_to": record.get("reply_to_message_id"),
        "has_media": bool(record.get("has_media")),
        "edited": record.get("edited_at") is not None,
    }


def normalize_direct(record):
    return {
        "sender_id": record.get("from_id"),
        "text": _digest(record.get("text")),
        "reply_to": record.get("reply_to_msg_id"),
        "has_media": bool(record.get("has_media") or record.get("media_type")),
        "edited": record.get("edit_date") is not None,
    }


# Fields the direct read MCP does not expose in every version are compared
# only when both sides carry them.
OPTIONAL_DIRECT_FIELDS = {"edited", "has_media"}


def compare(hub_messages, direct_messages, direct_raw=None):
    """Return a content-free diff of two bounded windows of the same peer."""
    hub = {m["id"]: normalize_hub(m) for m in hub_messages}
    direct = {m["id"]: normalize_direct(m) for m in direct_messages}
    raw = {m["id"]: m for m in (direct_raw or direct_messages)}
    if hub and direct:
        # Compare the overlapping id range only: newest-first windows of equal
        # limit can legitimately shift by a message that arrived in between.
        low = max(min(hub), min(direct))
        high = min(max(hub), max(direct))
    else:
        low, high = 0, -1
    in_range = lambda ids: {i for i in ids if low <= i <= high}  # noqa: E731
    hub_ids, direct_ids = in_range(hub), in_range(direct)
    mismatch = {}
    for message_id in sorted(hub_ids & direct_ids):
        fields = []
        for field, value in hub[message_id].items():
            if field in OPTIONAL_DIRECT_FIELDS and not _direct_has(raw[message_id], field):
                continue
            if direct[message_id][field] != value:
                fields.append(field)
        if fields:
            mismatch[str(message_id)] = fields
    return {
        "hub_count": len(hub),
        "direct_count": len(direct),
        "overlap": [low, high] if high >= low else None,
        "missing_in_hub": sorted(direct_ids - hub_ids),
        "missing_in_direct": sorted(hub_ids - direct_ids),
        "field_mismatch": mismatch,
        "match": not (direct_ids ^ hub_ids) and not mismatch and bool(hub) == bool(direct),
    }


def _direct_has(record, field):
    if field == "edited":
        return "edit_date" in record
    if field == "has_media":
        return "has_media" in record or "media_type" in record
    return True


def load_bridge():
    import importlib.util

    spec = importlib.util.spec_from_file_location(
        "hub_shadow_bridge", ROOT / "scripts/tg_action_bridge.py"
    )
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


async def hub_window(socket_path, peer, limit):
    sys.path[:0] = [str(ROOT / "tganalytics"), str(ROOT)]
    from tganalytics.infra.event_socket import read_hub_rpc

    started = time.perf_counter()
    result = await read_hub_rpc(
        socket_path, "get_messages", {"peer": peer, "limit": limit}
    )
    return result, time.perf_counter() - started


def run(args):
    bridge = load_bridge()
    server = bridge.load_server_spec(Path(args.config).expanduser(), args.server)
    env = bridge.build_server_env(
        server.env,
        {"TG_SESSION_RUNTIME_PROFILE": "hub_shadow_direct"},
        runtime_mode="memory",
        runtime_profile=None,
    )
    log = Path(args.log).expanduser()
    log.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    lines = []
    with bridge.MCPStdioClient(server, env) as direct:
        for peer in args.peer:
            entry = {"observed_at": int(time.time()), "peer": peer, "limit": args.limit}
            hub, hub_s = asyncio.run(hub_window(args.socket, peer, args.limit))
            entry["hub_s"] = round(hub_s, 3)
            started = time.perf_counter()
            try:
                result = direct.call_tool(
                    "tg_get_messages", {"group": str(peer), "limit": args.limit}
                )
            except Exception as exc:  # noqa: BLE001 - provider text may be private
                result = {"error": "direct_read_failed", "error_type": type(exc).__name__}
            entry["direct_s"] = round(time.perf_counter() - started, 3)
            if not isinstance(result, dict):
                result = {"error": "direct_read_failed", "error_type": "non_dict"}
            if hub.get("error") or result.get("error"):
                entry.update(match=False, hub_error=hub.get("error"),
                             direct_error=result.get("error"))
            else:
                entry.update(compare(hub["messages"], result.get("messages", [])))
            lines.append(entry)
    with log.open("a", encoding="utf-8") as handle:
        for entry in lines:
            handle.write(json.dumps(entry, sort_keys=True) + "\n")
    os.chmod(log, 0o600)
    summary = {
        "peers": len(lines),
        "matched": sum(1 for e in lines if e.get("match")),
        "hub_s_max": max((e["hub_s"] for e in lines), default=None),
        "direct_s_max": max((e["direct_s"] for e in lines), default=None),
    }
    print(json.dumps(summary))
    return 0 if summary["matched"] == summary["peers"] else 2


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--socket", required=True)
    parser.add_argument("--config", required=True, help="codex config.toml or .mcp.json")
    parser.add_argument("--server", default="tgmcp_read")
    parser.add_argument("--peer", required=True, action="append", type=int)
    parser.add_argument("--limit", type=int, default=20)
    parser.add_argument("--log", required=True)
    args = parser.parse_args()
    if not 1 <= args.limit <= 100 or len(args.peer) > 20:
        parser.error("bounded shadow: limit 1..100, at most 20 peers")
    os.umask(0o077)
    raise SystemExit(run(args))


if __name__ == "__main__":
    main()
