from datetime import datetime, timedelta

from collector.client import paginated_get
from config import Config


def fetch_issues(config: Config, owner: str, repo: str) -> list[dict]:
    """Fetch all issues within the analysis window."""
    since = (datetime.utcnow() - timedelta(days=config.months * 30)).isoformat() + "Z"
    return paginated_get(config, f"/repos/{owner}/{repo}/issues",
                         {"state": "all", "since": since})


def fetch_pulls(config: Config, owner: str, repo: str) -> list[dict]:
    """Fetch all pull requests."""
    return paginated_get(config, f"/repos/{owner}/{repo}/pulls",
                         {"state": "all", "sort": "created", "direction": "desc"})
