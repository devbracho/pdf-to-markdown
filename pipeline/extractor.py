from pathlib import Path

import fitz  # PyMuPDF


def extract_blocks(pdf_path: Path) -> list[dict]:
    """Extract text spans from all pages of a PDF.

    Each span contains: text, font size, flags (bold/italic bitmask),
    font name, and page number (1-based).
    """
    doc = fitz.open(str(pdf_path))
    spans: list[dict] = []

    for page_num in range(len(doc)):
        page = doc[page_num]
        for block in page.get_text("dict")["blocks"]:
            if "lines" not in block:
                continue
            for line in block["lines"]:
                for span in line["spans"]:
                    text = span["text"].strip()
                    if not text:
                        continue
                    spans.append(
                        {
                            "text": text,
                            "size": round(span["size"], 1),
                            "flags": span["flags"],
                            "font": span["font"],
                            "page": page_num + 1,
                        }
                    )

    doc.close()
    return spans


def spans_to_plain_text(spans: list[dict]) -> str:
    """Produce a compact plain-text representation of spans for LLM ingestion.

    Bold spans (flags & 16) are prefixed with [bold] so the LLM can use
    visual weight as a structural signal.
    """
    lines: list[str] = []
    for span in spans:
        prefix = "[bold] " if span["flags"] & 16 else ""
        lines.append(f"{prefix}{span['text']}")
    return "\n".join(lines)
