# Crypto GitHub Analyzer

A command-line tool for analyzing the GitHub health of crypto projects. It evaluates development activity, code quality, and community engagement, then generates a comprehensive report with scores, trends, and risk alerts.

## Features

- **Development Activity** — commit frequency, monthly trends, module-level activity, monorepo detection
- **Code Quality** — bug fix rate, median fix time, PR merge speed
- **Community Health** — active contributors, core developer retention, new contributor growth
- **Overall Rating** — weighted score (A/B/C/D) combining activity (35%), quality (35%), community (30%)
- **Trend Analysis** — detects rising, stable, or declining development momentum
- **Risk Alerts** — core dev attrition, low bug fix rate, release stagnation, slow issue response
- **Organization Mode** — analyze top N repos across an entire GitHub org

## Installation

```bash
pip install -r requirements.txt
```

## Usage

Set your GitHub token:

```bash
export GITHUB_TOKEN=ghp_xxxxxxxxxxxx
```

Analyze a single repository:

```bash
python main.py ethereum/go-ethereum
```

Analyze an organization (top 10 repos by stars):

```bash
python main.py solana --top 10
```

### Options

| Flag | Default | Description |
|------|---------|-------------|
| `--token` | `$GITHUB_TOKEN` | GitHub Personal Access Token |
| `--top` | 10 | Number of top repos to analyze in org mode |
| `--months` | 12 | Analysis window in months |

## Project Structure

```
├── main.py              # CLI entry point (Typer)
├── config.py            # Configuration dataclass
├── collector/           # GitHub API data fetchers
│   ├── client.py        # HTTP client with rate-limit handling
│   ├── commits.py       # Commit history
│   ├── issues.py        # Issues & pull requests
│   ├── releases.py      # Release history
│   ├── contributors.py  # Contributor stats & repo info
│   └── org.py           # Organization repo listing
├── analyzer/            # Data analysis modules
│   ├── activity.py      # Commit activity & monorepo detection
│   ├── quality.py       # Code quality metrics
│   ├── community.py     # Community health metrics
│   └── scorer.py        # Overall scoring, trends & risk detection
├── reporter/
│   └── terminal.py      # Rich terminal output
└── tests/               # Unit tests (pytest)
```

## Running Tests

```bash
pytest
```

## License

MIT
