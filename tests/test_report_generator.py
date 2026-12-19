from src.report_generator import build_csv, build_pdf_report


def test_csv_export_contains_article_title():
    articles = [{
        "title": "Sample news", "description": "Sample description",
        "source": "Example", "published_at": "2026-01-01",
        "url": "https://example.com",
    }]
    data = build_csv(articles)
    assert b"Sample news" in data


def test_pdf_export_returns_pdf_bytes():
    data = build_pdf_report("Example Co", [], "Summary")
    assert data.startswith(b"%PDF")
