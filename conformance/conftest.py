# SPDX-License-Identifier: Apache-2.0
"""Fixtures and reporting of the a4sx mesh conformance suite.

* The target comes from the environment (`_lib/client.py`, README "Configure"): a base URL, or an in-process adapter.
  Without one, every online test is skipped with the reason and the offline tests (vectors, suite hygiene) still run.
* Every test carries `@pytest.mark.req("<id>")` naming requirements of `_lib/reqs.py`; collection refuses a test
  without one, or with an unknown id.
* The results go to JSON (`--conf-results PATH` or `A4SX_CONF_RESULTS`): one entry per test and one per requirement,
  with its spec section (README "Results").
"""
from __future__ import annotations

import datetime as dt
import json
import os
import pathlib
from typing import Any, Callable

import pytest

from conformance._lib import client as C
from conformance._lib import reqs as R
from conformance._lib.util import CellFactory

HERE = pathlib.Path(__file__).resolve().parent
SUITE_VERSION = "0.1.0"
_RESULTS: dict[str, dict[str, Any]] = {}
_OBSERVED: dict[str, Any] = {}
_ORDER: list[str] = []


def pytest_addoption(parser):
    parser.addoption("--conf-results", default=None, help="write the conformance results as JSON to this path")


def pytest_configure(config):
    config.addinivalue_line("markers", "req(*ids): the requirement ids (conformance/_lib/reqs.py) a test checks")


def _req_ids(item) -> list[str]:
    out: list[str] = []
    for m in item.iter_markers("req"):
        out.extend(m.args)
    return out


def pytest_collection_modifyitems(config, items):
    bad = []
    for it in items:
        if HERE not in pathlib.Path(str(it.fspath)).resolve().parents:
            continue
        ids = _req_ids(it)
        if not ids:
            bad.append(f"{it.nodeid}: no @pytest.mark.req")
        bad.extend(f"{it.nodeid}: unknown requirement {i}" for i in ids if i not in R.BY_ID)
    if bad:
        raise pytest.UsageError("conformance: " + "; ".join(bad))


# --- results -----------------------------------------------------------------------------------------------------------
def pytest_runtest_logreport(report):
    item = _RESULTS.get(report.nodeid)
    if item is None:
        return
    if report.when == "call" or (report.when == "setup" and report.outcome != "passed") \
            or (report.when == "teardown" and report.outcome == "failed"):
        if hasattr(report, "wasxfail"):
            outcome = "xfailed" if report.skipped else "xpassed"
            reason = report.wasxfail
        elif report.skipped:
            outcome = "skipped"
            lr = report.longrepr
            reason = lr[2] if isinstance(lr, tuple) and len(lr) == 3 else str(lr)
        elif report.failed:
            outcome = "failed" if report.when != "setup" else "error"
            reason = (report.longreprtext or "")[-1500:]
        else:
            outcome, reason = "passed", ""
        if item.get("outcome") in ("failed", "error") and outcome == "passed":
            return
        item["outcome"], item["reason"] = outcome, reason.strip() if isinstance(reason, str) else str(reason)
        item["duration_s"] = round(item.get("duration_s", 0.0) + report.duration, 3)


def pytest_itemcollected(item):
    if HERE in pathlib.Path(str(item.fspath)).resolve().parents:
        ids = _req_ids(item)
        _RESULTS[item.nodeid] = {"test": item.nodeid, "requirements": ids,
                                 "sections": sorted({R.BY_ID[i].section for i in ids if i in R.BY_ID}),
                                 "outcome": "not_run", "reason": ""}
        _ORDER.append(item.nodeid)


def _why(text: str) -> str:
    """The assertion line of a failure report (pytest prefixes it with `E`), else its last line."""
    lines = [ln[1:].strip() for ln in text.splitlines() if ln.startswith("E ")]
    return (lines[0] if lines else (text.strip().splitlines() or [""])[-1])[:300]


def _rollup(outcomes: list[str]) -> str:
    for o in ("failed", "error"):
        if o in outcomes:
            return "fail"
    if "passed" in outcomes or "xpassed" in outcomes:
        return "pass"
    if "xfailed" in outcomes:
        return "xfail"
    if outcomes and all(o == "not_run" for o in outcomes):
        return "not_run"
    return "skip"


