# SPDX-License-Identifier: Apache-2.0
"""The suite's only way to reach a mesh registry: an HTTP transport (stdlib `urllib`) or an in-process adapter, the
target's test credentials from the environment, and a small `Cell` helper for the member-token routes.

Nothing here knows about any particular deployment. Every value comes from the environment (see README "Configure").
"""
from __future__ import annotations

import importlib
import json
import os
import time
import urllib.error
import urllib.request
from dataclasses import dataclass, field
from typing import Any, Callable

from . import crypto

ENV_BASE_URL = "A4SX_CONF_BASE_URL"
ENV_ADAPTER = "A4SX_CONF_ADAPTER"
ENV_MESH_ID = "A4SX_CONF_MESH_ID"
ENV_JOIN_KEY = "A4SX_CONF_JOIN_KEY"
ENV_JOIN_KEY_B = "A4SX_CONF_JOIN_KEY_B"
ENV_SESSION = "A4SX_CONF_SESSION"
ENV_SESSION_B = "A4SX_CONF_SESSION_B"
ENV_TIMEOUT = "A4SX_CONF_TIMEOUT_S"

#: The credential names an adapter (or the environment) provides, and what each one is (README "Configure").
CREDENTIALS = {
    "mesh_id": (ENV_MESH_ID, "the test mesh (`msh_…`): person A and person B are active members"),
    "join_key": (ENV_JOIN_KEY, "person A's instance-capable `mesh:join` key (a pairing key, or one pinned to the "
                               "test mesh)"),
    "join_key_b": (ENV_JOIN_KEY_B, "optional: person B's instance-capable `mesh:join` key in the same mesh"),
    "session": (ENV_SESSION, "optional: an account session of person A (a fresh browser sign-in, H, exercises the "
                             "most; any session works)"),
    "session_b": (ENV_SESSION_B, "optional: an account session of person B"),
}


class Response:
    def __init__(self, status: int, headers: dict[str, str], body: bytes):
        self.status = status
        self.headers = {k.lower(): v for k, v in headers.items()}
        self.body = body

    def json(self) -> Any:
        return json.loads(self.body or b"null")

    @property
    def code(self) -> str | None:
        """The §6.1 error code, or None when the answer carries no envelope."""
        try:
            return self.json()["error"]["code"]
        except Exception:  # noqa: BLE001
            return None

    @property
    def details(self) -> dict[str, Any]:
        try:
            return self.json()["error"].get("details") or {}
        except Exception:  # noqa: BLE001
            return {}

    def __repr__(self) -> str:
        return f"<{self.status} {self.body[:300]!r}>"


class HttpTransport:
    """Plain HTTP(S) to a base URL. No redirects are followed, no proxy from the environment is used."""

    def __init__(self, base_url: str, timeout: float = 40.0):
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout
        self._opener = urllib.request.build_opener(urllib.request.ProxyHandler({}), _NoRedirect())

    def request(self, method: str, path: str, headers: dict[str, str], body: bytes | None) -> Response:
        req = urllib.request.Request(self.base_url + path, data=body, method=method, headers=headers)
        try:
            with self._opener.open(req, timeout=self.timeout) as r:
                return Response(r.status, dict(r.headers), r.read())
        except urllib.error.HTTPError as e:
            return Response(e.code, dict(e.headers or {}), e.read() or b"")

    def close(self) -> None:
        pass


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *a, **kw):  # noqa: ANN002, ANN003
        return None


@dataclass
class Target:
    transport: Any
    creds: dict[str, str] = field(default_factory=dict)
    label: str = ""

    def close(self) -> None:
        close = getattr(self.transport, "close", None)
        if close:
            close()


def load_target(env: dict[str, str] | None = None) -> Target | None:
    """The target from the environment: an adapter (`module:callable`, returning an object with `request(method,
    path, headers, body)` and optionally `credentials` and `close()`), or a base URL. None when neither is set."""
    env = dict(os.environ if env is None else env)
    creds = {k: env[v] for k, (v, _) in CREDENTIALS.items() if env.get(v)}
    spec = env.get(ENV_ADAPTER)
    if spec:
        mod, _, attr = spec.partition(":")
        factory: Callable[[], Any] = getattr(importlib.import_module(mod), attr or "make")
        t = factory()
        creds = {**dict(getattr(t, "credentials", {}) or {}), **creds}
        return Target(t, creds, label=f"adapter {spec}")
    base = env.get(ENV_BASE_URL)
    if base:
        return Target(HttpTransport(base, float(env.get(ENV_TIMEOUT) or 40)), creds, label=base)
    return None


