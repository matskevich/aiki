"""tg-hub step 2: bounded read rpc on the receiver socket (shadow only)."""
import asyncio
import importlib.util
import json
from datetime import datetime, timezone
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import AsyncMock

import pytest
from telethon.tl.types import PeerChannel, PeerUser

from tganalytics.infra.event_socket import EventSocket, read_hub_rpc, read_rpc_args
from tganalytics.infra.event_spool import EventSpool

ROOT = Path(__file__).parents[1]


def load(name, rel):
    spec = importlib.util.spec_from_file_location(name, ROOT / rel)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def msg(mid, text="hi", peer=PeerUser(10), media=None, sender=10, out=False):
    return SimpleNamespace(
        id=mid, message=text, media=media, peer_id=peer, sender_id=sender, out=out,
        date=datetime(2026, 12, 15, tzinfo=timezone.utc), edit_date=None,
        reply_to_msg_id=None,
    )


async def serve(tmp_path, read_rpc, ready=True, peers=(10,)):
    spool = EventSpool(tmp_path / "spool.sqlite", 1, set(peers))
    service = EventSocket(spool, read_rpc=read_rpc)
    service.ready = ready
    server = await service.start(tmp_path / "events.sock")
    return spool, service, server


async def close(spool, server):
    server.close()
    await server.wait_closed()
    spool.close()


@pytest.mark.asyncio
async def test_rpc_reads_granted_peer_through_callback(tmp_path):
    calls = []

    async def read_rpc(name, params):
        calls.append((name, params))
        return {"count": 1, "messages": [{"id": 5, "text": "x"}]}

    spool, service, server = await serve(tmp_path, read_rpc)
    try:
        result = await read_hub_rpc(str(tmp_path / "events.sock"), "get_messages",
                                    {"peer": 10, "limit": 5})
    finally:
        await close(spool, server)
    assert result["source"] == "hub" and result["account_id"] == 1
    assert result["messages"] == [{"id": 5, "text": "x"}]
    assert calls == [("get_messages", {"peer": 10, "limit": 5, "min_id": 0,
                                       "max_id": 0, "offset_id": 0})]
    assert service.waiters == 0


@pytest.mark.asyncio
async def test_rpc_refuses_ungranted_peer_disabled_and_not_ready(tmp_path):
    read_rpc = AsyncMock()
    spool, service, server = await serve(tmp_path, read_rpc)
    sock = str(tmp_path / "events.sock")
    try:
        assert (await read_hub_rpc(sock, "get_messages", {"peer": 99}))["error"] == "peer_not_granted"
        service.ready = False
        assert (await read_hub_rpc(sock, "get_messages", {"peer": 10}))["error"] == "read_rpc_unavailable"
        service.ready, service.read_rpc = True, None
        assert (await read_hub_rpc(sock, "get_messages", {"peer": 10}))["error"] == "read_rpc_unavailable"
    finally:
        await close(spool, server)
    read_rpc.assert_not_called()


@pytest.mark.asyncio
async def test_rpc_rejects_unknown_methods_and_arguments(tmp_path):
    spool, service, server = await serve(tmp_path, AsyncMock())
    sock = tmp_path / "events.sock"

    async def raw(payload):
        reader, writer = await asyncio.open_unix_connection(str(sock))
        writer.write(json.dumps(payload).encode() + b"\n")
        await writer.drain()
        data = await reader.readline()
        writer.close()
        return json.loads(data)

    try:
        for payload in (
            {"rpc": "send_message", "params": {"peer": 10}},
            {"rpc": "get_messages", "params": {"peer": 10, "limit": 101}},
            {"rpc": "get_messages", "params": {"peer": 10, "text": "x"}},
            {"rpc": "get_messages", "params": {"peer": "10"}},
            {"rpc": "get_messages", "params": {"peer": 10}, "add_peer": 20},
        ):
            result = await raw(payload)
            assert result["reason_code"] == "invalid_argument", payload
    finally:
        await close(spool, server)
    with pytest.raises(ValueError):
        read_rpc_args("get_messages", {"peer": 10, "min_id": -1})


