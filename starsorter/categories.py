"""Category definitions and keyword matching logic."""

from typing import Dict, List, Optional

CATEGORIES: Dict[str, List[str]] = {
    "AI": [
        "llm", "gpt", "openai", "langchain", "langgraph", "ollama", "huggingface",
        "transformers", "diffusion", "stable-diffusion", "embedding", "vector",
        "rag", "agent", "chatbot", "nlp", "ml", "machine-learning", "deep-learning",
        "neural", "pytorch", "tensorflow", "keras", "sklearn", "scikit",
        "anthropic", "claude", "gemini", "mistral", "llama", "groq", "ai",
        "artificial-intelligence", "generative", "inference", "fine-tuning",
    ],
    "DevOps": [
        "docker", "kubernetes", "k8s", "helm", "terraform", "ansible", "ci-cd",
        "github-actions", "jenkins", "gitlab", "monitoring", "prometheus",
        "grafana", "nginx", "traefik", "devops", "infrastructure", "iac",
        "cloud", "aws", "gcp", "azure", "deployment", "container", "orchestration",
        "observability", "logging", "tracing", "sre",
    ],
    "Frontend": [
        "react", "vue", "angular", "svelte", "nextjs", "nuxt", "remix",
        "tailwind", "css", "html", "javascript", "typescript", "webpack",
        "vite", "ui", "ux", "design-system", "component", "frontend",
        "web", "browser", "dom", "animation", "three.js", "webgl",
    ],
    "Backend": [
        "fastapi", "django", "flask", "express", "nestjs", "spring",
        "rails", "laravel", "api", "rest", "graphql", "grpc", "backend",
        "server", "microservice", "database", "postgres", "mysql", "redis",
        "mongodb", "sqlite", "orm", "sqlalchemy",
    ],
    "CLI Tools": [
        "cli", "terminal", "shell", "bash", "zsh", "command-line", "tui",
        "tool", "utility", "automation", "script", "productivity",
        "developer-tools", "devtools",
    ],
    "Security": [
        "security", "crypto", "encryption", "auth", "oauth", "jwt",
        "vulnerability", "pentest", "ctf", "firewall", "ssl", "tls",
        "privacy", "zero-trust", "secrets",
    ],
    "Data": [
        "data", "pandas", "polars", "spark", "dbt", "airflow", "etl",
        "pipeline", "analytics", "visualization", "dashboard", "notebook",
        "jupyter", "csv", "parquet", "warehouse", "bigquery", "snowflake",
    ],
    "Miscellaneous": [],
}


def classify_repo(
    name: str,
    description: str,
    topics: List[str],
    language: Optional[str],
) -> str:
    """Classify a repository into a category.

    Checks topics first (most reliable), then description, then repo name.
    Falls back to 'Miscellaneous' if no match found.

    Args:
        name: Repository name.
        description: Repository description.
        topics: List of GitHub topic strings.
        language: Primary programming language.

    Returns:
        Category name string.
    """
    haystack = " ".join([
        name.lower(),
        (description or "").lower(),
        " ".join(t.lower() for t in topics),
        (language or "").lower(),
    ])

    scores: Dict[str, int] = {}
    for category, keywords in CATEGORIES.items():
        if category == "Miscellaneous":
            continue
        score = sum(1 for kw in keywords if kw in haystack)
        if score > 0:
            scores[category] = score

    if not scores:
        return "Miscellaneous"
    return max(scores, key=lambda c: scores[c])
