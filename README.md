# Local LLM Summarizer CLI

A small, friendly command-line tool that summarizes your local documents — book chapters, articles, meeting transcripts, notes — using a local AI model (Ollama by default) and saves each summary as a markdown file on your computer.

Nothing leaves your machine. No accounts. No API keys. No monthly subscription.

Built by **Asdale Dynamics, LLC** (Indiana) — beginner-friendly AI education, books, and practical local tools. Credit: Asdale Dynamics, LLC.

## Who this is for

You write or read long documents and want a quick plain-English summary without uploading your text to a cloud service or paying for a summarizer subscription. This is for authors, nurses, teachers, small-business owners, and anyone who wants AI that stays local and private.

## Usage

Run it straight from the folder — nothing to install:

```bash
# Summarize a document. The result is saved next to it as <name>.summary.md
python3 -m summarizer --input drafts/chapter1.txt

# Save the summary to a specific path
python3 -m summarizer --input drafts/chapter1.txt --output summaries/chapter1.summary.md

# Use a different local model
python3 -m summarizer --input article.txt --model mistral

# Point at any OpenAI-compatible endpoint (Ollama is the default)
python3 -m summarizer --input notes.txt --endpoint http://localhost:11434/v1 --model llama3.2 --temperature 0.3
```

Or install it and use the `summarize` command:

```bash
pip install .
summarize --input README.md --output README.summary.md
```

### Options

| Option | Default | What it does |
|---|---|---|
| `--input` | (required) | Path to the document to summarize |
| `--output` | `<input-stem>.summary.md` | Where to save the summary |
| `--endpoint` | `http://localhost:11434/v1` | OpenAI-compatible endpoint (Ollama by default) |
| `--model` | `llama3.2` | Model to ask for the summary |
| `--temperature` | `0.3` | How creative the summary is (lower = more literal) |
| `--max-tokens` | unset | Maximum length of the summary |
| `--timeout` | `60` | Seconds to wait for the model to reply |

## How it works

1. Reads your input file as plain text.
2. Sends it to your local endpoint with a friendly system prompt that asks for a plain-English summary, including a short "In plain English" restatement.
3. Writes the model's reply to the output file as markdown.
4. Tells you where the summary was saved, or reports a clear error if something goes wrong.

Because the default endpoint is on your own machine, your documents stay on your computer and no API key is ever needed.

## Running the tests

Tests use a mock HTTP endpoint — no network, no API keys, runs offline:

```bash
python3 -m pytest -q
```

## Local-first principles

- The default endpoint is a local Ollama instance running on your machine.
- Inputs and outputs are local files only.
- No secrets, API keys, or personal data are stored or sent by default.

## License

MIT License. Copyright (c) 2026 Asdale Dynamics, LLC. See LICENSE.
