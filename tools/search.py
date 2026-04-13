from ddgs import DDGS


def search(query: str, max_results: int = 5) -> list[dict]:
    """Search the web using DuckDuckGo. Returns list of {title, href, body}."""
    results = list(DDGS().text(query, max_results=max_results))
    return results
