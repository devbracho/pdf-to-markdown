"""Convert a parsed document structure list into a Markdown string."""

_LEVEL_TO_HEADING = {
    "titolo": "#",
    "capo": "##",
    "articolo": "###",
    "comma": "####",
}


def to_markdown(elements: list[dict]) -> str:
    """Render a list of parsed document elements to Markdown.

    Each element is expected to have:
      - "level":   titolo | capo | articolo | comma | text
      - "heading": heading text (for titolo/capo/articolo) or None
      - "content": full text of the element
    """
    lines: list[str] = []

    for el in elements:
        level = el.get("level", "text")
        heading = el.get("heading")
        content = (el.get("content") or "").strip()

        if not content:
            continue

        if level in _LEVEL_TO_HEADING:
            marker = _LEVEL_TO_HEADING[level]
            title_text = heading if heading else content
            lines.append(f"{marker} {title_text}")
            # Append body content beneath the heading when it differs
            if heading and content != heading:
                lines.append("")
                lines.append(content)
        else:
            lines.append(content)

        lines.append("")  # blank line after every element

    return "\n".join(lines).rstrip() + "\n"
