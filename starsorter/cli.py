"""CLI for github-star-sorter."""

import argparse
import os
import sys
from collections import defaultdict
from typing import Dict, List

from starsorter import __version__
from starsorter.categories import CATEGORIES, classify_repo
from starsorter.exporter import export_json, export_markdown
from starsorter.fetcher import iter_starred

_GREEN = "\033[92m"
_CYAN = "\033[96m"
_YELLOW = "\033[93m"
_BOLD = "\033[1m"
_RESET = "\033[0m"


def main(argv=None) -> None:
    parser = argparse.ArgumentParser(
        prog="starsorter",
        description="Categorize your GitHub starred repositories into folders.",
    )
    parser.add_argument("username", help="GitHub username")
    parser.add_argument("--token", "-t", metavar="TOKEN",
                        default=os.environ.get("GITHUB_TOKEN"),
                        help="GitHub personal access token (or set GITHUB_TOKEN env var)")
    parser.add_argument("--output", "-o", default="./stars",
                        metavar="DIR", help="Output directory (default: ./stars)")
    parser.add_argument("--format", "-f", choices=["markdown", "json", "both"],
                        default="markdown", help="Output format (default: markdown)")
    parser.add_argument("--min-stars", type=int, default=0,
                        help="Only include repositories with at least this many stars")
    parser.add_argument("--categories", action="store_true",
                        help="List available categories and exit")
    parser.add_argument("--json", action="store_true",
                        help="Print summary as JSON to stdout")
    parser.add_argument("--version", "-V", action="version",
                        version=f"%(prog)s {__version__}")

    args = parser.parse_args(argv)
    use_color = sys.stdout.isatty() and not args.json

    if args.categories:
        for cat, keywords in CATEGORIES.items():
            print(f"  {_BOLD if use_color else ''}{cat}{_RESET if use_color else ''}")
            if keywords:
                print(f"    {', '.join(keywords[:8])}{'...' if len(keywords) > 8 else ''}")
        return

    if not args.token:
        print(
            "Warning: no GitHub token provided. Rate limit is 60 req/hr for unauthenticated requests.\n"
            "Use --token or set the GITHUB_TOKEN environment variable for higher limits.",
            file=sys.stderr,
        )

    if not args.json:
        print(f"\n  Fetching starred repos for {_BOLD if use_color else ''}{args.username}{_RESET if use_color else ''}...")

    categorized: Dict[str, List[Dict]] = defaultdict(list)
    total = 0
    filtered = 0

    try:
        for repo in iter_starred(args.username, token=args.token):
            total += 1
            if add_repo(categorized, repo, args.min_stars):
                filtered += 1
            if not args.json and total % 50 == 0:
                print(f"  ...fetched {total} repos", file=sys.stderr)
    except PermissionError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        sys.exit(1)
    except Exception as exc:
        print(f"Error: {exc}", file=sys.stderr)
        sys.exit(1)

    if args.json:
        import json
        summary = {cat: len(repos) for cat, repos in sorted(categorized.items())}
        print(json.dumps({"total": total, "filtered": filtered, "sorted": total - filtered, "categories": summary}))
        return

    # Export
    created = []
    if args.format in ("markdown", "both"):
        created += export_markdown(dict(categorized), args.output, args.username)
    if args.format in ("json", "both"):
        json_path = os.path.join(args.output, "stars.json")
        created.append(export_json(dict(categorized), json_path))

    b = _BOLD if use_color else ""
    g = _GREEN if use_color else ""
    r = _RESET if use_color else ""
    y = _YELLOW if use_color else ""

    print(f"\n  {g}Done!{r} {total} repos fetched, {filtered} filtered, {total - filtered} sorted into {len(categorized)} categories\n")
    for cat, repos in sorted(categorized.items(), key=lambda x: len(x[1]), reverse=True):
        print(f"  {b}{cat:<20}{r} {y}{len(repos):>4}{r} repos")
    print(f"\n  Output: {args.output}/")


def add_repo(categorized: Dict[str, List[Dict]], repo: Dict, min_stars: int) -> bool:
    """Add repo to categorized output unless it is below the star threshold."""
    if repo["stargazers_count"] < min_stars:
        return True

    category = classify_repo(
        repo["name"],
        repo["description"],
        repo["topics"],
        repo["language"],
    )
    categorized.setdefault(category, []).append(repo)
    return False


if __name__ == "__main__":
    main()
