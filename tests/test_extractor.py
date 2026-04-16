from pipeline.extractor import spans_to_plain_text


def test_bold_span_gets_prefix():
    spans = [{"text": "TITOLO I", "flags": 16, "size": 12.0, "font": "Arial-Bold", "page": 1}]
    result = spans_to_plain_text(spans)
    assert result == "[bold] TITOLO I"


def test_normal_span_has_no_prefix():
    spans = [{"text": "testo normale", "flags": 0, "size": 10.0, "font": "Arial", "page": 1}]
    result = spans_to_plain_text(spans)
    assert result == "testo normale"


def test_mixed_spans_join_with_newline():
    spans = [
        {"text": "TITOLO I", "flags": 16, "size": 12.0, "font": "Arial-Bold", "page": 1},
        {"text": "testo corpo", "flags": 0, "size": 10.0, "font": "Arial", "page": 1},
    ]
    result = spans_to_plain_text(spans)
    assert result == "[bold] TITOLO I\ntesto corpo"


def test_empty_spans_returns_empty_string():
    assert spans_to_plain_text([]) == ""
