#!/usr/bin/env python3
"""List Flutter dependencies and run flutter/dart pub outdated when available."""

from __future__ import annotations

import json
import shutil
import subprocess
import sys
from pathlib import Path

from _common import Finding, emit, project_root_from_argv, read_text


def parse_pubspec_deps(text: str) -> dict[str, list[str]]:
    sections = {"dependencies": [], "dev_dependencies": []}
    current = None
    for raw in text.splitlines():
        if not raw.strip() or raw.strip().startswith("#"):
            continue
        if raw.startswith("dependencies:"):
            current = "dependencies"
            continue
        if raw.startswith("dev_dependencies:"):
            current = "dev_dependencies"
            continue
        if raw.endswith(":") and not raw.startswith(" ") and not raw.startswith("\t"):
            current = None
            continue
        if current and (raw.startswith("  ") or raw.startswith("\t")):
            name = raw.strip().split(":", 1)[0].strip()
            if name and name not in {"sdk", "flutter"}:
                sections[current].append(name)
    return sections


def run_outdated(root: Path) -> tuple[str, dict | None, str]:
    commands = []
    if shutil.which("flutter"):
        commands.append(["flutter", "pub", "outdated", "--json"])
    if shutil.which("dart"):
        commands.append(["dart", "pub", "outdated", "--json"])
    last_error = "flutter/dart not found on PATH"
    for command in commands:
        try:
            completed = subprocess.run(
                command,
                cwd=root,
                capture_output=True,
                text=True,
                timeout=120,
                check=False,
            )
        except (OSError, subprocess.TimeoutExpired) as exc:
            last_error = str(exc)
            continue
        if completed.returncode == 0 and completed.stdout.strip():
            try:
                return " ".join(command), json.loads(completed.stdout), ""
            except json.JSONDecodeError:
                last_error = "outdated command returned non-JSON output"
                continue
        last_error = (completed.stderr or completed.stdout or last_error).strip()[:500]
    return "", None, last_error


def main(argv: list[str]) -> int:
    root = project_root_from_argv(argv)
    pubspec = root / "pubspec.yaml"
    findings: list[Finding] = []
    stats: dict = {"pubspec_found": pubspec.exists()}
    if not pubspec.exists():
        emit("dependency_scan", root, findings, stats)
        return 0

    text = read_text(pubspec) or ""
    deps = parse_pubspec_deps(text)
    stats["direct_dependencies"] = deps["dependencies"]
    stats["dev_dependencies"] = deps["dev_dependencies"]

    command, outdated, error = run_outdated(root)
    stats["outdated_command"] = command or None
    stats["outdated_error"] = error or None
    if outdated:
        packages = outdated.get("packages") or []
        stats["outdated_count"] = len(
            [p for p in packages if (p.get("current") or {}).get("version") != (p.get("latest") or {}).get("version")]
        )
        for package in packages:
            name = package.get("package")
            current = (package.get("current") or {}).get("version")
            latest = (package.get("latest") or {}).get("version")
            resolvable = (package.get("resolvable") or {}).get("version")
            if not name or not current or not latest or current == latest:
                continue
            findings.append(
                Finding(
                    id="DEP-OUTDATED",
                    severity="low",
                    confidence="confirmed",
                    category="dependencies",
                    title=f"{name} is outdated ({current} -> {latest})",
                    file="pubspec.yaml",
                    line=1,
                    evidence=f"current={current}; resolvable={resolvable}; latest={latest}",
                    recommendation="Review the changelog on pub.dev before upgrading. Check for security advisories; do not invent CVEs.",
                )
            )
        stats["outdated_raw_packages"] = [
            {
                "package": p.get("package"),
                "current": (p.get("current") or {}).get("version"),
                "latest": (p.get("latest") or {}).get("version"),
            }
            for p in packages
        ]

    emit("dependency_scan", root, findings, stats)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