@pytest.mark.asyncio
async def test_rpc_failure_is_typed_and_never_leaks_provider_text(tmp_path):
    async def read_rpc(name, params):
        raise RuntimeError("PRIVATE_MESSAGE_BODY")

    spool, service, server = await serve(tmp_path, read_rpc)
    try:
        result = await read_hub_rpc(str(tmp_path / "events.sock"), "get_messages", {"peer": 10})
    finally:
        await close(spool, server)
    assert result == {"error": "read_rpc_failed", "rpc": "get_messages",
                      "error_type": "RuntimeError"}


@pytest.mark.asyncio
async def test_event_wait_still_works_with_rpc_enabled(tmp_path):
    spool, service, server = await serve(tmp_path, AsyncMock())
    try:
        reader, writer = await asyncio.open_unix_connection(str(tmp_path / "events.sock"))
        writer.write(b'{"after_seq": 0}\n')
        await writer.drain()
        result = json.loads(await reader.readline())
        writer.close()
    finally:
        await close(spool, server)
    assert result["peer_ids"] == [10] and "events" in result


@pytest.mark.asyncio
async def test_unavailable_socket_is_explicit(tmp_path):
    result = await read_hub_rpc(str(tmp_path / "missing.sock"), "get_messages", {"peer": 10})
    assert result == {"error": "event_receiver_unavailable"}


@pytest.mark.asyncio
async def test_receiver_hub_read_filters_service_and_checks_peer():
    receiver = load("hub_receiver", "scripts/telegram_event_receiver.py")
    rows = [msg(3), msg(2, text="", media=None), msg(1, text="", media=object())]
    client = SimpleNamespace(get_messages=AsyncMock(return_value=rows))

    async def safe(fn, *args, operation_type, **kwargs):
        assert operation_type == "api"
        return await fn(*args, **kwargs)

    params = {"peer": 10, "limit": 3, "min_id": 0, "max_id": 0, "offset_id": 0}
    result = await receiver.hub_read(client, safe, "get_messages", params)
    assert [m["id"] for m in result["messages"]] == [3, 1]
    assert "kind" not in result["messages"][0] and "chat_id" not in result["messages"][0]
    client.get_messages.assert_awaited_once_with(10, limit=3, min_id=0, max_id=0, offset_id=0)

    client.get_messages = AsyncMock(return_value=[msg(4, peer=PeerChannel(77))])
    with pytest.raises(ValueError):
        await receiver.hub_read(client, safe, "get_messages", params)
    with pytest.raises(ValueError):
        await receiver.hub_read(client, safe, "send_message", params)


def test_shadow_compare_reports_ids_and_fields_without_text():
    shadow = load("hub_shadow", "scripts/hub_read_shadow.py")
    hub = [
        {"id": 12, "sender_id": 1, "text": "SECRET-A", "reply_to_message_id": None, "has_media": False},
        {"id": 11, "sender_id": 1, "text": "SECRET-B", "reply_to_message_id": None, "has_media": False},
        {"id": 10, "sender_id": 2, "text": "same", "reply_to_message_id": 3, "has_media": False},
    ]
    direct = [
        {"id": 13, "from_id": 1, "text": "newer", "reply_to_msg_id": None, "has_media": False},
        {"id": 12, "from_id": 1, "text": "SECRET-A", "reply_to_msg_id": None, "has_media": False},
        {"id": 10, "from_id": 2, "text": "changed", "reply_to_msg_id": 3, "has_media": False},
    ]
    diff = shadow.compare(hub, direct)
    assert diff["overlap"] == [10, 12]
    assert diff["missing_in_direct"] == [11] and diff["missing_in_hub"] == []
    assert diff["field_mismatch"] == {"10": ["text"]} and diff["match"] is False
    assert "SECRET" not in json.dumps(diff)
    same = shadow.compare(hub[:1], direct[1:2])
    assert same["match"] is True
