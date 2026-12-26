#!/usr/bin/env python3
"""Check release-version consistency, required standard docs, and manuscript contract."""

from __future__ import annotations

import re
import sys
import tomllib
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
REQUIRED = (
    "README.md",
    "LICENSE",
    "CITATION.cff",
    "CHANGELOG.md",
    "AGENTS.md",
    "CONTRIBUTING.md",
    "pyproject.toml",
    "docs/README.md",
    "docs/documentation-index.md",
    "docs/repository-standard.md",
    "docs/verification.md",
    "docs/api/README.md",
    "docs/api/index.md",
    "docs/manuscript/README.md",
    "docs/manuscript/config.yaml",
    "docs/manuscript/references.bib",
)
PLACEHOLDER = re.compile(r"\{\{[^{}]+\}\}|<<[A-Z][A-Z0-9_]+>>")


def main() -> int:
    errors: list[str] = []
    for rel in REQUIRED:
        if (
            not (ROOT / rel).is_file()
            or not (ROOT / rel).read_text(errors="replace").strip()
        ):
            errors.append(f"missing or empty: {rel}")
    if len(list((ROOT / "docs" / "guides").glob("*.md"))) < 2:
        errors.append("docs/guides needs at least two guides")
    version = tomllib.loads((ROOT / "pyproject.toml").read_text())["project"]["version"]
    if not re.fullmatch(r"\d+\.\d+\.\d+(?:[-+].*)?", version):
        errors.append(f"invalid version: {version}")
    for init in sorted((ROOT / "src").glob("*/__init__.py")):
        m = re.search(
            r'^__version__\s*=\s*["\']([^"\']+)', init.read_text(), re.MULTILINE
        )
        if m and m.group(1) != version:
            errors.append(
                f"{init.relative_to(ROOT)} __version__ {m.group(1)} != {version}"
            )
    citation = (ROOT / "CITATION.cff").read_text()
    m = re.search(r'^version:\s*["\']?([^"\'\s#]+)', citation, re.MULTILINE)
    if not m or m.group(1).strip() != version:
        errors.append("CITATION.cff version does not match pyproject")
    for key in ("title", "authors", "license", "repository-code"):
        if not re.search(rf"^{key}:\s*\S", citation, re.MULTILINE):
            errors.append(f"CITATION.cff missing {key}")
    changelog = (ROOT / "CHANGELOG.md").read_text()
    headings = [
        h
        for h in re.findall(r"^##\s+\[?([^\]\s]+)", changelog, re.MULTILINE)
        if h.lower() != "unreleased"
    ]
    if not headings or headings[0] != version:
        errors.append(
            f"newest CHANGELOG release {headings[:1]} does not match {version}"
        )
    if "## [Unreleased]" not in changelog:
        errors.append("CHANGELOG missing [Unreleased] section")
    config_path = ROOT / "docs" / "manuscript" / "config.yaml"
    try:
        config = yaml.safe_load(config_path.read_text())
    except (OSError, yaml.YAMLError) as exc:
        errors.append(f"manuscript config unreadable: {exc}")
        config = {}
    if not isinstance(config, dict):
        config = {}
    paper = config.get("paper") or {}
    if str(paper.get("version")) != version:
        errors.append(f"manuscript paper.version {paper.get('version')!r} != {version}")
    if not config.get("authors"):
        errors.append("manuscript authors missing")
    files = config.get("files")
    if not isinstance(files, list) or not files:
        errors.append("manuscript files must be a non-empty list")
    else:
        base = (ROOT / "docs" / "manuscript").resolve()
        for name in files:
            p = (base / name).resolve()
            if (
                not p.is_relative_to(base)
                or not p.is_file()
                or not p.read_text(errors="replace").strip()
            ):
                errors.append(f"manuscript section missing/empty: {name}")
            elif PLACEHOLDER.search(p.read_text(errors="replace")):
                errors.append(f"unresolved placeholder in {name}")
    if (ROOT / "docs" / "manuscript" / "references.bib").stat().st_size == 0:
        errors.append("references.bib empty")
    if errors:
        print("Standards check failed:", file=sys.stderr)
        for e in errors:
            print(f" - {e}", file=sys.stderr)
        return 1
    file_count = len(files) if isinstance(files, list) else 0
    print(f"Standards check OK: version {version}, {file_count} manuscript sections")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
