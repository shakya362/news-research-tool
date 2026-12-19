from src.services.news_service import normalize_articles


def test_normalize_articles_removes_duplicate_urls():
    raw = [
        {"title": "A", "url": "https://example.com/a", "source": {"name": "Source A"}},
        {"title": "A duplicate", "url": "https://example.com/a", "source": {"name": "Source A"}},
        {"title": "B", "url": "https://example.com/b", "source": {"name": "Source B"}},
    ]
    result = normalize_articles(raw)
    assert len(result) == 2
    assert result[0]["title"] == "A"
    assert result[1]["source"] == "Source B"


def test_normalize_articles_handles_missing_fields():
    result = normalize_articles([{}])
    assert result[0]["title"] == "Title unavailable"
    assert result[0]["source"] == "Unknown source"
