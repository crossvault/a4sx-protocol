# SPDX-License-Identifier: Apache-2.0
"""The suite's own hygiene: it is meant to be published, so it carries nothing about any deployment (MR-SUITE-1), and
every requirement is either tested or listed as a gap (MR-SUITE-2). Offline."""
from __future__ import annotations

import ipaddress
import pathlib
import re

import pytest

from conformance._lib import reqs as R

HERE = pathlib.Path(__file__).resolve().parent
TEXT_SUFFIXES = {".py", ".md", ".json", ".ini", ".txt", ".toml", ".cfg", ".yml", ".yaml"}

#: Host names the suite may mention: reserved example names (RFC 2606 / RFC 6761) and the standards bodies it cites.
ALLOWED_HOSTS = {"example.com", "example.org", "example.net", "localhost", "www.rfc-editor.org", "rfc-editor.org",
                 "datatracker.ietf.org"}
#: Documentation and loopback ranges (RFC 5737, RFC 3849, RFC 1122).
ALLOWED_NETS = [ipaddress.ip_network(n) for n in ("127.0.0.0/8", "0.0.0.0/32", "192.0.2.0/24", "198.51.100.0/24",
                                                  "203.0.113.0/24", "2001:db8::/32", "::1/128")]
_TLDS = "com|net|org|io|dev|de|ai|app|cloud|co|uk|eu|me|sh|xyz|info|biz|internal|local|lan|corp|home|test"
HOST_RE = re.compile(rf"\b((?:[a-z0-9](?:[a-z0-9-]{{0,61}}[a-z0-9])?\.)+(?:{_TLDS}))\b", re.I)
EMAIL_RE = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
IPV4_RE = re.compile(r"(?<![\d.])(\d{1,3}(?:\.\d{1,3}){3})(?![\d.])")
#: Account, tenant and workspace ids, local paths, private network names: never in a published suite.
FORBIDDEN = [
    (re.compile(r"\busr_[0-9a-f]{6,}", re.I), "an account id"),
    (re.compile(r"\b(?:tnt|ten|tenant|ws|wsp)_[0-9a-z]{6,}", re.I), "a tenant or workspace id"),
    (re.compile(r"(?<![\w.])/(?:root|home|Users|srv|opt|mnt|var/lib)/"), "a local path"),
    (re.compile(r"(?<![\w.])/tmp/[\w.-]+"), "a temp path"),
    (re.compile(r"\b\w+\.ts\.net\b|\btailnet\b", re.I), "a private network name"),
    (re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----"), "a private key"),
    (re.compile(r"\b(?:ghp|gho|ghs|github_pat|sk|xox[bp])_[A-Za-z0-9_]{12,}"), "a token"),
]


def _files():
    for p in sorted(HERE.rglob("*")):
        if p.is_file() and p.suffix in TEXT_SUFFIXES and "__pycache__" not in p.parts:
            yield p


def scan(text: str) -> list[str]:
    """Everything in `text` a published suite must not carry."""
    out = []
    for m in HOST_RE.finditer(text):
        host = m.group(1).lower()
        if host in ALLOWED_HOSTS or host.endswith((".example.com", ".example.org", ".example.net", ".example",
                                                    ".invalid", ".test")):
            continue
        if re.fullmatch(r"[a-z_]+\.(py|md|json|ini|txt|toml)", host) or "_" in host:
            continue
        out.append(f"host name {host!r}")
    for m in EMAIL_RE.finditer(text):
        out.append(f"email {m.group(0)!r}")
    for m in IPV4_RE.finditer(text):
        try:
            ip = ipaddress.ip_address(m.group(1))
        except ValueError:
            continue
        if not any(ip in n for n in ALLOWED_NETS):
            out.append(f"address {m.group(1)!r}")
    for rx, what in FORBIDDEN:
        for m in rx.finditer(text):
            out.append(f"{what} {m.group(0)!r}")
    return out


@pytest.mark.req("MR-SUITE-1")
def test_the_tree_carries_no_internals():
    found = []
    for p in _files():
        if p.name == "test_00_suite.py":
            continue                                     # the patterns themselves
        for hit in scan(p.read_text(encoding="utf-8")):
            found.append(f"{p.relative_to(HERE)}: {hit}")
    assert not found, "\n".join(found)


@pytest.mark.req("MR-SUITE-1")
@pytest.mark.parametrize("sample, bad", [
    ("see https://registry.example.com/meshes", False),
    ("ssh to box.internal-host.de", True),
    ("mail ops@company.example.org", True),
    ("listens on 10.1.2.3:443", True),
    ("doc range 192.0.2.10", False),
    ("account usr_0a1b2c3d", True),
    ("under /root/work/x", True),
    ("a host on the tailnet", True),
])
def test_the_scanner_catches_what_it_should(sample, bad):
    assert bool(scan(sample)) is bad, (sample, scan(sample))


@pytest.mark.req("MR-SUITE-2")
def test_every_requirement_is_tested_or_a_listed_gap():
    used: set[str] = set()
    for p in HERE.glob("test_*.py"):
        if p.name == "test_99_gaps.py":
            continue
        for m in re.finditer(r"""mark\.req\(([^)]*)\)""", p.read_text(encoding="utf-8")):
            used |= set(re.findall(r"""["'](MR-[A-Z0-9-]+)["']""", m.group(1)))
    unknown = used - set(R.BY_ID)
    assert not unknown, f"tests name unknown requirements: {sorted(unknown)}"
    untested = [r.id for r in R.REQUIREMENTS if not r.gap and r.id not in used]
    assert not untested, f"requirements with neither a test nor a gap: {untested}"
    tested_gaps = [r.id for r in R.GAPS if r.id in used]
    assert not tested_gaps, f"requirements listed as gaps but tested (drop the gap): {tested_gaps}"
