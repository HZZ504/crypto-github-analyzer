import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from analyzer.quality import analyze_quality


def test_high_quality():
    issues = [
        {"number": 1, "labels": [{"name": "bug"}], "state": "closed",
         "created_at": "2025-06-01T00:00:00Z", "closed_at": "2025-06-03T00:00:00Z"},
        {"number": 2, "labels": [{"name": "bug"}], "state": "closed",
         "created_at": "2025-07-01T00:00:00Z", "closed_at": "2025-07-02T00:00:00Z"},
    ]
    pulls = [
        {"number": 10, "created_at": "2025-06-01T00:00:00Z", "merged_at": "2025-06-02T00:00:00Z"},
    ]
    result = analyze_quality(issues, pulls)
    assert result["score"] >= 8.0
    assert result["bug_fix_rate"] == 1.0


def test_low_quality():
    issues = [
        {"number": i, "labels": [{"name": "bug"}], "state": "open",
         "created_at": "2025-06-01T00:00:00Z", "closed_at": None}
        for i in range(10)
    ]
    pulls = [
        {"number": 10, "created_at": "2025-01-01T00:00:00Z", "merged_at": "2025-04-01T00:00:00Z"},
    ]
    result = analyze_quality(issues, pulls)
    assert result["score"] <= 3.0
    assert result["bug_fix_rate"] == 0.0


def test_no_bugs():
    result = analyze_quality([], [])
    assert result["bug_fix_rate"] == 1.0
    assert result["total_bugs"] == 0
