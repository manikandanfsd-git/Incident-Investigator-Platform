from datetime import timezone

from app.utils.timestamp_utils import extract_timestamp


def test_extracts_iso8601_with_z_suffix():
    ts, raw = extract_timestamp("2026-08-05T14:15:00.123Z ERROR something broke")
    assert ts is not None
    assert ts.year == 2026 and ts.month == 8 and ts.day == 5
    assert ts.hour == 14 and ts.minute == 15 and ts.second == 0
    assert ts.tzinfo is not None
    assert raw == "2026-08-05T14:15:00.123Z"


def test_extracts_iso8601_with_explicit_offset():
    ts, raw = extract_timestamp("2026-08-05T14:15:00+00:00 INFO ok")
    assert ts is not None
    assert ts.utcoffset() == timezone.utc.utcoffset(None)


def test_extracts_logback_style_comma_millis():
    ts, raw = extract_timestamp("2026-08-05 14:15:00,123 FATAL db down")
    assert ts is not None
    assert ts.hour == 14 and ts.minute == 15 and ts.second == 0


def test_extracts_nginx_style_timestamp():
    line = '203.0.113.1 - - [05/Aug/2026:14:15:00 +0000] "POST /x HTTP/1.1" 502 100'
    ts, raw = extract_timestamp(line)
    assert ts is not None
    assert ts.year == 2026 and ts.month == 8 and ts.day == 5 and ts.hour == 14
    assert raw == "05/Aug/2026:14:15:00 +0000"


def test_extracts_syslog_style_timestamp():
    ts, raw = extract_timestamp("Aug 10 14:23:01 host sshd: something")
    assert ts is not None
    assert ts.month == 8 and ts.day == 10 and ts.hour == 14


def test_no_timestamp_present_returns_none():
    ts, raw = extract_timestamp("just a plain log line with no timestamp at all")
    assert ts is None
    assert raw is None


def test_uses_default_year_for_syslog_style_without_year():
    ts, _ = extract_timestamp("Aug 10 14:23:01 host something", default_year=2030)
    assert ts is not None
    assert ts.year == 2030
