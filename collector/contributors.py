import requests

from collector.client import paginated_get, API_BASE
from config import Config


def fetch_contributors(config: Config, owner: str, repo: str) -> list[dict]:
    """Fetch contributor list with commit counts."""
    return paginated_get(config, f"/repos/{owner}/{repo}/contributors")


def fetch_repo_info(config: Config, owner: str, repo: str) -> dict:
    """Fetch basic repo information."""
    resp = requests.get(f"{API_BASE}/repos/{owner}/{repo}",
                        headers=config.headers)
    resp.raise_for_status()
    return resp.json()
