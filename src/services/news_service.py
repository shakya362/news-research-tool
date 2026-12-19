"""NewsAPI retrieval and article normalization."""
from functools import lru_cache


def fetch_news(query, api_key, from_date, to_date, page_size=20, language="en"):
    if not api_key:
        raise ValueError("NEWS_API_KEY is missing. Add it to your local .env file.")
    if not query or not query.strip():
        return []
    from newsapi import NewsApiClient
    client = NewsApiClient(api_key=api_key)
    response = client.get_everything(
        q=query.strip(),
        from_param=from_date.isoformat() if from_date else None,
        to=to_date.isoformat() if to_date else None,
        language=language,
        sort_by="publishedAt",
        page_size=min(max(int(page_size), 1), 100),
    )
    status = response.get("status")
    if status != "ok":
        raise RuntimeError(response.get("message", "NewsAPI returned an unsuccessful response."))
    return response.get("articles", [])


def normalize_articles(raw_articles):
    """Return stable, display-friendly article dictionaries and remove URL duplicates."""
    normalized, seen = [], set()
    for article in raw_articles or []:
        url = (article.get("url") or "").strip()
        if url and url in seen:
            continue
        if url:
            seen.add(url)
        source_obj = article.get("source") or {}
        normalized.append({
            "title": article.get("title") or "Title unavailable",
            "description": article.get("description") or "Description unavailable.",
            "source": source_obj.get("name") or "Unknown source",
            "published_at": article.get("publishedAt") or "",
            "url": url,
            "author": article.get("author") or "",
        })
    return normalized
