import json
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import pytest

import summarizer
from summarizer import (
    DEFAULT_ENDPOINT,
    DEFAULT_MODEL,
    SummarizerError,
    build_payload,
    default_output_path,
    summarize_text,
)

RESPONSE_BODY = None
CAPTURED_REQUESTS = []


class Handler(BaseHTTPRequestHandler):
    def do_POST(self):
        length = int(self.headers.get("Content-Length", 0))
        body = self.rfile.read(length)
        CAPTURED_REQUESTS.append((self.path, body.decode("utf-8")))
        payload = json.loads(body.decode("utf-8")) if body else {}
        model = payload.get("model", DEFAULT_MODEL)
        content = RESPONSE_BODY or f"Mock summary for model {model}."
        response = json.dumps(
            {"choices": [{"message": {"role": "assistant", "content": content}}]}
        ).encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(response)))
        self.end_headers()
        self.wfile.write(response)

    def log_message(self, *args):
        pass


@pytest.fixture(scope="module")
def endpoint():
    server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        yield f"http://127.0.0.1:{server.server_address[1]}/v1"
    finally:
        server.shutdown()
        server.server_close()


@pytest.fixture(autouse=True)
def reset_state():
    CAPTURED_REQUESTS.clear()
    yield


def test_summarize_text_returns_mock_summary(tmp_path, endpoint):
    input_file = tmp_path / "chapter.txt"
    input_file.write_text("The quick brown fox jumps over the lazy dog.")

    summary = summarize_text(input_file.read_text(), endpoint, "llama3.2")

    assert summary == "Mock summary for model llama3.2."
    assert len(CAPTURED_REQUESTS) == 1
    sent_path, sent_body = CAPTURED_REQUESTS[0]
    assert sent_path == "/v1/chat/completions"
    payload = json.loads(sent_body)
    assert payload["model"] == "llama3.2"
    assert payload["messages"][0]["role"] == "system"
    assert "The quick brown fox" in payload["messages"][1]["content"]

    output_file = tmp_path / "chapter.summary.md"
    output_file.write_text(summary)
    assert output_file.read_text() == "Mock summary for model llama3.2."


def test_default_output_path():
    assert default_output_path(Path("notes.txt")).name == "notes.summary.md"
    assert default_output_path(Path("archive.tar.gz")).name == "archive.tar.summary.md"


def test_payload_includes_max_tokens_when_set():
    payload = build_payload("hello world", "mistral", "sys", 0.7, 120)
    assert payload["max_tokens"] == 120
    assert payload["temperature"] == 0.7


def test_payload_omits_max_tokens_when_none():
    payload = build_payload("hello world", "mistral", "sys", 0.3, None)
    assert "max_tokens" not in payload


def test_empty_input_raises(endpoint):
    with pytest.raises(SummarizerError, match="empty"):
        summarize_text("", endpoint, DEFAULT_MODEL)


def test_endpoint_http_error_raises(endpoint):
    class ErrorHandler(Handler):
        def do_POST(self):
            length = int(self.headers.get("Content-Length", 0))
            self.rfile.read(length)
            body = b'{"error": {"message": "model not found"}}'
            self.send_response(500)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

    server = ThreadingHTTPServer(("127.0.0.1", 0), ErrorHandler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        bad_endpoint = f"http://127.0.0.1:{server.server_address[1]}/v1"
        with pytest.raises(SummarizerError, match="HTTP 500"):
            summarize_text("some text", bad_endpoint, DEFAULT_MODEL)
    finally:
        server.shutdown()
        server.server_close()


def test_defaults_are_sensible():
    assert DEFAULT_ENDPOINT == "http://localhost:11434/v1"
    assert DEFAULT_MODEL == "llama3.2"
    assert Path(summarizer.__file__).suffix == ".py"


def test_main_rejects_missing_file():
    rc = summarizer.main(["--input", "/nonexistent/path.txt"])
    assert rc == 1
