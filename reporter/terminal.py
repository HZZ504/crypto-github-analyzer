from rich.console import Console
from rich.panel import Panel
from rich.table import Table

console = Console()


def render_report(repo_name: str, period: str, repo_info: dict,
                  activity: dict, quality: dict, community: dict,
                  overall: dict, trends: dict, risks: list[str]):
    """Render a full report for a single repo."""
    # Header
    console.print(Panel(
        f"[bold]Crypto GitHub Analyzer[/bold]\n{repo_name}\nPeriod: {period}",
        style="cyan"
    ))

    # Basic info
    console.print("\n[bold]Basic Info[/bold]")
    console.print(f"  Stars: {repo_info.get('stargazers_count', 'N/A')}  "
                  f"Forks: {repo_info.get('forks_count', 'N/A')}  "
                  f"Language: {repo_info.get('language', 'N/A')}")

    # Overall rating
    console.print(f"\n[bold]Overall Rating: {overall['rating']} ({overall['score']}/10)[/bold]")
    _print_bar("Activity", activity["score"])
    _print_bar("Quality", quality["score"])
    _print_bar("Community", community["score"])

    # Monthly commit trend
    console.print("\n[bold]Monthly Commit Trend[/bold]")
    max_count = max(activity["monthly_counts"].values()) if activity["monthly_counts"] else 1
    for month, count in sorted(activity["monthly_counts"].items()):
        bar_len = int(count / max(max_count, 1) * 40)
        bar = "#" * bar_len
        console.print(f"  {month}  [green]{bar}[/green]  {count}")

    # Module activity
    if activity.get("modules"):
        console.print("\n[bold]Module Activity[/bold]")
        recent = activity.get("recent_modules", set())
        for mod in sorted(activity["modules"]):
            status = "[green]active[/green]" if mod in recent else "[dim]inactive[/dim]"
            console.print(f"  {mod:<30} {status}")

    # Code quality
    console.print("\n[bold]Code Quality[/bold]")
    console.print(f"  Bug Fix Rate: {quality['bug_fix_rate']:.0%}    "
                  f"Median Fix Time: {quality.get('median_fix_days', 'N/A')} days")
    console.print(f"  PR Merge Speed: {quality.get('median_merge_days', 'N/A')} days    "
                  f"Total Bugs: {quality['total_bugs']}")

    # Community
    console.print("\n[bold]Community Health[/bold]")
    console.print(f"  Active Contributors: {community['active_contributors']}    "
                  f"Core Retention: {community['core_retention']}/{community['core_total']}")
    console.print(f"  New Contributors (3mo): {community['new_contributors']}")

    # Trends
    console.print("\n[bold]Trends[/bold]")
    for dimension, direction in trends.items():
        icon = {"rising": "[green]Rising[/green]", "stable": "[yellow]Stable[/yellow]",
                "declining": "[red]Declining[/red]"}.get(direction, direction)
        console.print(f"  {dimension}: {icon}")

    # Risks
    console.print("\n[bold]Risk Alerts[/bold]")
    if risks:
        for r in risks:
            console.print(f"  [red]![/red] {r}")
    else:
        console.print("  [green]No significant risks detected[/green]")

    console.print()


def render_org_summary(org: str, repo_reports: list[dict], overall: dict):
    """Render org-level summary table."""
    console.print(Panel(
        f"[bold]Organization Report: {org}[/bold]\n"
        f"Overall: {overall['rating']} ({overall['score']}/10)",
        style="cyan"
    ))
    table = Table()
    table.add_column("Repo")
    table.add_column("Rating")
    table.add_column("Activity")
    table.add_column("Quality")
    table.add_column("Community")
    for r in repo_reports:
        table.add_row(
            r["name"], r["overall"]["rating"],
            str(r["activity"]["score"]),
            str(r["quality"]["score"]),
            str(r["community"]["score"]),
        )
    console.print(table)


def _print_bar(label: str, score: float):
    filled = int(score)
    bar = "[green]" + "#" * filled + "[/green]" + "[dim]" + "." * (10 - filled) + "[/dim]"
    console.print(f"  {label:<12} {bar}  {score}/10")
