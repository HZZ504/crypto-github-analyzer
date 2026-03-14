from datetime import datetime, timedelta

import requests

from collector.client import paginated_get, API_BASE
from config import Config


def fetch_commits(config: Config, owner: str, repo: str) -> list[dict]:
    """Fetch commits within the analysis window."""
    since = (datetime.utcnow() - timedelta(days=config.months * 30)).isoformat() + "Z"
    return paginated_get(config, f"/repos/{owner}/{repo}/commits", {"since": since})


def fetch_commit_files(config: Config, owner: str, repo: str, sha: str) -> list[dict]:
    """Fetch files changed in a single commit (for module detection)."""
    resp = requests.get(f"{API_BASE}/repos/{owner}/{repo}/commits/{sha}",
                        headers=config.headers)
    resp.raise_for_status()
    return resp.json().get("files", [])
