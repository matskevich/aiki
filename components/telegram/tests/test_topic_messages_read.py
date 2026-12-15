from types import SimpleNamespace
from unittest.mock import AsyncMock

import pytest
from mcp.server.fastmcp.exceptions import ToolError
from telethon.tl.types import PeerChannel
import mcp_server_read as read


@pytest.fixture
def topic_read(monkeypatch):
    peer = PeerChannel(123)
    entity = SimpleNamespace(forum=True, SUBCLASS_OF_ID=peer.SUBCLASS_OF_ID)
    # get_peer_id supports actual Telegram peer objects; attach forum to Channel-like stub
    monkeypatch.setattr('telethon.utils.get_peer_id', lambda value: getattr(value, 'channel_id', 123))
    manager = SimpleNamespace(
        _resolve_read_entity=AsyncMock(return_value=entity),
        _message_to_record=lambda msg: {'id': msg.id},
    )
    monkeypatch.setattr(read, 'ctx', SimpleNamespace(get_manager=AsyncMock(return_value=manager), client=object()))
    safe = AsyncMock()
    monkeypatch.setattr(read, 'safe_call', safe)
    return safe


def message(ident, root=399, peer=123, top=None):
    return SimpleNamespace(id=ident, peer_id=PeerChannel(peer),
        reply_to=SimpleNamespace(reply_to_msg_id=root, reply_to_top_id=top),
        message='body', media=None)


@pytest.mark.asyncio
async def test_exact_topic_rpc_and_service_root(topic_read):
    root = message(399)
    root.reply_to = None
    topic_read.return_value = SimpleNamespace(messages=[message(402, root=400, top=399), message(400), root])
    result = await read.tg_get_topic_messages('-100123', 399)
    assert [r['id'] for r in result['messages']] == [402, 400]
    assert result['page_message_count'] == 3
    request = topic_read.await_args.args[1]
    assert request.__class__.__name__ == 'GetRepliesRequest' and request.msg_id == 399
    assert topic_read.await_args.kwargs['operation_type'] == 'api'


@pytest.mark.asyncio
@pytest.mark.parametrize('bad', [message(402, root=500), message(402, peer=999)])
async def test_mismatch_rejected_not_empty(topic_read, bad):
    topic_read.return_value = SimpleNamespace(messages=[bad])
    with pytest.raises(ToolError):
        await read.tg_get_topic_messages('-100123', 399)


@pytest.mark.asyncio
async def test_rpc_failure_and_invalid_bound(topic_read):
    topic_read.side_effect = TimeoutError()
    with pytest.raises(ToolError):
        await read.tg_get_topic_messages('-100123', 399)
    topic_read.reset_mock()
    with pytest.raises(ToolError):
        await read.tg_get_topic_messages('-100123', 399, limit=201)
    topic_read.assert_not_awaited()
