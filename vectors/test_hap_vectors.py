"""Spec mesh-registry v0.12.10 §41.A.6 / §41.A.7: the host adapter profile's typed peer part. The schema in the spec
text, the checked-in schema file and the vectors agree, every valid vector is accepted and every negative refused
(JSON Schema draft 2020-12 plus the rules S1 and S4)."""
from __future__ import annotations

import json
from pathlib import Path

import jsonschema
import pytest

from vectors import make_hap_vectors as hap

HERE = Path(__file__).parent
VEC = json.loads((HERE / "hap-peer-part-v1.json").read_text())
SCHEMA = hap.load_schema()
VALIDATOR = jsonschema.Draft202012Validator(SCHEMA)


def test_the_schema_file_is_the_spec_text():
    jsonschema.Draft202012Validator.check_schema(SCHEMA)
    assert json.loads((HERE / "hap-peer-part-v1.schema.json").read_text()) == SCHEMA


def test_the_vector_file_is_the_generators_output():
    assert VEC["valid"] == {i: json.dumps(o, ensure_ascii=True) for i, o in hap.valid.items()}
    assert VEC["negative"] == hap.negative_raw
    assert len(VEC["valid"]) == 10 and len(VEC["negative"]) == 27


@pytest.mark.parametrize("vid", sorted(VEC["valid"]))
def test_every_valid_vector_is_accepted(vid):
    ok, why = hap.check(VEC["valid"][vid], VALIDATOR)
    assert ok, (vid, why)


@pytest.mark.parametrize("vid", sorted(VEC["negative"]))
def test_every_negative_vector_is_refused(vid):
    ok, why = hap.check(VEC["negative"][vid], VALIDATOR)
    assert not ok, vid
