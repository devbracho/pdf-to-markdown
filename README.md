# PDF to Markdown Pipeline

Batch pipeline that converts Italian municipal regulation PDFs into clean, structured Markdown files ready for LLM-based RAG ingestion.

## How It Works

1. **Extract** — PyMuPDF reads each PDF page, collecting text spans with font size and bold/italic flags.
2. **Parse** — A compact plain-text representation is sent to the Gemini API, which detects the document hierarchy (Titolo / Capo / Articolo / Comma).
3. **Format** — The structured elements are rendered as Markdown with correct heading levels.
4. **Batch** — A thread-pool worker runs all of the above in parallel across 20–50 documents, unattended.

## Project Structure

```
main.py                      CLI entrypoint
pipeline/
  extractor.py               PDF text + font extraction (PyMuPDF)
  llm_parser.py              Gemini API structure detection
  md_formatter.py            Structured elements → Markdown
  worker.py                  Parallel batch runner (ThreadPoolExecutor)
  logger.py                  Consistent stdout logging
tests/
  test_md_formatter.py       Unit tests for Markdown formatter
  test_extractor.py          Unit tests for span utilities
samples/                     Place input PDFs here (gitignored)
output/                      Generated .md files (gitignored)
```

## Hierarchy Mapping

| Document level | Markdown heading |
|---|---|
| Titolo | `#` |
| Capo | `##` |
| Articolo | `###` |
| Comma | `####` |
| Body text | paragraph |

## Setup

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Copy `.env.example` to `.env` and set your Gemini API key:

```bash
cp .env.example .env
# set GEMINI_API_KEY in .env
```

Export the key before running:

```bash
export GEMINI_API_KEY=your-api-key-here
```

## Usage

```bash
python main.py --input-dir ./samples --output-dir ./output
```

### CLI Options

| Flag | Default | Description |
|---|---|---|
| `--input-dir` | required | Folder with input PDF files |
| `--output-dir` | required | Folder for output `.md` files |
| `--workers` | `4` | Parallel worker threads |
| `--model` | `gemini-1.5-pro` | Gemini model name |
| `--overwrite` | off | Re-process files that already have output |

## Running Tests

```bash
pytest tests/
```

## Notes

- Text chunks are capped at ~28 000 characters per Gemini call to stay within token limits; long documents are automatically split.
- The LLM call retries up to 3 times with a 5-second backoff on transient errors.
- Files that already have a corresponding `.md` output are skipped unless `--overwrite` is passed.
- Bold font flags from PyMuPDF are forwarded to the LLM as `[bold]` prefixes so structure signals survive the text extraction step.
