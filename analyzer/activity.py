from collections import Counter, defaultdict
from datetime import datetime, timezone, timedelta
import statistics


def analyze_activity(commits: list[dict], months: int = 12) -> dict:
    """Analyze commit activity: frequency, stability, module coverage."""
    monthly = _group_by_month(commits, months)
    # Ensure all months in the window are represented (including zeros)
    all_months = _generate_month_keys(months)
    counts = [len(monthly.get(m, [])) for m in all_months]
    # Also update monthly dict to include zero months for output
    for m in all_months:
        if m not in monthly:
            monthly[m] = []

    monthly_avg = sum(counts) / max(len(counts), 1)
    avg_score = _score_monthly_avg(monthly_avg)

    cv = (statistics.stdev(counts) / monthly_avg) if monthly_avg > 0 and len(counts) > 1 else 1.0
    stability_score = max(0, min(10, 10 * (1 - cv)))

    modules = _detect_modules(commits)
    recent_modules = _detect_modules([c for c in commits if _is_recent(c, 3)])
    coverage = len(recent_modules) / max(len(modules), 1)
    coverage_score = min(10, coverage * 10)

    score = avg_score * 0.4 + stability_score * 0.3 + coverage_score * 0.3

    return {
        "score": round(score, 1),
        "monthly_avg": round(monthly_avg, 1),
        "monthly_counts": {m: len(v) for m, v in sorted(monthly.items())},
        "stability_score": round(stability_score, 1),
        "coverage_score": round(coverage_score, 1),
        "modules": modules,
        "recent_modules": recent_modules,
    }


def detect_monorepo(commits: list[dict], min_dirs: int = 3) -> dict:
    """Detect if a repo is a monorepo based on commit file paths."""
    dir_commits = Counter()
    for c in commits:
        seen = set()
        for f in c.get("files", []):
            parts = f.get("filename", "").split("/")
            if len(parts) >= 2:
                top_dir = parts[0]
                if top_dir not in seen:
                    dir_commits[top_dir] += 1
                    seen.add(top_dir)
    active_dirs = {d: count for d, count in dir_commits.items() if count >= 5}
    is_mono = len(active_dirs) >= min_dirs
    return {"is_monorepo": is_mono, "sub_projects": list(active_dirs.keys())}


def _group_by_month(commits: list[dict], months: int) -> dict:
    monthly = defaultdict(list)
    for c in commits:
        date_str = c.get("commit", {}).get("author", {}).get("date", "")
        if date_str:
            dt = datetime.fromisoformat(date_str.replace("Z", "+00:00"))
            key = dt.strftime("%Y-%m")
            monthly[key].append(c)
    return monthly


def _score_monthly_avg(avg: float) -> float:
    if avg >= 100:
        return 10.0
    if avg >= 30:
        return 5.0 + (avg - 30) / 70 * 5
    return max(0, avg / 30 * 5)


def _detect_modules(commits: list[dict]) -> set:
    modules = set()
    for c in commits:
        for f in c.get("files", []):
            parts = f.get("filename", "").split("/")
            if len(parts) >= 2:
                modules.add(parts[0] + "/" + parts[1])
    return modules


def _generate_month_keys(months: int) -> list:
    """Generate YYYY-MM keys for the past N months."""
    now = datetime.now(timezone.utc)
    keys = []
    for i in range(months):
        dt = now - timedelta(days=30 * (months - 1 - i))
        keys.append(dt.strftime("%Y-%m"))
    # deduplicate while preserving order
    seen = set()
    result = []
    for k in keys:
        if k not in seen:
            seen.add(k)
            result.append(k)
    return result


def _is_recent(commit: dict, months: int) -> bool:
    date_str = commit.get("commit", {}).get("author", {}).get("date", "")
    if not date_str:
        return False
    dt = datetime.fromisoformat(date_str.replace("Z", "+00:00"))
    cutoff = datetime.now(timezone.utc) - timedelta(days=months * 30)
    return dt >= cutoff
