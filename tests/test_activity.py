import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from analyzer.activity import analyze_activity, detect_monorepo
from datetime import datetime, timedelta


def make_commits(monthly_counts: list[int]) -> list[dict]:
    """Generate fake commits with dates spread across months."""
    commits = []
    now = datetime.utcnow()
    for i, count in enumerate(monthly_counts):
        month_date = now - timedelta(days=30 * (len(monthly_counts) - 1 - i))
        for j in range(count):
            commits.append({
                "sha": f"sha-{i}-{j}",
                "commit": {
                    "author": {"date": (month_date + timedelta(hours=j)).isoformat() + "Z"},
                    "message": f"commit {j}"
                },
                "files": [{"filename": f"src/module{j % 3}/file.py"}]
            })
    return commits


def test_high_activity():
    commits = make_commits([120] * 12)
    result = analyze_activity(commits, months=12)
    assert result["score"] >= 8.0
    assert result["monthly_avg"] >= 100


def test_low_activity():
    commits = make_commits([5] * 12)
    result = analyze_activity(commits, months=12)
    assert result["score"] <= 7.0  # low commits but stable and full module coverage


def test_unstable_activity():
    commits = make_commits([0, 200, 0, 200, 0, 200, 0, 200, 0, 200, 0, 200])
    result = analyze_activity(commits, months=12)
    assert result["stability_score"] < 5.0


def test_detects_monorepo():
    commits = []
    # 4 distinct top-level directories, each with 10+ commits
    for pkg in ["packages", "apps", "services", "tools"]:
        for i in range(10):
            commits.append({"files": [{"filename": f"{pkg}/sub/file{i}.ts"}]})
    result = detect_monorepo(commits)
    assert result["is_monorepo"] is True
    assert len(result["sub_projects"]) >= 3


def test_not_monorepo():
    commits = [{"files": [{"filename": f"src/main{i}.py"}]} for i in range(20)]
    result = detect_monorepo(commits)
    assert result["is_monorepo"] is False
