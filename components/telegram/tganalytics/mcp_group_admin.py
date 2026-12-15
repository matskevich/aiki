"""Owner-created private groups: creation policy, dynamic allowlist and admin tools.

Policy (owner decision, 2026-12-15): creating a private group with ANY title is
allowed. The new title does not need to be in ``TG_ACTIONS_ALLOWED_GROUPS``; the
normal dry_run -> approval_code -> confirm flow, a daily creation limit and local
receipts still apply. The created group's ids are added to a local dynamic
allowlist so follow-up guarded actions (rename, add member, send, delete) work
without editing env. The dynamic allowlist lives in the local state dir, never in
the repository.
"""

from __future__ import annotations

import os
import time
from pathlib import Path
from typing import Any

from mcp_actions_policy import normalize_target
from mcp_actions_state import load_json_dict, update_json_dict

MAX_TITLE_LEN = 128
MAX_RECEIPTS = 500
DAY_SEC = 24 * 3600


def daily_limit_from_env(env: Any = None) -> int:
    raw = (env or os.environ).get("TG_ACTIONS_CREATE_GROUP_DAILY_LIMIT", "5")
    try:
        return max(0, int(raw))
    except ValueError:
        return 5


def peer_forms(group_id: Any, group_type: str) -> list[str]:
    """All identifier spellings an agent may pass for this group."""
    try:
        raw = abs(int(group_id))
    except (TypeError, ValueError):
        return []
    if raw <= 0:
        return []
    forms = {str(raw)}
    if group_type == "channel":
        forms.add(f"-100{raw}")
    else:
        forms.add(f"-{raw}")
    return sorted(forms)


class CreatedGroupRegistry:
    """Local JSON registry of groups created through ActionMCP."""

    def __init__(self, path: Path, daily_limit: int):
        self.path = Path(path)
        self.daily_limit = int(daily_limit)

    # ---- reads -------------------------------------------------------------
    def _state(self) -> dict[str, Any]:
        return load_json_dict(self.path)

    def groups(self) -> dict[str, dict[str, Any]]:
        groups = self._state().get("groups", {})
        return groups if isinstance(groups, dict) else {}

    def allowed_targets(self) -> set[str]:
        allowed: set[str] = set()
        for record in self.groups().values():
            if not isinstance(record, dict) or record.get("status") == "deleted":
                continue
            for form in record.get("forms", []) or []:
                allowed.add(normalize_target(form))
        return allowed

    def find(self, target: str) -> dict[str, Any] | None:
        normalized = normalize_target(target)
        for record in self.groups().values():
            if not isinstance(record, dict) or record.get("status") == "deleted":
                continue
            if normalized in {normalize_target(f) for f in record.get("forms", [])}:
                return record
        return None

    def attempts_last_day(self, now_ts: float | None = None) -> int:
        now_ts = time.time() if now_ts is None else now_ts
        receipts = self._state().get("receipts", [])
        return sum(
            1
            for item in receipts
            if isinstance(item, dict)
            and item.get("action") == "create_private_group"
            and item.get("phase") == "attempt"
            and now_ts - float(item.get("ts", 0)) < DAY_SEC
        )

    def check_daily_limit(self, now_ts: float | None = None) -> tuple[bool, str | None, int]:
        used = self.attempts_last_day(now_ts)
        remaining = max(0, self.daily_limit - used)
        if remaining <= 0:
            return (
                False,
                f"Daily private group creation limit reached ({self.daily_limit}/24h). "
                "Raise TG_ACTIONS_CREATE_GROUP_DAILY_LIMIT locally only with owner approval.",
                0,
            )
        return True, None, remaining

    # ---- writes ------------------------------------------------------------
    def _append_receipt(self, state: dict[str, Any], receipt: dict[str, Any]) -> None:
        receipts = state.get("receipts")
        if not isinstance(receipts, list):
            receipts = []
        receipts.append(receipt)
        state["receipts"] = receipts[-MAX_RECEIPTS:]

    def reserve_attempt(self, action_hash: str, now_ts: float | None = None) -> tuple[bool, str | None]:
        """Atomically check the daily limit and record an attempt receipt."""
        now_ts = time.time() if now_ts is None else now_ts

        def mutate(state: dict[str, Any]) -> tuple[bool, str | None]:
            receipts = state.get("receipts", [])
            used = sum(
                1
                for item in receipts
                if isinstance(item, dict)
                and item.get("action") == "create_private_group"
                and item.get("phase") == "attempt"
                and now_ts - float(item.get("ts", 0)) < DAY_SEC
            )
            if used >= self.daily_limit:
                return (
                    False,
                    f"Daily private group creation limit reached ({self.daily_limit}/24h).",
                )
            self._append_receipt(
                state,
                {
                    "action": "create_private_group",
                    "phase": "attempt",
                    "action_hash": action_hash,
                    "ts": int(now_ts),
                },
            )
            return True, None

        return update_json_dict(self.path, mutate)

    def record_created(
        self, result: dict[str, Any], action_hash: str, now_ts: float | None = None
    ) -> list[str]:
        now_ts = time.time() if now_ts is None else now_ts
        group_type = str(result.get("group_type") or "group")
        forms = peer_forms(result.get("group_id"), group_type)

        def mutate(state: dict[str, Any]) -> list[str]:
            if forms:
                groups = state.get("groups")
                if not isinstance(groups, dict):
                    groups = {}
                groups[forms[0]] = {
                    "group_id": result.get("group_id"),
                    "group_type": group_type,
                    "kind": result.get("kind"),
                    "title": result.get("group_title") or result.get("title"),
                    "forms": forms,
                    "status": "active",
                    "created_at": int(now_ts),
                    "action_hash": action_hash,
                }
                state["groups"] = groups
            self._append_receipt(
                state,
                {
                    "action": "create_private_group",
                    "phase": "result",
                    "success": bool(result.get("success")) and bool(forms),
                    "action_hash": action_hash,
                    "group_forms": forms,
                    "ts": int(now_ts),
                },
            )
            return forms

        return update_json_dict(self.path, mutate)

    def record_event(
        self,
        target: str,
        action: str,
        action_hash: str,
        *,
        title: str | None = None,
        deleted: bool = False,
        success: bool = True,
        now_ts: float | None = None,
    ) -> None:
        now_ts = time.time() if now_ts is None else now_ts
        normalized = normalize_target(target)

        def mutate(state: dict[str, Any]) -> None:
            groups = state.get("groups", {})
            if isinstance(groups, dict) and success:
                for record in groups.values():
                    if not isinstance(record, dict):
                        continue
                    if normalized in {normalize_target(f) for f in record.get("forms", [])}:
                        if title is not None:
                            record["title"] = title
                        if deleted:
                            record["status"] = "deleted"
                            record["deleted_at"] = int(now_ts)
            self._append_receipt(
                state,
                {
                    "action": action,
                    "phase": "result",
                    "success": bool(success),
                    "action_hash": action_hash,
                    "target": normalized,
                    "ts": int(now_ts),
                },
            )

        update_json_dict(self.path, mutate)


