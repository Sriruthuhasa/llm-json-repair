import pytest

from llm_json_repair import JSONRepairError, parse_llm_json


def test_fenced_block():
    out = 'Sure!\n```json\n{"a": 1}\n```\nDone.'
    assert parse_llm_json(out) == {"a": 1}


def test_prose_around():
    assert parse_llm_json('Result: {"x": [1, 2]} hope it helps') == {"x": [1, 2]}


def test_trailing_comma():
    assert parse_llm_json('{"a": 1, "b": [1, 2,],}') == {"a": 1, "b": [1, 2]}


def test_python_literals():
    assert parse_llm_json('{"ok": True, "v": None}') == {"ok": True, "v": None}


def test_truncated_output():
    assert parse_llm_json('{"a": {"b": "hel') == {"a": {"b": "hel"}}


def test_braces_inside_string():
    assert parse_llm_json('{"t": "a } b"} tail') == {"t": "a } b"}


def test_required_keys():
    with pytest.raises(JSONRepairError):
        parse_llm_json('{"a": 1}', required_keys=["a", "b"])


def test_no_json():
    with pytest.raises(JSONRepairError):
        parse_llm_json("no json here")
