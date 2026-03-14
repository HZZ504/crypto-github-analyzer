import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from analyzer.community import analyze_community
from datetime import datetime, timedelta


def _date(days_ago: int) -> str:
    return (datetime.utcnow() - timedelta(days=days_ago)).isoformat() + "Z"


def test_healthy_community():
    contributors = [{"login": f"dev{i}", "contributions": 100 - i * 10} for i in range(20)]
    commits = [
        {"commit": {"author": {"date": _date(d)}, "message": "x"},
         "author": {"login": f"dev{i}"}}
        for i in range(10) for d in range(0, 60, 20)
    ]
    result = analyze_community(contributors, commits, months=12)
    assert result["score"] >= 7.0
    assert result["core_retention"] >= 4


def test_dead_community():
    contributors = [{"login": "dev0", "contributions": 100}]
    commits = [
        {"commit": {"author": {"date": _date(300)}, "message": "x"},
         "author": {"login": "dev0"}}
    ]
    result = analyze_community(contributors, commits, months=12)
    assert result["score"] <= 3.0
