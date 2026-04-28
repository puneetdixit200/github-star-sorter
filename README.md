<div align="center">

<h1>github-star-sorter</h1>

<p><strong>Categorize your GitHub starred repositories into folders like AI, DevOps, Frontend. Zero dependencies.</strong></p>

![Python](https://img.shields.io/badge/Python-3.8%2B-3776AB?style=flat&logo=python&logoColor=white)
![Zero Deps](https://img.shields.io/badge/Dependencies-Zero-22c55e?style=flat)
![License](https://img.shields.io/badge/License-MIT-22c55e?style=flat)
![PRs Welcome](https://img.shields.io/badge/PRs-welcome-brightgreen?style=flat)

</div>

---

## Install

```bash
pip install github-star-sorter
```

---

## Usage

```bash
# Sort your stars into Markdown files
starsorter your-github-username

# With a GitHub token (recommended, avoids rate limits)
starsorter your-github-username --token ghp_xxxx

# Or set the env var
export GITHUB_TOKEN=ghp_xxxx
starsorter your-github-username

# Custom output directory
starsorter your-github-username --output ./my-stars

# Export as JSON
starsorter your-github-username --format json

# Export both Markdown and JSON
starsorter your-github-username --format both

# List available categories
starsorter your-github-username --categories
```

---

## Example output

```
  Done! 342 repos sorted into 8 categories

  AI                    127 repos
  Frontend               58 repos
  Backend                44 repos
  DevOps                 39 repos
  CLI Tools              28 repos
  Data                   22 repos
  Security               14 repos
  Miscellaneous          10 repos

  Output: ./stars/
```

Generated files:
```
stars/
  README.md       # index with links to each category
  AI.md           # all AI repos sorted by stars
  Frontend.md
  Backend.md
  DevOps.md
  CLI_Tools.md
  Data.md
  Security.md
  Miscellaneous.md
```

---

## Categories

| Category | Matched by |
|----------|-----------|
| AI | llm, openai, langchain, pytorch, transformers, rag... |
| DevOps | docker, kubernetes, terraform, ci-cd, prometheus... |
| Frontend | react, vue, tailwind, typescript, nextjs... |
| Backend | fastapi, django, graphql, postgres, redis... |
| CLI Tools | cli, terminal, shell, automation, productivity... |
| Security | jwt, oauth, encryption, pentest, privacy... |
| Data | pandas, spark, dbt, airflow, visualization... |
| Miscellaneous | everything else |

---

## Library usage

```python
from starsorter.fetcher import iter_starred
from starsorter.categories import classify_repo
from starsorter.exporter import export_markdown
from collections import defaultdict

categorized = defaultdict(list)
for repo in iter_starred("your-username", token="ghp_xxx"):
    cat = classify_repo(repo["name"], repo["description"], repo["topics"], repo["language"])
    categorized[cat].append(repo)

export_markdown(dict(categorized), "./stars", "your-username")
```

---

[MIT](LICENSE) © 2026 Jishanahmed AR Shaikh · [Contributing](CONTRIBUTING.md)