class Api:
    """JSON requests against the target."""

    def __init__(self, target: Target):
        self.t = target

    def request(self, method: str, path: str, *, headers: dict[str, str] | None = None, json_body: Any = None,
                raw: bytes | None = None) -> Response:
        hdr = dict(headers or {})
        body = raw
        if json_body is not None and raw is None:
            body = json.dumps(json_body).encode()
        if body is not None:
            hdr.setdefault("content-type", "application/json")
        hdr.setdefault("accept", "application/json")
        return self.t.transport.request(method, path, hdr, body)

    def get(self, path: str, **kw: Any) -> Response:
        return self.request("GET", path, **kw)


def bearer(tok: str) -> dict[str, str]:
    return {"authorization": f"Bearer {tok}"}


class Cell:
    """One instance in the test mesh: its key, registration, member token and the member-token routes (§4.3, §5.6,
    §5.7, §5.8)."""

    _n = 0

    def __init__(self, api: Api, join_key: str, mesh_id: str, name: str | None = None):
        Cell._n += 1
        self.api, self.join_key, self.mesh_id = api, join_key, mesh_id
        self.name = name or f"conf-{os.getpid() % 10000}-{Cell._n}-{int(time.time()) % 100000}"
        self.key = crypto.InstanceKey()
        self.instance_id: str | None = None
        self.instance: dict[str, Any] | None = None
        self.token: str | None = None
        self.minted_at = 0.0
        self.seq = 0

    # -- registration and credential -------------------------------------------------------------------------------
    def register(self, **over: Any) -> Response:
        path = f"/meshes/{self.mesh_id}/instances"
        r = self.api.request("POST", path, headers=bearer(self.join_key),
                             json_body=self.key.registration_body(path, name=self.name, **over))
        if r.status in (200, 201):
            self.instance = r.json()["instance"]
            self.instance_id = self.instance["instance_id"]
        return r

    def mint(self, **pop_kw: Any) -> Response:
        path = f"/meshes/{self.mesh_id}/credential"
        body = json.dumps({"instance_id": self.instance_id}).encode()
        hdr = {**bearer(self.join_key), "a4sx-mesh-pop": self.key.pop("POST", path, body, iid=self.instance_id,
                                                                       **pop_kw)}
        r = self.api.request("POST", path, headers=hdr, raw=body)
        if r.status == 200:
            self.token, self.minted_at = r.json()["member_token"], time.time()
        return r

    def fresh_token(self) -> str:
        if self.token is None or time.time() - self.minted_at > 300:      # §4.4: a proxy refreshes about every 5 min
            r = self.mint()
            assert r.status == 200, r
        return self.token  # type: ignore[return-value]

    # -- member-token routes -----------------------------------------------------------------------------------------
    def mt(self, method: str, suffix: str, body: Any = None, *, query: str = "", token: str | None = None,
           raw: bytes | None = None, pop: str | None = None, pop_kw: dict[str, Any] | None = None,
           headers: dict[str, str] | None = None) -> Response:
        """A member-token request: `Authorization: Bearer <member token>` and an `A4sx-Mesh-PoP` over exactly this
        method, path, query and body (§4.3)."""
        path = f"/meshes/{self.mesh_id}{suffix}" + (f"?{query}" if query else "")
        data = raw if raw is not None else (json.dumps(body).encode() if body is not None else b"")
        tok = token if token is not None else self.fresh_token()
        hdr = {**bearer(tok), **(headers or {})}
        hdr["a4sx-mesh-pop"] = pop if pop is not None else self.key.pop(method, path, data, iid=self.instance_id,
                                                                         **(pop_kw or {}))
        return self.api.request(method, path, headers=hdr, raw=data if data else None)

    def publish(self, *, seq: int | None = None, retry_429: bool = True, **fields: Any) -> Response:
        """`PUT …/peers/self` with the minimal record (§2.6) plus `fields`. A `429 rate_limited` (1 publish per
        instance per 10 s, §14) is waited out and retried once."""
        if seq is None:
            self.seq += 1
            seq = self.seq
        rec = {"presence": "online", "candidates": [], "relay_for_mesh": False, "seq": seq, **fields}
        rec = {k: v for k, v in rec.items() if v is not _DROP}
        r = self.mt("PUT", "/peers/self", rec)
        if r.status == 429 and retry_429:
            wait = min(float(r.details.get("retry_after_s") or r.headers.get("retry-after") or 10), 15.0)
            time.sleep(wait + 0.2)
            r = self.mt("PUT", "/peers/self", rec)
        return r

    def peers(self, query: str = "") -> Response:
        return self.mt("GET", "/peers", query=query)

    def revocations(self, query: str = "") -> Response:
        return self.mt("GET", "/revocations", query=query)

    def delete(self) -> Response | None:
        """Remove the instance (§5.6, own instance with the key that registered it)."""
        if not self.instance_id:
            return None
        return self.api.request("DELETE", f"/meshes/{self.mesh_id}/instances/{self.instance_id}",
                                headers=bearer(self.join_key))


#: Leave a field of the default record out of a publish: `cell.publish(presence=DROP)`.
_DROP = object()
DROP = _DROP
