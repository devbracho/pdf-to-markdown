#!/usr/bin/env python3
"""PDF to Markdown batch pipeline.

Usage:
    python main.py --input-dir ./samples --output-dir ./output
    python main.py --input-dir ./samples --output-dir ./output --workers 8 --model gemini-1.5-pro
"""

import argparse
import sys
from pathlib import Path

from pipeline.worker import run_batch
from pipeline.logger import get_logger

logger = get_logger(__name__)


def parse_args(argv=None):
    parser = argparse.ArgumentParser(
        description="Convert a folder of PDFs to structured Markdown using Gemini."
    )
    parser.add_argument(
        "--input-dir",
        required=True,
        type=Path,
        help="Folder containing input PDF files.",
    )
    parser.add_argument(
        "--output-dir",
        required=True,
        type=Path,
        help="Folder where .md files will be written.",
    )
    parser.add_argument(
        "--workers",
        type=int,
        default=4,
        help="Number of parallel workers (default: 4).",
    )
    parser.add_argument(
        "--model",
        default="gemini-1.5-pro",
        help="Gemini model name (default: gemini-1.5-pro).",
    )
    parser.add_argument(
        "--overwrite",
        action="store_true",
        help="Re-process files that already have a .md output.",
    )
    return parser.parse_args(argv)


def main(argv=None):
    args = parse_args(argv)

    if not args.input_dir.is_dir():
        logger.error("Input directory not found: %s", args.input_dir)
        sys.exit(1)

    args.output_dir.mkdir(parents=True, exist_ok=True)

    pdf_files = sorted(args.input_dir.glob("*.pdf"))
    if not pdf_files:
        logger.warning("No PDF files found in %s", args.input_dir)
        sys.exit(0)

    logger.info(
        "Found %d PDF(s). Starting batch with %d worker(s).",
        len(pdf_files),
        args.workers,
    )

    results = run_batch(
        pdf_files=pdf_files,
        output_dir=args.output_dir,
        workers=args.workers,
        model=args.model,
        overwrite=args.overwrite,
    )

    ok = sum(1 for r in results if r["status"] == "ok")
    skipped = sum(1 for r in results if r["status"] == "skipped")
    failed = sum(1 for r in results if r["status"] == "error")

    logger.info("Done. %d succeeded, %d skipped, %d failed.", ok, skipped, failed)

    if failed:
        for r in results:
            if r["status"] == "error":
                logger.error("  FAILED: %s — %s", r["file"], r.get("error", "unknown"))
        sys.exit(1)


if __name__ == "__main__":
    main()
