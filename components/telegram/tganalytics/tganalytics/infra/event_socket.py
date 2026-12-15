"""Local bounded event wait: wakes on receiver notification, never polls Telegram."""

from __future__ import annotations

import asyncio
import contextlib
import json
import os
import stat
from pathlib import Path

from .peer_subscription import PeerSubscriptionError, username_hint


class _Reply(Exception):
    def __init__(self, result):
        super().__init__("reply")
        self.result = result


async def read_event_socket(
    path: str, after_seq: int = 0, limit: int = 20, timeout_seconds: int = 0
) -> dict:
    if not 0 <= timeout_seconds <= 50 or after_seq < 0 or not 1 <= limit <= 100:
        raise ValueError("invalid event request")
    try:
        reader, writer = await asyncio.wait_for(
            asyncio.open_unix_connection(path, limit=1048576), 2
        )
        try:
            writer.write(
                json.dumps(
                    {
                        "after_seq": after_seq,
                        "limit": limit,
                        "timeout_seconds": timeout_seconds,
                    }
                ).encode()
                + b"\n"
            )
            await writer.drain()
            data = await asyncio.wait_for(reader.readline(), timeout_seconds + 3)
            if not data:
                raise ValueError("receiver disconnected")
            return json.loads(data)
        finally:
            writer.close()
            await writer.wait_closed()
    except (OSError, asyncio.TimeoutError):
        return {"error": "event_receiver_unavailable"}


READ_RPC_METHODS = {"get_messages"}


def read_rpc_args(name, params):
    """Validate one read rpc. Only bounded history reads; nothing writes."""
    if name not in READ_RPC_METHODS or not isinstance(params, dict):
        raise ValueError("invalid_request")
    allowed = {"peer", "limit", "min_id", "max_id", "offset_id"}
    if set(params) - allowed or "peer" not in params:
        raise ValueError("invalid_request")
    clean = {"peer": params["peer"], "limit": params.get("limit", 20)}
    for key in ("min_id", "max_id", "offset_id"):
        clean[key] = params.get(key, 0)
    if any(type(value) is not int for value in clean.values()):
        raise ValueError("invalid_request")
    if clean["peer"] == 0 or not 1 <= clean["limit"] <= 100:
        raise ValueError("invalid_request")
    if any(not 0 <= clean[key] < 2**31 for key in ("min_id", "max_id", "offset_id")):
        raise ValueError("invalid_request")
    return clean


async def read_hub_rpc(path: str, name: str, params: dict, timeout_seconds: int = 15) -> dict:
    """Call the receiver's read rpc (tg-hub shadow). Unavailable is explicit, never empty."""
    read_rpc_args(name, params)
    try:
        reader, writer = await asyncio.wait_for(
            asyncio.open_unix_connection(path, limit=4 * 1048576), 2
        )
        try:
            writer.write(json.dumps({"rpc": name, "params": params}).encode() + b"\n")
            await writer.drain()
            data = await asyncio.wait_for(reader.readline(), timeout_seconds)
            if not data:
                raise ValueError("receiver disconnected")
            return json.loads(data)
        finally:
            writer.close()
            with contextlib.suppress(ConnectionError):
                await writer.wait_closed()
    except (OSError, asyncio.TimeoutError):
        return {"error": "event_receiver_unavailable"}


