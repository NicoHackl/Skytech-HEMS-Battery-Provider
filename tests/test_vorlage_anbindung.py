"""Anbindung an die Vorlage (D-023): Struktur, die ohne den Vorlagen-Ordner prüfbar ist."""

import json
import os
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def _read(path: str) -> str:
    return (ROOT / path).read_text(encoding="utf-8")


def test_vorlage_json_has_schema_fassung_and_profiles() -> None:
    data = json.loads(_read(".skytech/vorlage.json"))
    assert data["schema"] == 1
    assert re.fullmatch(r"[0-9a-f]{40}", data["fassung"])
    assert data["profile"] == ["home-assistant", "python"]
    assert "ausnahmen" not in data


def test_ci_fallback_is_executable_and_bound_to_agent_main() -> None:
    script = ROOT / "scripts" / "ci-fallback.sh"
    assert os.access(script, os.X_OK)
    text = script.read_text(encoding="utf-8")
    assert 'branch="agent/main"' in text
    assert "{{" not in text


def test_agents_md_has_each_block_exactly_once() -> None:
    text = _read("AGENTS.md")
    assert "{{" not in text
    for block in ("basis", "basis:pruefung", "profil:home-assistant", "profil:python"):
        assert text.count(f"<!-- vorlage:{block}:start -->") == 1
        assert text.count(f"<!-- vorlage:{block}:end -->") == 1
        assert text.index(f"<!-- vorlage:{block}:start -->") < text.index(
            f"<!-- vorlage:{block}:end -->"
        )


def test_project_supplements_stay_outside_blocks() -> None:
    text = _read("AGENTS.md")
    supplements = text.index("## Projektspezifische Ergänzungen zu den eisernen Regeln")
    assert supplements > text.index("<!-- vorlage:basis:end -->")
    assert supplements < text.index("<!-- vorlage:profil:home-assistant:start -->")
    section = text[supplements : text.index("<!-- vorlage:profil:home-assistant:start -->")]
    assert "Regel 8, 10 und 11" in section
    assert "`ha`" in section
    assert "Regel 16" in section


def test_git_workflow_documents_fallback_and_transition() -> None:
    text = _read("docs/git-workflow.md")
    assert "\n## Lokaler CI-Fallback\n" in text
    for branch in ("`agent/main`", "`dev/main`", "`main`"):
        assert branch in text
    assert "**Übergang:**" in text


def test_readme_has_license_and_support() -> None:
    text = _read("README.md")
    assert "\n## Lizenz\n" in text
    assert "\n## Unterstützen\n" in text
    assert "https://buymeacoffee.com/nicohackl" in text


def test_ci_runs_check_script_only() -> None:
    text = _read(".github/workflows/test.yml")
    assert "run: bash scripts/check.sh" in text
    assert 'python-version: "3.13"' in text
    assert not re.search(r"uv run|uv sync", text)
