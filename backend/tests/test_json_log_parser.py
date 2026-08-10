import json

from app.core.constants import LogSeverity
from app.parsers.json_log_parser import JsonLogParser


def test_parses_json_array():
    content = json.dumps([
        {"timestamp": "2026-08-05T14:15:00Z", "level": "ERROR", "message": "db down", "service": "checkout"},
        {"timestamp": "2026-08-05T14:16:00Z", "level": "INFO", "message": "ok", "service": "checkout"},
    ])
    entries = JsonLogParser().parse("cloudwatch.log", content)

    assert len(entries) == 2
    assert entries[0].severity == LogSeverity.ERROR
    assert entries[0].service == "checkout"
    assert entries[0].message == "db down"


def test_parses_ndjson_one_object_per_line():
    content = "\n".join([
        json.dumps({"timestamp": "2026-08-05T14:15:00Z", "level": "WARN", "message": "slow query"}),
        json.dumps({"timestamp": "2026-08-05T14:16:00Z", "level": "FATAL", "message": "crash"}),
    ])
    entries = JsonLogParser().parse("cloudwatch.log", content)

    assert len(entries) == 2
    assert entries[1].severity == LogSeverity.FATAL


def test_parses_wrapped_events_key():
    content = json.dumps({"events": [{"timestamp": "2026-08-05T14:15:00Z", "message": "hello"}]})
    entries = JsonLogParser().parse("cloudwatch.log", content)

    assert len(entries) == 1
    assert entries[0].message == "hello"


def test_flexible_key_aliases_for_message_and_severity():
    content = json.dumps({"time": "2026-08-05T14:15:00Z", "levelname": "error", "msg": "boom"})
    entries = JsonLogParser().parse("app.log", content)

    assert entries[0].message == "boom"
    assert entries[0].severity == LogSeverity.ERROR


def test_malformed_ndjson_line_is_skipped_not_fatal():
    content = "\n".join([
        json.dumps({"timestamp": "2026-08-05T14:15:00Z", "message": "good line"}),
        "{not valid json,,,",
        json.dumps({"timestamp": "2026-08-05T14:16:00Z", "message": "also good"}),
    ])
    entries = JsonLogParser().parse("cloudwatch.log", content)

    assert len(entries) == 2
    assert entries[0].message == "good line"
    assert entries[1].message == "also good"


def test_empty_content_returns_no_entries():
    entries = JsonLogParser().parse("cloudwatch.log", "")
    assert entries == []


def test_service_falls_back_to_filename_when_no_service_key():
    content = json.dumps({"timestamp": "2026-08-05T14:15:00Z", "message": "hi"})
    entries = JsonLogParser().parse("cloudwatch.log", content)
    assert entries[0].service == "cloudwatch"
