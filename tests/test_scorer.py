import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from analyzer.scorer import compute_overall, compute_trend, compute_risks


def test_overall_rating_A():
    result = compute_overall(9.0, 8.5, 8.0)
    assert result["rating"] == "A"
    assert result["score"] >= 8.0


def test_overall_rating_D():
    result = compute_overall(2.0, 1.0, 3.0)
    assert result["rating"] == "D"


def test_trend_rising():
    monthly = {f"2025-{m:02d}": 50 for m in range(1, 10)}
    monthly.update({f"2025-{m:02d}": 80 for m in range(10, 13)})
    trend = compute_trend(monthly)
    assert trend == "rising"


def test_trend_declining():
    monthly = {f"2025-{m:02d}": 80 for m in range(1, 10)}
    monthly.update({f"2025-{m:02d}": 30 for m in range(10, 13)})
    trend = compute_trend(monthly)
    assert trend == "declining"


def test_trend_stable():
    monthly = {f"2025-{m:02d}": 50 for m in range(1, 13)}
    trend = compute_trend(monthly)
    assert trend == "stable"


def test_risks_bug_fix_rate():
    risks = compute_risks(bug_fix_rate=0.3, monthly_commits=[100, 100, 100],
                          last_release_days=10, avg_issue_response_days=5,
                          core_devs_absent=[])
    assert any("quality" in r.lower() for r in risks)


def test_risks_release_stagnation():
    risks = compute_risks(bug_fix_rate=0.8, monthly_commits=[100, 100, 100],
                          last_release_days=120, avg_issue_response_days=5,
                          core_devs_absent=[])
    assert any("release" in r.lower() for r in risks)


def test_risks_none():
    risks = compute_risks(bug_fix_rate=0.8, monthly_commits=[100, 100, 100],
                          last_release_days=30, avg_issue_response_days=5,
                          core_devs_absent=[])
    assert len(risks) == 0
