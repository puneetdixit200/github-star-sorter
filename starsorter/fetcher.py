"""GitHub API fetcher for starred repositories."""

import json
import urllib.error
import urllib.request
from typing import Dict, Iterator, List, Optional


def _get(url: str, token: Optional[str] = None, timeout: int = 15) -> dict:
    headers = {"Accept": "application/vnd.github+json", "X-GitHub-Api-Version": "2022-11-28"}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    req = urllib.request.Request(url, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return json.loads(resp.read().decode()), dict(resp.headers)
    except urllib.error.HTTPError as exc:
        if exc.code == 401:
            raise PermissionError("Invalid or missing GitHub token. Use --token or set GITHUB_TOKEN.") from exc
        if exc.code == 403:
            raise PermissionError("GitHub API rate limit exceeded. Provide a token with --token.") from exc
        raise


def iter_starred(username: str, token: Optional[str] = None) -> Iterator[Dict]:
    """Iterate over all starred repositories for a GitHub user.

    Args:
        username: GitHub username.
        token: Optional personal access token for higher rate limits.

    Yields:
        Repository dict with keys: name, full_name, description, html_url,
        topics, language, stargazers_count.
    """
    page = 1
    while True:
        url = f"https://api.github.com/users/{username}/starred?per_page=100&page={page}"
        data, headers = _get(url, token=token)
        if not data:
            break
        for repo in data:
            yield {
                "name": repo.get("name", ""),
                "full_name": repo.get("full_name", ""),
                "description": repo.get("description") or "",
                "html_url": repo.get("html_url", ""),
                "topics": repo.get("topics", []),
                "language": repo.get("language") or "",
                "stargazers_count": repo.get("stargazers_count", 0),
            }
        # Check if there is a next page via Link header
        link = headers.get("Link", "")
        if 'rel="next"' not in link:
            break
        page += 1
