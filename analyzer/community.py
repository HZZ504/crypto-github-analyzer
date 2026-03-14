from datetime import datetime, timezone, timedelta


def analyze_community(contributors: list[dict], commits: list[dict], months: int = 12) -> dict:
    """Analyze community health: active contributors, core retention, new growth."""
    now = datetime.now(timezone.utc)
    recent_cutoff = now - timedelta(days=90)

    # Track active authors and first-seen dates
    recent_authors = set()
    first_seen = {}
    for c in commits:
        author = (c.get("author") or {}).get("login", "unknown")
        date_str = c.get("commit", {}).get("author", {}).get("date", "")
        if not date_str:
            continue
        dt = datetime.fromisoformat(date_str.replace("Z", "+00:00"))
        if dt >= recent_cutoff:
            recent_authors.add(author)
        if author not in first_seen or dt < first_seen[author]:
            first_seen[author] = dt

    active_count = len(recent_authors)
    active_score = min(10, active_count / 5 * 10) if active_count > 0 else 0

    # Core developer retention (top 5 by contributions)
    top5 = [c["login"] for c in sorted(
        contributors, key=lambda x: x.get("contributions", 0), reverse=True
    )[:5]]
    core_active = sum(1 for dev in top5 if dev in recent_authors)
    retention_score = (core_active / max(len(top5), 1)) * 10

    # New contributors in recent 3 months
    new_contributors = [a for a, dt in first_seen.items()
                        if dt >= recent_cutoff and a in recent_authors]
    new_count = len(new_contributors)
    new_score = min(10, new_count / 3 * 10) if new_count > 0 else 0

    score = active_score * 0.3 + retention_score * 0.4 + new_score * 0.3

    return {
        "score": round(score, 1),
        "active_contributors": active_count,
        "core_retention": core_active,
        "core_total": len(top5),
        "new_contributors": new_count,
    }
