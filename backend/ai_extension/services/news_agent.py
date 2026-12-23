"""Disease-related news discovery. NewsAPI is preferred when configured; GDELT is fallback."""
import os
import httpx

NEWS_API_URL = "https://newsapi.org/v2/everything"
GDELT_URL = "https://api.gdeltproject.org/api/v2/doc/doc"


def _clean(value: str) -> str:
    return str(value or "").replace('"', "").strip()

async def _newsapi(client: httpx.AsyncClient, location: str, diseases: list[str]) -> dict:
    key = os.getenv("NEWS_API_KEY", "").strip()
    if not key:
        raise RuntimeError("NEWS_API_KEY is not configured")
    disease_query = " OR ".join(f'"{_clean(d)}"' for d in diseases[:5] if _clean(d))
    query = f'({disease_query}) AND (outbreak OR cases OR infection OR hospital OR health) AND "{_clean(location)}"'
    response = await client.get(NEWS_API_URL, params={
        "q": query[:490], "language": os.getenv("NEWS_API_LANGUAGE", "en"),
        "sortBy": "publishedAt", "pageSize": min(20, max(1, int(os.getenv("NEWS_API_PAGE_SIZE", "10")))),
    }, headers={"X-Api-Key": key})
    response.raise_for_status()
    payload = response.json()
    if payload.get("status") != "ok":
        raise RuntimeError(payload.get("message", "NewsAPI returned an error"))
    articles = []
    for a in payload.get("articles", []):
        articles.append({
            "title": a.get("title"), "url": a.get("url"),
            "source": (a.get("source") or {}).get("name"),
            "published_at": a.get("publishedAt"),
            "description": a.get("description"),
            "content": a.get("content"),
            "language": os.getenv("NEWS_API_LANGUAGE", "en"),
            "provider": "NewsAPI"
        })
    return {"available": True, "articles": articles, "source": "NewsAPI",
            "total_results": payload.get("totalResults", len(articles)), "query": query,
            "message": "NewsAPI results are media reports, not verified public-health surveillance. Article content may be truncated by the provider."}

async def _gdelt(client: httpx.AsyncClient, location: str, diseases: list[str]) -> dict:
    terms = " OR ".join(f'"{_clean(d)}"' for d in diseases[:5] if _clean(d))
    query = f'({terms}) AND "{_clean(location)}" AND (outbreak OR cases OR infection OR health)'
    response = await client.get(GDELT_URL, params={
        "query": query, "mode": "ArtList", "format": "json", "maxrecords": 10, "sort": "HybridRel"
    }, headers={"User-Agent": "DiseaseSenseAcademicPrototype/1.0"})
    response.raise_for_status()
    articles = []
    for a in (response.json().get("articles") or [])[:10]:
        articles.append({"title": a.get("title"), "url": a.get("url"),
                         "source": a.get("domain"), "published_at": a.get("seendate"),
                         "description": None, "content": None,
                         "language": a.get("language"), "provider": "GDELT"})
    return {"available": True, "articles": articles, "source": "GDELT fallback",
            "query": query, "message": "GDELT news discovery only; reports are not verified outbreak surveillance."}

async def search_outbreak_news(location: str | None, diseases: list[str]) -> dict:
    if not location:
        return {"available": False, "articles": [], "message": "Enter a city or region to search regional news."}
    if not diseases:
        return {"available": False, "articles": [], "message": "Gemini did not return condition names for news search."}
    try:
        async with httpx.AsyncClient(timeout=25.0) as client:
            try:
                return await _newsapi(client, location, diseases)
            except Exception as news_error:
                fallback = await _gdelt(client, location, diseases)
                fallback["newsapi_fallback_reason"] = type(news_error).__name__
                fallback["message"] += " NewsAPI unavailable; GDELT fallback used."
                return fallback
    except Exception as exc:
        return {"available": False, "articles": [],
                "message": f"News providers unavailable ({type(exc).__name__}). Check network, API key and provider quota."}
