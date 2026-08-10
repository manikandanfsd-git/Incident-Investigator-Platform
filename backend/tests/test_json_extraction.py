import json

import pytest

from app.utils.json_extraction import extract_json_object


def test_parses_plain_json_directly():
    result = extract_json_object('{"a": 1, "b": "two"}')
    assert result == {"a": 1, "b": "two"}


def test_strips_markdown_code_fences():
    text = '```json\n{"a": 1}\n```'
    assert extract_json_object(text) == {"a": 1}


def test_strips_bare_code_fences_without_language_tag():
    text = '```\n{"a": 1}\n```'
    assert extract_json_object(text) == {"a": 1}


def test_extracts_json_object_from_surrounding_prose():
    text = 'Sure, here is the JSON you asked for:\n{"a": 1, "nested": {"b": 2}}\nHope that helps!'
    assert extract_json_object(text) == {"a": 1, "nested": {"b": 2}}


def test_raises_on_genuinely_invalid_content():
    with pytest.raises((ValueError, json.JSONDecodeError)):
        extract_json_object("this is not JSON at all and has no braces")


def test_handles_nested_objects_with_braces_in_string_values():
    payload = {"summary": "contains a { brace } inside a string", "count": 3}
    text = json.dumps(payload)
    assert extract_json_object(text) == payload