def pytest_sessionfinish(session, exitstatus):
    path = session.config.getoption("--conf-results") or os.environ.get("A4SX_CONF_RESULTS")
    if not path:
        return
    tests = [_RESULTS[n] for n in _ORDER]
    per_req: dict[str, list[dict[str, Any]]] = {}
    for t in tests:
        for i in t["requirements"]:
            per_req.setdefault(i, []).append(t)
    reqs = []
    for r in R.REQUIREMENTS:
        ts = per_req.get(r.id, [])
        status = _rollup([t["outcome"] for t in ts]) if ts else "not_run"
        reqs.append({"id": r.id, "section": r.section, "text": r.text, "kind": r.kind, "provisional": r.provisional,
                     "gap": r.gap, "status": status,
                     "reasons": sorted({t["reason"].splitlines()[0][:200] for t in ts
                                        if t["outcome"] in ("skipped", "xfailed") and t["reason"]}),
                     "failures": [{"test": t["test"], "why": _why(t["reason"])} for t in ts
                                  if t["outcome"] in ("failed", "error")],
                     "tests": [t["test"] for t in ts]})
    count: dict[str, int] = {}
    for r in reqs:
        count[r["status"]] = count.get(r["status"], 0) + 1
    tcount: dict[str, int] = {}
    for t in tests:
        tcount[t["outcome"]] = tcount.get(t["outcome"], 0) + 1
    out = {"suite": "a4sx-mesh-conformance", "suite_version": SUITE_VERSION, "spec": R.SPEC,
           "finished_at": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
           "target": _OBSERVED.pop("_target", None), "observed": dict(sorted(_OBSERVED.items())),
           "summary": {"requirements": dict(sorted(count.items())), "tests": dict(sorted(tcount.items())),
                       "exit_status": int(exitstatus)},
           "requirements": reqs, "tests": tests}
    p = pathlib.Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(out, indent=2, sort_keys=False) + "\n")


@pytest.fixture(scope="session")
def observe() -> Callable[[str, Any], None]:
    """Record what the target showed (a flag on or off, say) in the results' `observed` map."""
    def rec(name: str, value: Any) -> None:
        _OBSERVED[name] = value
    return rec


# --- the target ----------------------------------------------------------------------------------------------------------
@pytest.fixture(scope="session")
def target():
    t = C.load_target()
    if t is not None:
        _OBSERVED["_target"] = "adapter" if t.label.startswith("adapter") else "url"
    yield t
    if t is not None:
        t.close()


@pytest.fixture(scope="session")
def api(target) -> C.Api:
    if target is None:
        pytest.skip(f"no target: set {C.ENV_BASE_URL} (or {C.ENV_ADAPTER}) and the test credentials (README)")
    return C.Api(target)


def _cred(target, name: str) -> str:
    v = (target.creds if target is not None else {}).get(name)
    if not v:
        env, what = C.CREDENTIALS[name]
        pytest.skip(f"needs {env}: {what}")
    return v


@pytest.fixture(scope="session")
def mesh_id(api, target) -> str:
    return _cred(target, "mesh_id")


@pytest.fixture(scope="session")
def join_key(api, target) -> str:
    return _cred(target, "join_key")


@pytest.fixture(scope="session")
def join_key_b(api, target) -> str:
    return _cred(target, "join_key_b")


@pytest.fixture(scope="session")
def session_a(api, target) -> str:
    return _cred(target, "session")


@pytest.fixture(scope="session")
def session_b(api, target) -> str:
    return _cred(target, "session_b")


@pytest.fixture(scope="session")
def jwks(api) -> dict[str, Any]:
    r = api.get("/.well-known/a4sx-mesh-jwks.json")
    if r.status == 404:
        pytest.skip("the target serves no mesh JWKS (the mesh family is off for it, §15)")
    assert r.status == 200, r
    return r.json()


@pytest.fixture
def cells(api, mesh_id):
    """A factory of fresh cells, each deleted (and so revoked, §4.7) when the test ends."""
    f = CellFactory(api, mesh_id)
    yield f
    f.cleanup()


@pytest.fixture(scope="session")
def pair(api, mesh_id, join_key):
    """Two long-lived cells of person A, `a` already published, for read-only checks."""
    f = CellFactory(api, mesh_id)
    a, b = f(join_key), f(join_key)
    r = a.publish()
    assert r.status == 200, r
    yield a, b
    f.cleanup()
