#!/usr/bin/env python3
"""Install Flutter Guardian into AI IDE skill folders. Stdlib only."""

from __future__ import annotations

import argparse
import os
import shutil
import sys
import tempfile
import urllib.request
import zipfile
from pathlib import Path

SKILL_NAME = "flutter-guardian"
GITHUB_REPO = "AdityaYadav777/flutter-guardian"
GITHUB_ZIP = f"https://github.com/{GITHUB_REPO}/archive/refs/heads/main.zip"

GLOBAL_SKILL_DIRS = [
    Path.home() / ".agents" / "skills",
    Path.home() / ".cursor" / "skills",
    Path.home() / ".claude" / "skills",
    Path.home() / ".codex" / "skills",
    Path.home() / ".copilot" / "skills",
    Path.home() / ".gemini" / "skills",
    Path.home() / ".continue" / "skills",
    Path.home() / ".windsurf" / "skills",
    Path.home() / ".codeium" / "windsurf" / "skills",
    Path.home() / ".trae" / "skills",
    Path.home() / ".opencode" / "skills",
    Path.home() / ".config" / "opencode" / "skills",
]

PROJECT_SKILL_DIRS = [
    Path(".agents") / "skills",
    Path(".cursor") / "skills",
    Path(".claude") / "skills",
    Path(".codex") / "skills",
    Path(".github") / "skills",
    Path(".windsurf") / "skills",
    Path(".gemini") / "skills",
]


def repo_root_from_script() -> Path | None:
    here = Path(__file__).resolve().parent
    skill = here / "skills" / SKILL_NAME / "SKILL.md"
    if skill.exists():
        return here
    return None


def find_skill_dir(root: Path) -> Path:
    direct = root / "skills" / SKILL_NAME
    if (direct / "SKILL.md").exists():
        return direct
    nested = root / SKILL_NAME
    if (nested / "SKILL.md").exists():
        return nested
    matches = list(root.rglob("SKILL.md"))
    for match in matches:
        if match.parent.name == SKILL_NAME:
            return match.parent
    raise SystemExit(f"Could not find {SKILL_NAME}/SKILL.md under {root}")


def download_skill() -> tuple[Path, tempfile.TemporaryDirectory[str]]:
    tmp = tempfile.TemporaryDirectory(prefix="flutter-guardian-")
    zip_path = Path(tmp.name) / "skill.zip"
    print(f"Downloading {GITHUB_ZIP}")
    urllib.request.urlretrieve(GITHUB_ZIP, zip_path)
    with zipfile.ZipFile(zip_path) as archive:
        archive.extractall(tmp.name)
    extracted = next(Path(tmp.name).glob("flutter-guardian-*"))
    return find_skill_dir(extracted), tmp


def copy_skill(source: Path, dest_root: Path) -> Path:
    dest_root.mkdir(parents=True, exist_ok=True)
    dest = dest_root / SKILL_NAME
    if dest.exists():
        shutil.rmtree(dest)
    shutil.copytree(source, dest, ignore=shutil.ignore_patterns("__pycache__", ".dart_tool", "*.pyc"))
    return dest


def install(skill_dir: Path, project: bool, project_root: Path) -> list[Path]:
    installed: list[Path] = []
    if project:
        for relative in PROJECT_SKILL_DIRS:
            installed.append(copy_skill(skill_dir, project_root / relative))
    else:
        for dest_root in GLOBAL_SKILL_DIRS:
            installed.append(copy_skill(skill_dir, dest_root))
    return installed


def parse_args(argv: list[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Install Flutter Guardian for AI IDEs.")
    parser.add_argument("--project", action="store_true", help="Install into the current project instead of the user profile.")
    parser.add_argument("--project-root", default=".", help="Project root used with --project.")
    parser.add_argument("--source", help="Local skill directory or repo root. Defaults to this repo or GitHub download.")
    return parser.parse_args(argv)


def main(argv: list[str]) -> int:
    args = parse_args(argv)
    tmp: tempfile.TemporaryDirectory[str] | None = None
    try:
        if args.source:
            source_root = Path(args.source).resolve()
            skill_dir = source_root if (source_root / "SKILL.md").exists() else find_skill_dir(source_root)
        else:
            local_root = repo_root_from_script()
            if local_root is not None:
                skill_dir = find_skill_dir(local_root)
            else:
                skill_dir, tmp = download_skill()

        installed = install(skill_dir, args.project, Path(args.project_root).resolve())
        print("Flutter Guardian installed:")
        for path in installed:
            print(f"  {path}")
        print("Restart the IDE, then ask it to audit a Flutter project or run /audit-all.")
        return 0
    finally:
        if tmp is not None:
            tmp.cleanup()


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
