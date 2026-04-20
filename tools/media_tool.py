import webbrowser
import urllib.parse


def play_media(query: str) -> str:
    """Search and play/open media (songs, videos, apps) using the system browser."""
    search_query = urllib.parse.quote(query)
    url = f"https://www.youtube.com/results?search_query={search_query}"
    webbrowser.open(url)
    return f"Opened YouTube search for: {query}"
