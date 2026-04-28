"""Export categorized repos to Markdown or JSON."""

import json
from pathlib import Path
from typing import Dict, List


def export_markdown(
    categorized: Dict[str, List[Dict]],
    output_dir: str,
    username: str,
) -> List[str]:
    """Write one Markdown file per category.

    Args:
        categorized: Dict mapping category name to list of repo dicts.
        output_dir: Directory to write files into.
        username: GitHub username (used in header).

    Returns:
        List of created file paths.
    """
    base = Path(output_dir)
    base.mkdir(parents=True, exist_ok=True)
    created = []

    # Index file
    index_lines = [f"# {username}'s Starred Repositories\n"]
    for cat, repos in sorted(categorized.items()):
        index_lines.append(f"- [{cat}](./{cat.replace(' ', '_')}.md) ({len(repos)} repos)")
    (base / "README.md").write_text("\n".join(index_lines) + "\n", encoding="utf-8")
    created.append(str(base / "README.md"))

    for category, repos in sorted(categorized.items()):
        safe_name = category.replace(" ", "_")
        lines = [f"# {category}\n", f"*{len(repos)} repositories*\n"]
        for repo in sorted(repos, key=lambda r: r["stargazers_count"], reverse=True):
            stars = repo["stargazers_count"]
            lang = f" `{repo['language']}`" if repo["language"] else ""
            desc = repo["description"] or "No description"
            lines.append(f"### [{repo['full_name']}]({repo['html_url']})")
            lines.append(f"**{stars} stars**{lang}")
            lines.append(f"{desc}\n")
        path = base / f"{safe_name}.md"
        path.write_text("\n".join(lines), encoding="utf-8")
        created.append(str(path))

    return created


def export_json(
    categorized: Dict[str, List[Dict]],
    output_path: str,
) -> str:
    """Write all categorized repos to a single JSON file.

    Args:
        categorized: Dict mapping category name to list of repo dicts.
        output_path: Path for the output JSON file.

    Returns:
        The output path string.
    """
    Path(output_path).parent.mkdir(parents=True, exist_ok=True)
    data = {cat: repos for cat, repos in sorted(categorized.items())}
    Path(output_path).write_text(json.dumps(data, indent=2), encoding="utf-8")
    return output_path
