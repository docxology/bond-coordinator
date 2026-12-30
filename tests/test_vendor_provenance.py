"""The copy under ``vendor/`` is a dependency, not a fork.

It must match its recorded provenance.
"""

from __future__ import annotations

import json
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_vendored_copies_match_their_provenance() -> None:
    """A change inside ``vendor/`` splits the copy from upstream; this fails."""
    result = subprocess.run(
        [sys.executable, str(ROOT / "scripts" / "vendor.py"), "--check"],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=False,
    )
    assert result.returncode == 0, result.stdout + result.stderr


def test_vendor_refresh_preserves_linked_backlog(tmp_path: Path) -> None:
    """Refresh a new copy, then reject a missing source or incomplete record."""
    original = ROOT / "vendor" / "bond-api"
    manifest = json.loads((original / "PROVENANCE.json").read_text(encoding="utf-8"))
    assert "TODO.md" in manifest["copied_paths"]
    assert "TODO.md" in manifest["sha256"]

    script = tmp_path / "project" / "scripts" / "vendor.py"
    script.parent.mkdir(parents=True)
    shutil.copyfile(ROOT / "scripts" / "vendor.py", script)
    source = tmp_path / "upstream"
    for name in manifest["copied_paths"]:
        path = source / name
        path.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(original / name, path)

    cli = [sys.executable, str(script)]
    refresh = cli + [
        "--refresh",
        "--package",
        "bond-api",
        "--from",
        str(source),
        "--sha",
        manifest["sha"],
    ]
    subprocess.run(refresh, check=True)
    copy = script.parents[1] / "vendor" / "bond-api"
    for name in ("TODO.md", "PROVENANCE.json", "VENDOR.md"):
        assert (copy / name).read_bytes() == (original / name).read_bytes()

    # A stale destination must never cover up an upstream omission.
    (source / "TODO.md").unlink()
    result = subprocess.run(refresh, check=False, capture_output=True, text=True)
    assert result.returncode != 0 and "missing required documentation" in result.stderr

    # A local file alone cannot substitute for a recorded upstream copy.
    manifest["copied_paths"].remove("TODO.md")
    (copy / "PROVENANCE.json").write_text(json.dumps(manifest), encoding="utf-8")
    for mode in ("--check", "--refresh"):
        result = subprocess.run(
            cli + [mode], check=False, capture_output=True, text=True
        )
        assert result.returncode != 0 and "TODO.md" in result.stdout + result.stderr
