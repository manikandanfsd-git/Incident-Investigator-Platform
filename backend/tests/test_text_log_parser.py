from app.core.constants import LogSeverity
from app.parsers.text_log_parser import TextLogParser


def test_parses_basic_severity_and_message():
    content = "2026-08-05T14:15:00.000Z ERROR checkout-service Database connection refused"
    entries = TextLogParser().parse("application.log", content)

    assert len(entries) == 1
    entry = entries[0]
    assert entry.severity == LogSeverity.ERROR
    assert "Database connection refused" in entry.message
    assert entry.source_file == "application.log"
    assert entry.line_number == 1


def test_extracts_bracketed_service_name():
    content = "2026-08-05T14:15:00.000Z ERROR [checkout-service] Database connection refused"
    entries = TextLogParser().parse("application.log", content)

    assert entries[0].service == "checkout-service"


def test_falls_back_to_filename_derived_service_when_no_bracket_tag():
    content = "2026-08-05T14:15:00.000Z INFO Starting up"
    entries = TextLogParser().parse("my_app.log", content)

    assert entries[0].service == "my-app"


def test_nginx_access_log_severity_from_status_code():
    lines = "\n".join([
        '203.0.113.1 - - [05/Aug/2026:14:10:00 +0000] "GET / HTTP/1.1" 200 512',
        '203.0.113.1 - - [05/Aug/2026:14:11:00 +0000] "GET / HTTP/1.1" 404 100',
        '203.0.113.1 - - [05/Aug/2026:14:12:00 +0000] "GET / HTTP/1.1" 502 150',
    ])
    entries = TextLogParser().parse("nginx.log", lines)

    assert [e.severity for e in entries] == [LogSeverity.INFO, LogSeverity.WARN, LogSeverity.ERROR]


def test_blank_lines_are_skipped():
    content = "2026-08-05T14:15:00.000Z INFO ok\n\n   \n2026-08-05T14:16:00.000Z INFO ok again"
    entries = TextLogParser().parse("application.log", content)

    assert len(entries) == 2


def test_stacktrace_continuation_lines_are_joined_to_preceding_entry():
    content = (
        "2026-08-05T14:15:00.000Z FATAL checkout-service Unhandled exception\n"
        "Traceback (most recent call last):\n"
        '  File "order_processor.py", line 42, in process\n'
        "    conn = db_pool.get_connection()\n"
        "2026-08-05T14:16:00.000Z INFO checkout-service Recovered"
    )
    entries = TextLogParser().parse("application.log", content)

    assert len(entries) == 2
    assert entries[0].stacktrace is not None
    assert "Traceback" in entries[0].stacktrace
    assert 'File "order_processor.py"' in entries[0].stacktrace
    assert "conn = db_pool.get_connection()" in entries[0].stacktrace
    # order preserved, no interleaving/duplication from the accumulation rewrite
    lines = entries[0].stacktrace.splitlines()
    assert lines == [
        "Traceback (most recent call last):",
        '  File "order_processor.py", line 42, in process',
        "    conn = db_pool.get_connection()",
    ]
    assert entries[1].message.endswith("Recovered")
    assert entries[1].stacktrace is None


def test_final_entry_stacktrace_is_flushed_even_without_a_trailing_header_line():
    content = (
        "2026-08-05T14:15:00.000Z FATAL svc boom\n"
        "  at com.example.Foo.bar(Foo.java:10)"
    )
    entries = TextLogParser().parse("application.log", content)

    assert len(entries) == 1
    assert entries[0].stacktrace == "  at com.example.Foo.bar(Foo.java:10)"
