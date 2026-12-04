# SPDX-License-Identifier: Apache-2.0
"""Requirements this skeleton doesn't check yet, each reported as an explicit skip with its spec section and the
reason, so a results file never presents a gap as a pass (`_lib/reqs.py`, `gap=`)."""
from __future__ import annotations

import pytest

from conformance._lib import reqs as R


@pytest.mark.parametrize("req", [pytest.param(r, id=r.id, marks=pytest.mark.req(r.id)) for r in R.GAPS])
def test_not_yet_covered(req):
    pytest.skip(f"not yet covered ({req.section}, {req.kind}): {req.gap}")
