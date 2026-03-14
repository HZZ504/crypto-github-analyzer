from collector.client import paginated_get
from config import Config


def fetch_org_repos(config: Config, org: str) -> list[dict]:
    """Fetch org repos sorted by most recently pushed."""
    repos = paginated_get(config, f"/orgs/{org}/repos", {"sort": "pushed", "direction": "desc"})
    return repos[:config.top_n]
