from collector.client import paginated_get
from config import Config


def fetch_releases(config: Config, owner: str, repo: str) -> list[dict]:
    """Fetch all releases."""
    return paginated_get(config, f"/repos/{owner}/{repo}/releases")
