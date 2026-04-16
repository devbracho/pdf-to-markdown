# Copilot Instructions

## Project Context

This repository is a batch pipeline that converts Italian municipal regulation PDFs into structured Markdown files for LLM-based RAG ingestion.

- `pipeline/extractor.py` uses PyMuPDF to extract text spans with font metadata.
- `pipeline/llm_parser.py` sends compact text to Gemini and parses structured JSON back.
- `pipeline/md_formatter.py` renders parsed elements as Markdown with correct heading levels.
- `pipeline/worker.py` runs per-document processing in parallel using `ThreadPoolExecutor`.
- `main.py` is the CLI entrypoint; all behavior is driven by `argparse` flags.

## Coding Guidelines

- Keep modules focused on one responsibility. Do not merge extraction, parsing, and formatting into a single function.
- Use explicit function names and short docstrings.
- Prefer deterministic, testable functions. Side effects (file I/O, network calls) must be isolated.
- Do not hardcode file paths or model names; use the CLI args passed through `run_batch`.
- Avoid large refactors unless requested.

## Dependency Guidance

- Use `PyMuPDF` (`fitz`) for PDF reading. Do not use `pdfplumber` or `pdfminer` unless a documented limitation requires it.
- Use `google-generativeai` for Gemini calls. Do not introduce other LLM client libraries.
- Use `pytest` for tests. Keep unit tests fast — do not call the Gemini API or open real PDFs in unit tests.

## Change Expectations

When modifying behavior:

1. Keep existing CLI flag defaults working.
2. Document new flags in `README.md`.
3. Prefer adding optional parameters over changing existing function signatures.
4. Add or update tests when adding new logic.

## Validation

- Run `pytest tests/` after every change.
- For end-to-end validation, place a sample PDF in `samples/` and run `python main.py --input-dir ./samples --output-dir ./output`.
- Inspect the generated `.md` file to verify heading hierarchy is correct before committing.
