# SPDX-License-Identifier: Apache-2.0
"""Run the a4sx mesh conformance suite.

    python -m conformance --base-url https://registry.example.com --results results.json
    python -m conformance --adapter mypkg.adapter:make --results results.json -- -k pause

Test credentials come from the environment only (README "Configure"); nothing is ever read from a file or the
command line, so they don't end up in shell history. Everything after `--` goes to pytest unchanged. The exit status is
pytest's: 0 when every check that ran passed.
"""
from __future__ import annotations

import argparse
import os
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent


def main(argv: list[str] | None = None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    extra: list[str] = []
    if "--" in argv:
        i = argv.index("--")
        argv, extra = argv[:i], argv[i + 1:]
    ap = argparse.ArgumentParser(prog="python -m conformance", description=__doc__.split("\n\n")[0])
    ap.add_argument("--base-url", help="the registry's origin (sets A4SX_CONF_BASE_URL)")
    ap.add_argument("--adapter", help="module:callable of an in-process target (sets A4SX_CONF_ADAPTER)")
    ap.add_argument("--results", help="write the JSON results here (sets A4SX_CONF_RESULTS)")
    ap.add_argument("--offline", action="store_true", help="run only the offline checks (vectors, suite hygiene)")
    a = ap.parse_args(argv)
    if a.base_url:
        os.environ["A4SX_CONF_BASE_URL"] = a.base_url
    if a.adapter:
        os.environ["A4SX_CONF_ADAPTER"] = a.adapter
    if a.results:
        os.environ["A4SX_CONF_RESULTS"] = str(pathlib.Path(a.results).resolve())
    if a.offline:
        for k in ("A4SX_CONF_BASE_URL", "A4SX_CONF_ADAPTER"):
            os.environ.pop(k, None)
    import pytest
    return int(pytest.main(["-c", str(HERE / "pytest.ini"), "--rootdir", str(HERE), str(HERE), *extra]))


if __name__ == "__main__":
    sys.exit(main())
