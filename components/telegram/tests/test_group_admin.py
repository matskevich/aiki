import mcp_server_actions as actions
import pytest
from mcp_group_admin import CreatedGroupRegistry, peer_forms
from telethon.tl.types import Chat, ChatPhotoEmpty


def test_peer_forms():
    assert peer_forms(42, "channel") == ["-10042", "42"]
    assert peer_forms(42, "group") == ["-42", "42"]
    assert peer_forms(None, "group") == []


def test_registry_limit_and_delete(tmp_path):
    reg = CreatedGroupRegistry(tmp_path / "c.json", 2)
    assert reg.reserve_attempt("h1", now_ts=1000) == (True, None)
    forms = reg.record_created(
        {"success": True, "group_id": 7, "group_type": "channel", "title": "t"},
        "h1", now_ts=1000,
    )
    assert reg.allowed_targets() == {"7", "-1007"}
    assert reg.reserve_attempt("h2", now_ts=1001)[0] is True
    assert reg.reserve_attempt("h3", now_ts=1002)[0] is False
    # window rolls after 24h
    assert reg.check_daily_limit(now_ts=1000 + 86400 + 5)[0] is True
    reg.record_event(forms[0], "delete_created_group", "h4", deleted=True)
    assert reg.allowed_targets() == set()
    assert reg.find("7") is None


class _Client:
    def __init__(self, chat):
        self.chat = chat
        self.requests = []

    async def get_entity(self, entity):
        return self.chat


class _Manager:
    def __init__(self, chat):
        self.client = _Client(chat)

    async def _resolve_target_entity(self, group):
        return self.client.chat


class _Ctx:
    def __init__(self, manager):
        self.manager = manager

    async def get_manager(self):
        return self.manager


def _setup(monkeypatch, tmp_path, chat, created=True):
    reg = CreatedGroupRegistry(tmp_path / "created.json", 5)
    if created:
        reg.record_created(
            {"success": True, "group_id": chat.id, "group_type": "group", "title": chat.title},
            "h0",
        )
    manager = _Manager(chat)

    async def fake_safe_call(func, *args, **kwargs):
        if func is manager.client:
            req = args[0]
            manager.client.requests.append(type(req).__name__)
            if hasattr(req, "title"):
                chat.title = req.title
            return None
        return await func(*args)

    monkeypatch.setattr(actions, "SAFE_STARTUP_BLOCK_REASON", None)
    monkeypatch.setattr(actions, "ACTIONS_ENABLED", True)
    monkeypatch.setattr(actions, "REQUIRE_ALLOWLIST", True)
    monkeypatch.setattr(actions, "ALLOWED_TARGETS", {"other"})
    monkeypatch.setattr(actions, "REQUIRE_CONFIRMATION_TEXT", True)
    monkeypatch.setattr(actions, "CONFIRMATION_PHRASE", "confirm-test-action")
    monkeypatch.setattr(actions, "REQUIRE_APPROVAL_CODE", True)
    monkeypatch.setattr(actions, "APPROVAL_MIN_AGE_SEC", 0)
    monkeypatch.setattr(actions, "APPROVAL_FILE", tmp_path / "approvals.json")
    monkeypatch.setattr(actions, "IDEMPOTENCY_FILE", tmp_path / "idem.json")
    monkeypatch.setattr(actions, "CREATED_GROUPS", reg)
    monkeypatch.setattr(actions, "ctx", _Ctx(manager))
    monkeypatch.setattr(actions, "safe_call", fake_safe_call)
    return manager


def _chat(title="old"):
    return Chat(id=555, title=title, photo=ChatPhotoEmpty(), participants_count=1,
                date=None, version=1, creator=True)


@pytest.mark.asyncio
async def test_rename_created_group_flow(monkeypatch, tmp_path):
    chat = _chat()
    manager = _setup(monkeypatch, tmp_path, chat)
    preview = await actions.tg_rename_group(group="-555", expected_title="old", title="new")
    assert preview["success"] is True and preview["approval_code"]
    done = await actions.tg_rename_group(
        group="-555", expected_title="old", title="new", dry_run=False, confirm=True,
        confirmation_text="confirm-test-action", approval_code=preview["approval_code"],
    )
    assert done["success"] is True
    assert done["readback_title"] == "new"
    assert manager.client.requests == ["EditChatTitleRequest"]
    assert actions.CREATED_GROUPS.find("-555")["title"] == "new"


@pytest.mark.asyncio
async def test_rename_requires_expected_title(monkeypatch, tmp_path):
    _setup(monkeypatch, tmp_path, _chat("actual"))
    res = await actions.tg_rename_group(group="-555", expected_title="old", title="new")
    assert res["success"] is False
    assert res["current_title"] == "actual"


@pytest.mark.asyncio
async def test_rename_non_allowlisted_group_blocked(monkeypatch, tmp_path):
    _setup(monkeypatch, tmp_path, _chat(), created=False)
    res = await actions.tg_rename_group(group="-555", expected_title="old", title="new")
    assert res["success"] is False
    assert "TG_ACTIONS_ALLOWED_GROUPS" in res["error"]


@pytest.mark.asyncio
async def test_delete_only_created_groups(monkeypatch, tmp_path):
    _setup(monkeypatch, tmp_path, _chat(), created=False)
    monkeypatch.setattr(actions, "ALLOWED_TARGETS", {"-555"})
    res = await actions.tg_delete_created_group(group="-555", expected_title="old")
    assert res["success"] is False
    assert "Only groups created" in res["error"]


@pytest.mark.asyncio
async def test_delete_created_group_flow(monkeypatch, tmp_path):
    chat = _chat()
    manager = _setup(monkeypatch, tmp_path, chat)
    preview = await actions.tg_delete_created_group(group="-555", expected_title="old")
    assert preview["success"] is True
    done = await actions.tg_delete_created_group(
        group="-555", expected_title="old", dry_run=False, confirm=True,
        confirmation_text="confirm-test-action", approval_code=preview["approval_code"],
    )
    assert done["success"] is True
    assert manager.client.requests == ["DeleteChatRequest"]
    assert actions.CREATED_GROUPS.allowed_targets() == set()
    assert actions._check_target_allowed("-555")[0] is False
