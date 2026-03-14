def compute_overall(activity: float, quality: float, community: float) -> dict:
    """Compute overall score and letter rating."""
    score = activity * 0.35 + quality * 0.35 + community * 0.30
    if score >= 8:
        rating = "A"
    elif score >= 6:
        rating = "B"
    elif score >= 4:
        rating = "C"
    else:
        rating = "D"
    return {"score": round(score, 1), "rating": rating}


def compute_trend(monthly_counts: dict[str, int]) -> str:
    """Compare recent 3 months vs prior months."""
    sorted_months = sorted(monthly_counts.keys())
    if len(sorted_months) < 4:
        return "stable"
    recent = sorted_months[-3:]
    prior = sorted_months[:-3]
    recent_avg = sum(monthly_counts[m] for m in recent) / len(recent)
    prior_avg = sum(monthly_counts[m] for m in prior) / max(len(prior), 1)
    if prior_avg == 0:
        return "rising" if recent_avg > 0 else "stable"
    change = (recent_avg - prior_avg) / prior_avg
    if change > 0.1:
        return "rising"
    if change < -0.1:
        return "declining"
    return "stable"


def compute_risks(
    bug_fix_rate: float,
    monthly_commits: list,
    last_release_days=None,
    avg_issue_response_days=None,
    core_devs_absent=None,
) -> list:
    """Generate risk alerts based on thresholds."""
    core_devs_absent = core_devs_absent or []
    risks = []
    if core_devs_absent:
        names = ", ".join(core_devs_absent)
        risks.append(f"Core developer attrition risk: {names} inactive 2+ months")
    if bug_fix_rate < 0.5:
        risks.append(f"Quality concern: bug fix rate {bug_fix_rate:.0%}")
    if len(monthly_commits) >= 3 and all(
        monthly_commits[i] > monthly_commits[i + 1]
        for i in range(len(monthly_commits) - 3, len(monthly_commits) - 1)
    ):
        risks.append("Development momentum declining: commits down 3+ consecutive months")
    if last_release_days is not None and last_release_days > 90:
        risks.append(f"Release stagnation: no release in {last_release_days} days")
    if avg_issue_response_days is not None and avg_issue_response_days > 14:
        risks.append(f"Community response slow: avg issue response {avg_issue_response_days:.1f} days")
    return risks
