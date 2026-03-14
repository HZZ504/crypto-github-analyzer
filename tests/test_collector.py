import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from unittest.mock import patch, MagicMock
from config import Config
from collector.commits import fetch_commits
from collector.issues import fetch_issues, fetch_pulls
from collector.releases import fetch_releases
from collector.contributors import fetch_contributors
from collector.org import fetch_org_repos

import pytest


@pytest.fixture
def config():
    return Config(token="test-token", months=12)


def mock_response(data, has_next=False):
    resp = MagicMock()
    resp.json.return_value = data
    resp.raise_for_status.return_value = None
    resp.links = {"next": {"url": "http://next"}} if has_next else {}
    return resp


@patch("collector.client.requests.get")
def test_fetch_commits(mock_get, config):
    mock_get.return_value = mock_response([{"sha": "abc", "commit": {"message": "test"}}])
    result = fetch_commits(config, "ethereum", "go-ethereum")
    assert len(result) == 1
    assert result[0]["sha"] == "abc"


@patch("collector.client.requests.get")
def test_fetch_issues(mock_get, config):
    mock_get.return_value = mock_response([{"number": 1, "labels": [{"name": "bug"}]}])
    result = fetch_issues(config, "ethereum", "go-ethereum")
    assert len(result) == 1


@patch("collector.client.requests.get")
def test_fetch_pulls(mock_get, config):
    mock_get.return_value = mock_response([{"number": 10, "merged_at": "2025-06-01T00:00:00Z"}])
    result = fetch_pulls(config, "ethereum", "go-ethereum")
    assert len(result) == 1


@patch("collector.client.requests.get")
def test_fetch_releases(mock_get, config):
    mock_get.return_value = mock_response([{"tag_name": "v1.0"}])
    result = fetch_releases(config, "ethereum", "go-ethereum")
    assert len(result) == 1


@patch("collector.client.requests.get")
def test_fetch_org_repos(mock_get, config):
    repos = [{"full_name": f"org/repo{i}"} for i in range(15)]
    mock_get.return_value = mock_response(repos)
    result = fetch_org_repos(config, "org")
    assert len(result) == 10  # top_n default
