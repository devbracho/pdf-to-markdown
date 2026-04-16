# Skills

Expected assistant skills for this repository.

## PDF Text Extraction

- Extract text spans from PDFs preserving font size, bold/italic flags, and page number.
- Understand PyMuPDF span flags bitmask (bit 4 = bold, bit 1 = italic).
- Filter empty spans and handle multi-page documents cleanly.

## LLM-Based Structure Detection

- Craft clear, minimal prompts for Italian legal document hierarchy detection.
- Handle JSON responses that may be wrapped in markdown fences.
- Split long documents into chunks that fit within the model context window.
- Implement robust retry logic for transient API failures.

## Markdown Formatting

- Map Titolo / Capo / Articolo / Comma to `#` / `##` / `###` / `####` headings.
- Separate heading text from body content within the same element.
- Preserve blank lines between elements for clean RAG ingestion.

## Batch Processing

- Use `ThreadPoolExecutor` for I/O-bound parallel workloads (Gemini API calls + file writes).
- Return structured result records per file (ok / skipped / error) for clean final reporting.
- Skip already-processed files unless explicitly overridden.

## Testing

- Write pure unit tests for formatter and extractor utilities without needing real PDFs.
- Test edge cases: empty content, missing heading, unknown levels, multi-level hierarchy.

## Observability

- Use structured log messages at INFO and ERROR levels.
- Surface per-file failure details in the final batch summary.
