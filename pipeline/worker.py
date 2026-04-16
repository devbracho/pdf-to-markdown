"""Parallel batch runner."""

import traceback
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

from pipeline.extractor import extract_blocks, spans_to_plain_text
from pipeline.llm_parser import parse_structure
from pipeline.md_formatter import to_markdown
from pipeline.logger import get_logger

logger = get_logger(__name__)


def process_one(
    pdf_path: Path, output_dir: Path, model: str, overwrite: bool
) -> dict:
    """Convert a single PDF to a Markdown file.

    Returns a result dict with keys: file, status, output (on success),
    error (on failure).
    """
    stem = pdf_path.stem
    out_path = output_dir / f"{stem}.md"

    if out_path.exists() and not overwrite:
        logger.info("Skipping (already exists): %s", out_path.name)
        return {"file": pdf_path.name, "status": "skipped"}

    try:
        logger.info("Processing: %s", pdf_path.name)
        spans = extract_blocks(pdf_path)
        plain = spans_to_plain_text(spans)
        elements = parse_structure(plain, model)
        markdown = to_markdown(elements)
        out_path.write_text(markdown, encoding="utf-8")
        logger.info("  → %s", out_path.name)
        return {"file": pdf_path.name, "status": "ok", "output": str(out_path)}
    except Exception as exc:  # noqa: BLE001
        logger.error("Failed: %s — %s", pdf_path.name, exc)
        logger.debug(traceback.format_exc())
        return {"file": pdf_path.name, "status": "error", "error": str(exc)}


def run_batch(
    pdf_files: list[Path],
    output_dir: Path,
    workers: int,
    model: str,
    overwrite: bool,
) -> list[dict]:
    """Process a list of PDFs in parallel and return a list of result records."""
    results: list[dict] = []

    with ThreadPoolExecutor(max_workers=workers) as executor:
        futures = {
            executor.submit(process_one, pdf, output_dir, model, overwrite): pdf
            for pdf in pdf_files
        }
        for future in as_completed(futures):
            results.append(future.result())

    return results
