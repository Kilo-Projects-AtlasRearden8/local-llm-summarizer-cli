"""Local-first document summarizer CLI.

Reads local text files and summarizes them through an OpenAI-compatible
endpoint (default Ollama at http://localhost:11434/v1), saving results
locally as markdown files. No API keys required by default.
"""

from __future__ import annotations

import argparse
import json
import sys
import urllib.error
import urllib.request
from pathlib import Path

DEFAULT_ENDPOINT = "http://localhost:11434/v1"
DEFAULT_MODEL = "llama3.2"
DEFAULT_TEMPERATURE = 0.3
DEFAULT_TIMEOUT = 60.0

DEFAULT_SYSTEM_PROMPT = (
    "You are a helpful assistant that summarizes documents in plain, "
    "beginner-friendly English. Lead with the key points, then add a short "
    "'In plain English' restatement. Do not add medical or legal advice."
)


class SummarizerError(Exception):
    """Raised when the summarizer cannot complete its work."""


def load_document(path: Path) -> str:
    try:
        return path.read_text(encoding="utf-8")
    except OSError as exc:
        raise SummarizerError(f"Cannot read {path}: {exc}") from exc


def build_payload(
    text: str,
    model: str,
    system_prompt: str,
    temperature: float,
    max_tokens: int | None,
) -> dict:
    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": "Summarize the following document:\n\n" + text},
    ]
    payload: dict = {"model": model, "messages": messages, "temperature": temperature}
    if max_tokens is not None:
        payload["max_tokens"] = max_tokens
    return payload


def post_chat(endpoint: str, payload: dict, timeout: float = DEFAULT_TIMEOUT) -> str:
    url = endpoint.rstrip("/") + "/chat/completions"
    data = json.dumps(payload).encode("utf-8")
    request = urllib.request.Request(
        url,
        data=data,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            body = response.read().decode("utf-8")
    except urllib.error.HTTPError as exc:
        detail = exc.read().decode("utf-8", "replace")
        raise SummarizerError(f"Endpoint {url} returned HTTP {exc.code}: {detail}") from exc
    except urllib.error.URLError as exc:
        raise SummarizerError(f"Cannot reach endpoint {url}: {exc}") from exc
    try:
        parsed = json.loads(body)
    except json.JSONDecodeError as exc:
        raise SummarizerError(f"Endpoint returned invalid JSON: {exc}") from exc
    try:
        return parsed["choices"][0]["message"]["content"]
    except (KeyError, IndexError, TypeError) as exc:
        raise SummarizerError(f"Endpoint response missing summary: {body!r}") from exc


def summarize_text(
    text: str,
    endpoint: str,
    model: str,
    system_prompt: str = DEFAULT_SYSTEM_PROMPT,
    temperature: float = DEFAULT_TEMPERATURE,
    max_tokens: int | None = None,
    timeout: float = DEFAULT_TIMEOUT,
) -> str:
    if not text.strip():
        raise SummarizerError("Input document is empty")
    payload = build_payload(text, model, system_prompt, temperature, max_tokens)
    return post_chat(endpoint, payload, timeout)


def default_output_path(input_path: Path) -> Path:
    return input_path.with_name(input_path.stem + ".summary.md")


def save_summary(summary: str, output_path: Path) -> None:
    try:
        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_text(summary, encoding="utf-8")
    except OSError as exc:
        raise SummarizerError(f"Cannot write {output_path}: {exc}") from exc


def build_arg_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="summarizer",
        description=(
            "Summarize local documents through a local OpenAI-compatible "
            "endpoint (default Ollama). Results are saved locally."
        ),
    )
    parser.add_argument("--input", required=True, help="Path to the document to summarize")
    parser.add_argument(
        "--output",
        help="Path to save the summary (default: <input-stem>.summary.md)",
    )
    parser.add_argument(
        "--endpoint",
        default=DEFAULT_ENDPOINT,
        help=f"OpenAI-compatible endpoint (default: {DEFAULT_ENDPOINT})",
    )
    parser.add_argument(
        "--model",
        default=DEFAULT_MODEL,
        help=f"Model name (default: {DEFAULT_MODEL})",
    )
    parser.add_argument(
        "--temperature",
        type=float,
        default=DEFAULT_TEMPERATURE,
        help=f"Sampling temperature (default: {DEFAULT_TEMPERATURE})",
    )
    parser.add_argument(
        "--max-tokens",
        type=int,
        default=None,
        help="Max tokens in the summary",
    )
    parser.add_argument(
        "--timeout",
        type=float,
        default=DEFAULT_TIMEOUT,
        help=f"Request timeout in seconds (default: {DEFAULT_TIMEOUT})",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_arg_parser().parse_args(argv)
    input_path = Path(args.input)

    try:
        text = load_document(input_path)
        summary = summarize_text(
            text,
            args.endpoint,
            args.model,
            temperature=args.temperature,
            max_tokens=args.max_tokens,
            timeout=args.timeout,
        )
    except SummarizerError as exc:
        print(f"summarizer: {exc}", file=sys.stderr)
        return 1

    output_path = Path(args.output) if args.output else default_output_path(input_path)
    try:
        save_summary(summary, output_path)
    except SummarizerError as exc:
        print(f"summarizer: {exc}", file=sys.stderr)
        return 1

    print(f"Summary saved to {output_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
