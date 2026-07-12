import json
import logging

from frame2prompt.logging import JsonFormatter, redact


def test_redact_removes_secret_like_context_values() -> None:
    assert redact({"api_key": "secret", "safe": "ok", "nested": {"token": "value"}}) == {
        "api_key": "[REDACTED]",
        "safe": "ok",
        "nested": {"token": "[REDACTED]"},
    }


def test_json_formatter_emits_safe_structured_context() -> None:
    record = logging.LogRecord("test", logging.INFO, "", 0, "event", (), None)
    record.context = {"project_id": "project-1", "password": "never-log"}
    payload = json.loads(JsonFormatter().format(record))
    assert payload["message"] == "event"
    assert payload["context"]["project_id"] == "project-1"
    assert payload["context"]["password"] == "[REDACTED]"
