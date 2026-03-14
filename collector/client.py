import requests
from config import Config

API_BASE = "https://api.github.com"


def paginated_get(config: Config, endpoint: str, params: dict = None, max_pages: int = 10) -> list:
    """Fetch all pages from a GitHub API endpoint."""
    params = params or {}
    params.setdefault("per_page", 100)
    results = []
    url = f"{API_BASE}{endpoint}"
    for _ in range(max_pages):
        resp = requests.get(url, headers=config.headers, params=params)
        resp.raise_for_status()
        data = resp.json()
        if not data:
            break
        results.extend(data)
        if "next" not in resp.links:
            break
        url = resp.links["next"]["url"]
        params = {}  # URL already contains params
    return results