class EventSocket:
    def __init__(
        self,
        spool,
        transport_connected=None,
        subscribe=None,
        *,
        outgoing_sender_id=None,
        subscribe_hint=None,
        read_rpc=None,
    ):
        self.spool = spool
        # Optional tg-hub read rpc: async (name, clean_params) -> dict.
        self.read_rpc = read_rpc
        self.changed = asyncio.Condition()
        self.transport_connected = transport_connected
        self.subscribe = subscribe
        self.subscribe_hint = subscribe_hint
        if outgoing_sender_id is not None and outgoing_sender_id != spool.account_id:
            raise ValueError("outgoing account mismatch")
        self.outgoing_sender_id = outgoing_sender_id
        self.ready = False
        self.waiters = 0

    @property
    def ready(self):
        return self._ready and (
            self.transport_connected is None or self.transport_connected()
        )

    @ready.setter
    def ready(self, value):
        self._ready = value

    async def append(self, payload):
        async with self.changed:
            inserted = self.spool.append(payload)
            if inserted:
                self.changed.notify_all()
        return inserted

    async def handle(self, reader, writer):
        phase = "admission"
        try:
            if self.waiters >= 32:
                raise PeerSubscriptionError("waiter_capacity", phase)
            self.waiters += 1
            try:
                phase = "request_read"
                line = await asyncio.wait_for(reader.readline(), 3)
                phase = "request_validation"
                args = json.loads(line)
                if not isinstance(args, dict):
                    raise ValueError("invalid_request")
                if "rpc" in args:
                    phase = "read_rpc"
                    result = await self._handle_read_rpc(args)
                    raise _Reply(result)
                after, limit, timeout = (
                    args.get("after_seq", 0),
                    args.get("limit", 20),
                    args.get("timeout_seconds", 0),
                )
                if (
                    any(type(x) is not int for x in (after, limit, timeout))
                    or after < 0
                    or not 1 <= limit <= 100
                    or not 0 <= timeout <= 50
                ):
                    raise ValueError("invalid_request")
                hint = args.get("username_hint")
                if hint is not None:
                    hint = username_hint(hint)
                    if "add_peer" not in args or self.subscribe_hint is None:
                        raise ValueError("invalid_request")
                if "add_peer" in args:
                    peer = args["add_peer"]
                    if type(peer) is not int or peer == 0:
                        raise ValueError("invalid_request")
                    if self.subscribe is None or not self.ready:
                        raise PeerSubscriptionError(
                            "subscription_unavailable", "admission"
                        )
                    phase = "subscription"
                    try:
                        # Keep the existing one-argument callback compatible.
                        async with asyncio.timeout(8):
                            if hint is None:
                                await self.subscribe(peer)
                            else:
                                await self.subscribe_hint(peer, username_hint=hint)
                    except PeerSubscriptionError:
                        raise
                    except asyncio.TimeoutError:
                        raise PeerSubscriptionError(
                            "subscription_timeout", phase
                        ) from None
                    except Exception:
                        raise PeerSubscriptionError(
                            "peer_subscription_failed", phase
                        ) from None
                phase = "event_wait"
                async with self.changed:
                    result = self.spool.read(after, limit)
                    if (
                        not result.get("events")
                        and not result.get("error")
                        and timeout
                        and self.ready
                    ):
                        try:
                            await asyncio.wait_for(
                                self.changed.wait_for(
                                    lambda: (
                                        bool(
                                            self.spool.read(after, limit).get("events")
                                        )
                                        or not self.ready
                                    )
                                ),
                                timeout,
                            )
                        except asyncio.TimeoutError:
                            pass
                        result = self.spool.read(after, limit)
                    result["receiver_ready"] = self.ready
                    result["account_id"] = self.spool.account_id
                    result["peer_ids"] = sorted(self.spool.peers)
                    result["dynamic_peers"] = self.subscribe is not None
                    result["username_bootstrap"] = self.subscribe_hint is not None
                    if self.outgoing_sender_id is not None:
                        result["outgoing_sender_id"] = self.outgoing_sender_id
            finally:
                self.waiters -= 1
        except _Reply as reply:
            result = reply.result
        except PeerSubscriptionError as exc:
            result = {
                "error": "invalid_event_request",
                "reason_code": exc.reason_code,
                "phase": exc.phase,
            }
        except asyncio.TimeoutError:
            result = {
                "error": "invalid_event_request",
                "reason_code": "request_timeout",
                "phase": phase,
            }
        except (ValueError, TypeError, asyncio.LimitOverrunError):
            result = {
                "error": "invalid_event_request",
                "reason_code": "invalid_argument",
                "phase": phase,
            }
        try:
            writer.write(json.dumps(result, ensure_ascii=False).encode() + b"\n")
            await writer.drain()
        except ConnectionError:
            pass  # A cancelled bounded wait can close before its reply is ready.
        finally:
            writer.close()
            with contextlib.suppress(ConnectionError):
                await writer.wait_closed()

    async def _handle_read_rpc(self, args):
        if set(args) - {"rpc", "params"}:
            raise ValueError("invalid_request")
        name = args["rpc"]
        params = read_rpc_args(name, args.get("params", {}))
        if self.read_rpc is None or not self.ready:
            return {"error": "read_rpc_unavailable", "rpc": name,
                    "receiver_ready": self.ready}
        if params["peer"] not in self.spool.peers:
            # Shadow scope: only peers already granted to this receiver.
            return {"error": "peer_not_granted", "rpc": name}
        try:
            async with asyncio.timeout(12):
                result = await self.read_rpc(name, params)
        except asyncio.TimeoutError:
            return {"error": "read_rpc_timeout", "rpc": name}
        except Exception as exc:
            # Provider exception text can carry message bodies; return the class only.
            return {"error": "read_rpc_failed", "rpc": name,
                    "error_type": type(exc).__name__}
        result.update(rpc=name, source="hub", account_id=self.spool.account_id,
                      receiver_ready=self.ready)
        return result

    async def start(self, path: Path):
        # Exclusive receiver lock must already be held by caller.
        if path.exists():
            if not stat.S_ISSOCK(path.stat().st_mode):
                raise ValueError("event socket path exists and is not a socket")
            path.unlink()
        server = await asyncio.start_unix_server(self.handle, str(path), limit=4096)
        os.chmod(path, 0o600)
        return server
