# Local LLM Summarizer CLI

A small, local-first Python CLI that summarizes local documents (book chapters, articles, transcripts, notes) through a configurable OpenAI-compatible endpoint — Ollama by default — and saves the results locally as markdown files. No accounts, no API keys, and nothing leaves your machine unless you choose a remote endpoint.

Built and maintained by **Asdale Dynamics, LLC** (Indiana) — beginner-friendly AI education, books, and practical local tools. Credit: Asdale Dynamics, LLC.

## Usage

Run straight from source (nothing to install):

```bash
# Summarize a document; result is saved next to it as <name>.summary.md
python3 -m summarizer --input drafts/chapter1.txt

# Save the summary to a specific path
python3 -m summarizer --input drafts/chapter1.txt --output summaries/chapter1.summary.md

# Use a different Ollama model
python3 -m summarizer --input article.txt --model mistral

# Point at any OpenAI-compatible endpoint
python3 -m summarizer --input notes.txt --endpoint http://localhost:11434/v1 --model llama3.2 --temperature 0.3
```

Or install it and use the `summarize` command:

```bash
pip install .
summarize --input README.md --output README.summary.md
```

### Options

| Option | Default | Meaning |
|---|---|---|
| `--input` | (required) | Path to the document to summarize |
| `--output` | `<input-stem>.summary.md` | Where to save the summary |
| `--endpoint` | `http://localhost:11434/v1` | OpenAI-compatible endpoint (Ollama by default) |
| `--model` | `llama3.2` | Model name to ask for the summary |
| `--temperature` | `0.3` | Sampling temperature |
| `--max-tokens` | unset | Cap on summary length |
| `--timeout` | `60` | Seconds to wait for the endpoint |

## How it works

1. Reads the input file as UTF-8 text.
2. Posts a chat-completion request to `{endpoint}/chat/completions` with a plain-English system prompt.
3. Writes the model's reply to the output file as markdown.
4. Exits with a message on stderr and a non-zero code if the file is missing, the document is empty, or the endpoint cannot be reached or returns an error.

Because it targets a local endpoint by default, your documents never leave your computer and no API key is needed.

## Running the tests

Tests use a mock HTTP endpoint — no network, no keys:

```bash
python3 -m pytest -q
```

## Local-first principles

- Default endpoint is a local Ollama instance.
- Inputs and outputs are local files only.
- No secrets, API keys, or personal data are stored or sent by default.

## License

MIT License. Copyright (c) 2026 Asdale Dynamics, LLC. See LICENSE.
