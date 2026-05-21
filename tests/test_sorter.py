"""Tests for github-star-sorter."""

import json
import os
import tempfile

import pytest

from starsorter import cli
from starsorter.categories import CATEGORIES, classify_repo
from starsorter.exporter import export_json, export_markdown


class TestClassifyRepo:
    def test_ai_from_topic(self):
        result = classify_repo("my-llm", "", ["llm", "openai"], "Python")
        assert result == "AI"

    def test_devops_from_description(self):
        result = classify_repo("deploy-tool", "A kubernetes deployment helper", [], "Go")
        assert result == "DevOps"

    def test_frontend_from_name(self):
        result = classify_repo("react-components", "", [], "JavaScript")
        assert result == "Frontend"

    def test_backend_from_topics(self):
        result = classify_repo("api-server", "", ["fastapi", "rest"], "Python")
        assert result == "Backend"

    def test_cli_from_description(self):
        result = classify_repo("mytool", "A CLI utility for developers", [], "Python")
        assert result == "CLI Tools"

    def test_miscellaneous_fallback(self):
        result = classify_repo("zzzz", "nothing relevant", [], None)
        assert result == "Miscellaneous"

    def test_categories_dict_has_required_keys(self):
        assert "AI" in CATEGORIES
        assert "DevOps" in CATEGORIES
        assert "Frontend" in CATEGORIES
        assert "Miscellaneous" in CATEGORIES

    def test_security_classification(self):
        result = classify_repo("jwt-tool", "JWT authentication helper", ["jwt", "auth"], "Python")
        assert result == "Security"

    def test_data_classification(self):
        result = classify_repo("pandas-utils", "Data pipeline utilities", ["pandas", "etl"], "Python")
        assert result == "Data"


class TestExportMarkdown:
    def _sample(self):
        return {
            "AI": [
                {"name": "llm-tool", "full_name": "user/llm-tool", "description": "An LLM tool",
                 "html_url": "https://github.com/user/llm-tool", "language": "Python",
                 "stargazers_count": 100, "topics": ["llm"]},
            ],
            "DevOps": [
                {"name": "k8s-helper", "full_name": "user/k8s-helper", "description": "K8s helper",
                 "html_url": "https://github.com/user/k8s-helper", "language": "Go",
                 "stargazers_count": 50, "topics": ["kubernetes"]},
            ],
        }

    def test_creates_files(self):
        with tempfile.TemporaryDirectory() as d:
            created = export_markdown(self._sample(), d, "testuser")
            assert len(created) >= 3  # README + 2 category files
            for f in created:
                assert os.path.exists(f)

    def test_readme_contains_categories(self):
        with tempfile.TemporaryDirectory() as d:
            export_markdown(self._sample(), d, "testuser")
            readme = open(os.path.join(d, "README.md")).read()
            assert "AI" in readme
            assert "DevOps" in readme

    def test_category_file_contains_repos(self):
        with tempfile.TemporaryDirectory() as d:
            export_markdown(self._sample(), d, "testuser")
            ai_file = open(os.path.join(d, "AI.md")).read()
            assert "llm-tool" in ai_file


class TestExportJson:
    def test_creates_json_file(self):
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, "stars.json")
            result = export_json({"AI": []}, path)
            assert os.path.exists(result)

    def test_json_is_valid(self):
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, "stars.json")
            export_json({"AI": [{"name": "test"}]}, path)
            data = json.loads(open(path).read())
            assert "AI" in data


class TestCliMinStars:
    def _repo(self, name, stars):
        return {
            "name": name,
            "full_name": f"user/{name}",
            "description": "",
            "html_url": f"https://github.com/user/{name}",
            "language": "Python",
            "stargazers_count": stars,
            "topics": ["llm"],
        }

    def test_add_repo_keeps_repos_at_or_above_min_stars(self):
        categorized = {}

        filtered = cli.add_repo(categorized, self._repo("popular", 100), min_stars=100)

        assert filtered is False
        assert categorized["AI"][0]["name"] == "popular"

    def test_add_repo_filters_repos_below_min_stars(self):
        categorized = {}

        filtered = cli.add_repo(categorized, self._repo("small", 99), min_stars=100)

        assert filtered is True
        assert categorized == {}

    def test_json_summary_reports_filtered_and_sorted_counts(self, monkeypatch, capsys):
        repos = [
            self._repo("small", 99),
            self._repo("popular", 100),
        ]
        monkeypatch.setattr(cli, "iter_starred", lambda username, token=None: iter(repos))

        cli.main(["testuser", "--json", "--min-stars", "100"])

        output = json.loads(capsys.readouterr().out)
        assert output["total"] == 2
        assert output["filtered"] == 1
        assert output["sorted"] == 1
        assert output["categories"] == {"AI": 1}
