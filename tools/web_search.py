import os
from tavily import TavilyClient

def search_web(query: str, max_results: int = 6) -> list[dict]:
    """Search the public web and return normalized source records."""
    api_key = os.getenv("TAVILY_API_KEY")
    client = TavilyClient(api_key=api_key) if api_key else TavilyClient()
    response = client.search(
        query=query,
        search_depth="advanced",
        max_results=max_results,
        include_answer=False,
        include_raw_content=True,
    )
    sources = []
    for item in response.get("results", []):
        sources.append({
            "title": item.get("title", "Untitled source"),
            "url": item.get("url", ""),
            "content": item.get("raw_content") or item.get("content", ""),
            "score": item.get("score"),
        })
    return sources
