from datetime import datetime
import statistics


def analyze_quality(issues: list[dict], pulls: list[dict]) -> dict:
    """Analyze code quality: bug fix rate, fix speed, PR merge speed."""
    bug_issues = [i for i in issues if _is_bug(i)]
    closed_bugs = [i for i in bug_issues if i["state"] == "closed"]

    bug_fix_rate = len(closed_bugs) / max(len(bug_issues), 1) if bug_issues else 1.0
    fix_rate_score = bug_fix_rate * 10

    fix_days = [_days_between(b["created_at"], b["closed_at"])
                for b in closed_bugs if b.get("closed_at")]
    median_fix_days = statistics.median(fix_days) if fix_days else float("inf")
    fix_speed_score = _score_days(median_fix_days, fast=2, slow=30)

    merged_prs = [p for p in pulls if p.get("merged_at")]
    merge_days = [_days_between(p["created_at"], p["merged_at"]) for p in merged_prs]
    median_merge_days = statistics.median(merge_days) if merge_days else float("inf")
    merge_speed_score = _score_days(median_merge_days, fast=1, slow=14)

    score = fix_rate_score * 0.4 + fix_speed_score * 0.3 + merge_speed_score * 0.3

    return {
        "score": round(score, 1),
        "bug_fix_rate": round(bug_fix_rate, 2),
        "median_fix_days": round(median_fix_days, 1) if median_fix_days != float("inf") else None,
        "median_merge_days": round(median_merge_days, 1) if median_merge_days != float("inf") else None,
        "total_bugs": len(bug_issues),
        "closed_bugs": len(closed_bugs),
        "merged_prs": len(merged_prs),
    }


def _is_bug(issue: dict) -> bool:
    labels = [label["name"].lower() for label in issue.get("labels", [])]
    return "bug" in labels


def _days_between(start: str, end: str) -> float:
    s = datetime.fromisoformat(start.replace("Z", "+00:00"))
    e = datetime.fromisoformat(end.replace("Z", "+00:00"))
    return max(0, (e - s).total_seconds() / 86400)


def _score_days(median: float, fast: float, slow: float) -> float:
    if median == float("inf"):
        return 0.0
    if median <= fast:
        return 10.0
    if median >= slow:
        return 0.0
    return 10 * (1 - (median - fast) / (slow - fast))
