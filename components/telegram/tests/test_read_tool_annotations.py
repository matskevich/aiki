"""Read-server tools must declare readOnlyHint so annotation-gated clients import them."""
import asyncio

LOCAL_STATE_TOOLS = {"tg_use_session", "tg_download_media"}


def test_read_tools_declare_read_only_hint():
    import mcp_server_read as server

    tools = asyncio.run(server.mcp.list_tools())
    names = {tool.name for tool in tools}
    assert LOCAL_STATE_TOOLS <= names
    missing = sorted(tool.name for tool in tools if tool.name not in LOCAL_STATE_TOOLS
                     and not (tool.annotations and tool.annotations.readOnlyHint is True))
    assert missing == []
    for tool in tools:
        if tool.name in LOCAL_STATE_TOOLS:
            assert not (tool.annotations and tool.annotations.readOnlyHint is True)
