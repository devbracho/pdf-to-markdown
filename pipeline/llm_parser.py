"""Gemini API integration for document structure detection."""

import json
import os
import time

import google.generativeai as genai

from pipeline.logger import get_logger

logger = get_logger(__name__)

_PROMPT_TEMPLATE = """\
You are an expert in Italian urban planning regulations (NTA, PRG, etc.).
You receive raw text extracted from a PDF. Lines prefixed with [bold] were \
rendered in bold in the original document.

Identify the document hierarchy and return ONLY a valid JSON array. \
No explanation, no markdown code fence.

Hierarchy levels:
- "titolo"   → top-level title section  (e.g. "TITOLO I – DISPOSIZIONI GENERALI")
- "capo"     → chapter within a titolo  (e.g. "CAPO I – DEFINIZIONI")
- "articolo" → article heading          (e.g. "Art. 1 – Oggetto")
- "comma"    → numbered sub-paragraph   (e.g. "1. Il presente piano...")
- "text"     → body text belonging to the nearest article

Each JSON item must have exactly these keys:
{{
  "level":   "<titolo|capo|articolo|comma|text>",
  "heading": "<heading text for titolo/capo/articolo, else null>",
  "content": "<full text of this element>"
}}

Input text:
---
{text}
---
"""

# Stay comfortably within the model's context window per call.
_MAX_CHARS_PER_CHUNK = 28_000
_RETRY_ATTEMPTS = 3
_RETRY_DELAY_SECONDS = 5


def _build_model(model_name: str) -> genai.GenerativeModel:
    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        raise EnvironmentError("GEMINI_API_KEY environment variable is not set.")
    genai.configure(api_key=api_key)
    return genai.GenerativeModel(model_name)


def _call_with_retry(model: genai.GenerativeModel, prompt: str) -> str:
    for attempt in range(1, _RETRY_ATTEMPTS + 1):
        try:
            response = model.generate_content(prompt)
            return response.text
        except Exception as exc:  # noqa: BLE001
            logger.warning(
                "LLM call attempt %d/%d failed: %s", attempt, _RETRY_ATTEMPTS, exc
            )
            if attempt < _RETRY_ATTEMPTS:
                time.sleep(_RETRY_DELAY_SECONDS)
    raise RuntimeError(f"LLM call failed after {_RETRY_ATTEMPTS} attempts.")


def _parse_json_response(raw: str) -> list[dict]:
    """Strip accidental markdown fences and parse the JSON array."""
    text = raw.strip()
    if text.startswith("```"):
        # Remove opening fence line and closing fence
        text = text.split("\n", 1)[-1]
        text = text.rsplit("```", 1)[0]
    return json.loads(text)


def parse_structure(plain_text: str, model_name: str) -> list[dict]:
    """Send plain text to Gemini and return a list of structured document elements.

    Automatically splits the input into chunks when it exceeds the per-call
    character limit, then merges the results.
    """
    model = _build_model(model_name)

    chunks = [
        plain_text[i : i + _MAX_CHARS_PER_CHUNK]
        for i in range(0, len(plain_text), _MAX_CHARS_PER_CHUNK)
    ]

    all_elements: list[dict] = []
    for i, chunk in enumerate(chunks, start=1):
        logger.info("  Parsing chunk %d/%d ...", i, len(chunks))
        prompt = _PROMPT_TEMPLATE.format(text=chunk)
        raw = _call_with_retry(model, prompt)
        elements = _parse_json_response(raw)
        all_elements.extend(elements)

    return all_elements
