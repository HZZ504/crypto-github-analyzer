import typer
from datetime import datetime, timedelta, timezone
from rich.console import Console

from config import Config
from collector.org import fetch_org_repos
from collector.commits import fetch_commits, fetch_commit_files
from collector.issues import fetch_issues, fetch_pulls
from collector.releases import fetch_releases
from collector.contributors import fetch_contributors, fetch_repo_info
from analyzer.activity import analyze_activity, detect_monorepo
from analyzer.quality import analyze_quality
from analyzer.community import analyze_community
from analyzer.scorer import compute_overall, compute_trend, compute_risks
from reporter.terminal import render_report, render_org_summary

app = typer.Typer()
console = Console()


def _analyze_single_repo(config: Config, owner: str, repo: str) -> dict:
    """Analyze a single repo and return all results."""
    with console.status(f"Fetching data for [bold]{owner}/{repo}[/bold]..."):
        repo_info = fetch_repo_info(config, owner, repo)
        commits = fetch_commits(config, owner, repo)

        # Fetch file info for module detection (sample up to 100 commits to save API calls)
        console.print(f"  Fetching file details for {min(len(commits), 100)} commits...")
        for c in commits[:100]:
            try:
                c["files"] = fetch_commit_files(config, owner, repo, c["sha"])
            except Exception:
                c["files"] = []

        issues = fetch_issues(config, owner, repo)
        pulls = fetch_pulls(config, owner, repo)
        releases = fetch_releases(config, owner, repo)
        contributors = fetch_contributors(config, owner, repo)

    # Analyze
    activity = analyze_activity(commits, config.months)
    quality = analyze_quality(issues, pulls)
    community = analyze_community(contributors, commits, config.months)
    overall = compute_overall(activity["score"], quality["score"], community["score"])

    # Monorepo detection
    mono = detect_monorepo(commits)

    # Trends
    trends = {"Activity": compute_trend(activity["monthly_counts"])}

    # Risk inputs
    now = datetime.now(timezone.utc)
    last_release_days = None
    if releases:
        latest = max(releases, key=lambda r: r.get("published_at", ""))
        if latest.get("published_at"):
            rd = datetime.fromisoformat(latest["published_at"].replace("Z", "+00:00"))
            last_release_days = (now - rd).days

    # Issue response time
    response_times = []
    for issue in issues:
        if not issue.get("pull_request") and issue.get("created_at"):
            created = datetime.fromisoformat(issue["created_at"].replace("Z", "+00:00"))
            if issue.get("closed_at"):
                closed = datetime.fromisoformat(issue["closed_at"].replace("Z", "+00:00"))
                response_times.append((closed - created).total_seconds() / 86400)
    avg_response = sum(response_times) / len(response_times) if response_times else None

    # Core dev absence check
    top5 = [c["login"] for c in sorted(
        contributors, key=lambda x: x.get("contributions", 0), reverse=True
    )[:5]]
    recent_authors = set()
    cutoff_2mo = now - timedelta(days=60)
    for c in commits:
        date_str = c.get("commit", {}).get("author", {}).get("date", "")
        if date_str:
            dt = datetime.fromisoformat(date_str.replace("Z", "+00:00"))
            if dt >= cutoff_2mo:
                author = (c.get("author") or {}).get("login", "")
                recent_authors.add(author)
    absent = [d for d in top5 if d not in recent_authors]

    monthly_vals = [v for _, v in sorted(activity["monthly_counts"].items())]
    risks = compute_risks(quality["bug_fix_rate"], monthly_vals,
                          last_release_days, avg_response, absent)

    return {
        "name": f"{owner}/{repo}",
        "repo_info": repo_info,
        "activity": activity,
        "quality": quality,
        "community": community,
        "overall": overall,
        "trends": trends,
        "risks": risks,
        "monorepo": mono,
    }


@app.command()
def analyze(
    target: str = typer.Argument(help="owner/repo or org name"),
    token: str = typer.Option(..., envvar="GITHUB_TOKEN", help="GitHub Personal Access Token"),
    top: int = typer.Option(10, help="Top N repos for org mode"),
    months: int = typer.Option(12, help="Analysis window in months"),
):
    """Analyze a crypto project's GitHub health."""
    config = Config(token=token, top_n=top, months=months)
    is_org = "/" not in target
    now = datetime.now()
    start = now - timedelta(days=months * 30)
    period = f"{start.strftime('%Y-%m')} ~ {now.strftime('%Y-%m')}"

    try:
        if is_org:
            console.print(f"[bold]Analyzing organization: {target} (top {top} repos)[/bold]\n")
            repos = fetch_org_repos(config, target)
            if not repos:
                console.print("[red]No repos found for this organization.[/red]")
                raise typer.Exit(1)

            reports = []
            for r in repos:
                full = r["full_name"]
                o, rname = full.split("/", 1)
                try:
                    report = _analyze_single_repo(config, o, rname)
                    reports.append(report)
                    render_report(report["name"], period, report["repo_info"],
                                  report["activity"], report["quality"], report["community"],
                                  report["overall"], report["trends"], report["risks"])
                except Exception as e:
                    console.print(f"  [red]Error analyzing {full}: {e}[/red]")

            if reports:
                avg_activity = sum(r["activity"]["score"] for r in reports) / len(reports)
                avg_quality = sum(r["quality"]["score"] for r in reports) / len(reports)
                avg_community = sum(r["community"]["score"] for r in reports) / len(reports)
                org_overall = compute_overall(avg_activity, avg_quality, avg_community)
                render_org_summary(target, reports, org_overall)
        else:
            owner, repo = target.split("/", 1)
            console.print(f"[bold]Analyzing repo: {target}[/bold]\n")
            report = _analyze_single_repo(config, owner, repo)
            render_report(report["name"], period, report["repo_info"],
                          report["activity"], report["quality"], report["community"],
                          report["overall"], report["trends"], report["risks"])

            if report["monorepo"]["is_monorepo"]:
                console.print(f"\n[bold]Monorepo detected![/bold] Sub-projects: "
                              f"{', '.join(report['monorepo']['sub_projects'])}")

    except Exception as e:
        if isinstance(e, typer.Exit):
            raise
        error_msg = str(e)
        if "401" in error_msg:
            console.print("[red]Error: Invalid GitHub token. Please check your token.[/red]")
        elif "404" in error_msg:
            console.print(f"[red]Error: Repository/organization '{target}' not found.[/red]")
        elif "403" in error_msg:
            console.print("[red]Error: API rate limit exceeded. Please wait or use a token.[/red]")
        else:
            console.print(f"[red]Error: {e}[/red]")
        raise typer.Exit(1)


if __name__ == "__main__":
    app()