def _entity_peer_id(entity: Any) -> str:
    from telethon import utils

    return str(utils.get_peer_id(entity))


def register_actions(api: dict[str, Any]):
    """Register rename/delete tools for owner-created groups on the ActionMCP server."""

    def registry() -> CreatedGroupRegistry:
        return api["CREATED_GROUPS"]

    async def _resolve_owned_group(group: str):
        from telethon.tl.types import Channel, Chat

        manager = await api["ctx"].get_manager()
        entity = await manager._resolve_target_entity(group)
        if isinstance(entity, Channel):
            if entity.broadcast:
                return None, None, "Target is a broadcast channel, not a group"
            group_type = "channel"
        elif isinstance(entity, Chat):
            group_type = "group"
        else:
            return None, None, "Target must be a group"
        return manager, (entity, group_type), None

    @api["mcp"].tool()
    async def tg_rename_group(
        group: str,
        expected_title: str,
        title: str,
        dry_run: bool = True,
        confirm: bool = False,
        confirmation_text: str = "",
        approval_code: str = "",
    ) -> dict:
        """Rename an allowlisted group (incl. ones created via tg_create_private_group).

        Pass the exact numeric id and the current title. Same dry_run ->
        approval_code -> confirm flow. Independent readback of the new title is
        returned; unknown outcomes require readback before any retry.
        """
        from telethon.tl.functions.channels import EditTitleRequest
        from telethon.tl.functions.messages import EditChatTitleRequest

        group = str(group or "").strip()
        new_title = str(title or "").strip()
        expected = str(expected_title or "").strip()
        if not group or not expected or not 0 < len(new_title) <= MAX_TITLE_LEN:
            return api["_blocked"]("group, expected_title and title (1..128 chars) required")
        if new_title == expected:
            return api["_blocked"]("title is unchanged")
        can_run, error = api["_check_action_preconditions"](
            group, dry_run=dry_run, confirm=confirm, confirmation_text=confirmation_text
        )
        if not can_run:
            return api["_blocked"](error or "preconditions failed")
        action_hash = api["_hash_payload"](
            {
                "action": "rename_group",
                "target": normalize_target(group),
                "expected_title": expected,
                "title": new_title,
            }
        )
        ok, error, meta = api["_approval_gate"](
            action_hash=action_hash, dry_run=dry_run, approval_code=approval_code
        )
        if not ok:
            return api["_blocked"](error or "approval blocked")
        try:
            manager, resolved, error = await _resolve_owned_group(group)
        except Exception as exc:
            return api["_blocked"](f"Could not resolve group: {exc}")
        if error:
            return api["_blocked"](error)
        entity, group_type = resolved
        current = str(getattr(entity, "title", "") or "")
        if current != expected:
            return api["_blocked"](
                "Current title differs from expected_title; read the group again",
                current_title=current,
            )
        base = {
            "action": "rename_group",
            "dry_run": dry_run,
            "target": group,
            "peer_id": _entity_peer_id(entity),
            "group_type": group_type,
            "expected_title": expected,
            "title": new_title,
            "action_hash": action_hash,
            "confirmation_text_required": api["CONFIRMATION_PHRASE"]
            if api["REQUIRE_CONFIRMATION_TEXT"]
            else None,
        }
        if dry_run:
            return {"success": True, **base, **(meta or {})}
        duplicate, retry = api["_check_recent_duplicate"](action_hash)
        if duplicate:
            return {"success": False, "duplicate_blocked": True, "retry_after_sec": retry,
                    "reconciliation_required": True, "action_hash": action_hash}
        api["_mark_action_executed"](action_hash)
        try:
            if group_type == "channel":
                request = EditTitleRequest(channel=entity, title=new_title)
            else:
                request = EditChatTitleRequest(chat_id=entity.id, title=new_title)
            await api["safe_call"](manager.client, request, operation_type="group_msg", max_retries=0)
            fresh = await api["safe_call"](manager.client.get_entity, entity)
            readback = str(getattr(fresh, "title", "") or "")
            verified = readback == new_title
        except Exception as exc:
            registry().record_event(group, "rename_group", action_hash, success=False)
            return {"success": False, **base, "error": str(exc), "reconciliation_required": True}
        registry().record_event(
            group, "rename_group", action_hash, title=readback if verified else None,
            success=verified,
        )
        return {"success": verified, **base, "readback_title": readback,
                "read_back_verified": verified, "reconciliation_required": not verified}

    @api["mcp"].tool()
    async def tg_delete_created_group(
        group: str,
        expected_title: str,
        dry_run: bool = True,
        confirm: bool = False,
        confirmation_text: str = "",
        approval_code: str = "",
    ) -> dict:
        """Delete a group that THIS ActionMCP created (registry + creator check).

        Irreversible for everyone in it. Only groups recorded by
        tg_create_private_group are eligible; any other group is refused.
        """
        from telethon.tl.functions.channels import DeleteChannelRequest
        from telethon.tl.functions.messages import DeleteChatRequest

        group = str(group or "").strip()
        expected = str(expected_title or "").strip()
        if not group or not expected:
            return api["_blocked"]("group and expected_title required")
        record = registry().find(group)
        if record is None:
            return api["_blocked"]("Only groups created via tg_create_private_group can be deleted")
        can_run, error = api["_check_action_preconditions"](
            group, dry_run=dry_run, confirm=confirm, confirmation_text=confirmation_text
        )
        if not can_run:
            return api["_blocked"](error or "preconditions failed")
        action_hash = api["_hash_payload"](
            {"action": "delete_created_group", "target": normalize_target(group),
             "expected_title": expected}
        )
        ok, error, meta = api["_approval_gate"](
            action_hash=action_hash, dry_run=dry_run, approval_code=approval_code
        )
        if not ok:
            return api["_blocked"](error or "approval blocked")
        try:
            manager, resolved, error = await _resolve_owned_group(group)
        except Exception as exc:
            return api["_blocked"](f"Could not resolve group: {exc}")
        if error:
            return api["_blocked"](error)
        entity, group_type = resolved
        if not getattr(entity, "creator", False):
            return api["_blocked"]("Actor is not the creator of this group")
        current = str(getattr(entity, "title", "") or "")
        if current != expected:
            return api["_blocked"]("Current title differs from expected_title",
                                   current_title=current)
        participants = getattr(entity, "participants_count", None)
        base = {
            "action": "delete_created_group",
            "dry_run": dry_run,
            "target": group,
            "peer_id": _entity_peer_id(entity),
            "group_type": group_type,
            "title": current,
            "participants_count": participants,
            "action_hash": action_hash,
            "confirmation_text_required": api["CONFIRMATION_PHRASE"]
            if api["REQUIRE_CONFIRMATION_TEXT"]
            else None,
        }
        if dry_run:
            return {"success": True, **base, **(meta or {})}
        duplicate, retry = api["_check_recent_duplicate"](action_hash)
        if duplicate:
            return {"success": False, "duplicate_blocked": True, "retry_after_sec": retry,
                    "reconciliation_required": True, "action_hash": action_hash}
        api["_mark_action_executed"](action_hash)
        try:
            if group_type == "channel":
                request = DeleteChannelRequest(channel=entity)
            else:
                request = DeleteChatRequest(chat_id=entity.id)
            await api["safe_call"](manager.client, request, operation_type="join", max_retries=0)
        except Exception as exc:
            registry().record_event(group, "delete_created_group", action_hash, success=False)
            return {"success": False, **base, "error": str(exc), "reconciliation_required": True}
        registry().record_event(group, "delete_created_group", action_hash, deleted=True)
        return {"success": True, **base, "independent_readback_required": True}

    api["tg_rename_group"] = tg_rename_group
    api["tg_delete_created_group"] = tg_delete_created_group
    return tg_rename_group, tg_delete_created_group
