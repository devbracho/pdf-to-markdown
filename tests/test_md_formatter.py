from pipeline.md_formatter import to_markdown


def test_titolo_renders_h1():
    elements = [{"level": "titolo", "heading": "TITOLO I", "content": "TITOLO I"}]
    md = to_markdown(elements)
    assert md.startswith("# TITOLO I")


def test_capo_renders_h2():
    elements = [{"level": "capo", "heading": "CAPO I – DEFINIZIONI", "content": "CAPO I – DEFINIZIONI"}]
    md = to_markdown(elements)
    assert "## CAPO I" in md


def test_articolo_renders_h3():
    elements = [{"level": "articolo", "heading": "Art. 1 – Oggetto", "content": "Art. 1 – Oggetto"}]
    md = to_markdown(elements)
    assert "### Art. 1" in md


def test_comma_renders_h4():
    elements = [{"level": "comma", "heading": None, "content": "1. Il presente piano disciplina l'uso del territorio."}]
    md = to_markdown(elements)
    assert "#### 1." in md


def test_text_renders_as_paragraph():
    elements = [{"level": "text", "heading": None, "content": "Testo di esempio."}]
    md = to_markdown(elements)
    assert "Testo di esempio." in md
    assert not md.startswith("#")


def test_empty_content_is_skipped():
    elements = [{"level": "titolo", "heading": None, "content": ""}]
    md = to_markdown(elements)
    assert md.strip() == ""


def test_heading_and_body_both_appear():
    elements = [
        {
            "level": "articolo",
            "heading": "Art. 3 – Definizioni",
            "content": "Ai fini del presente regolamento si intende per...",
        }
    ]
    md = to_markdown(elements)
    assert "### Art. 3 – Definizioni" in md
    assert "Ai fini del presente regolamento" in md


def test_full_hierarchy():
    elements = [
        {"level": "titolo", "heading": "TITOLO I", "content": "TITOLO I"},
        {"level": "capo", "heading": "CAPO I", "content": "CAPO I"},
        {"level": "articolo", "heading": "Art. 1", "content": "Art. 1 – Oggetto"},
        {"level": "comma", "heading": None, "content": "1. Il piano disciplina l'uso del territorio."},
        {"level": "text", "heading": None, "content": "Testo esplicativo."},
    ]
    md = to_markdown(elements)
    assert "# TITOLO I" in md
    assert "## CAPO I" in md
    assert "### Art. 1" in md
    assert "#### 1." in md
    assert "Testo esplicativo." in md
