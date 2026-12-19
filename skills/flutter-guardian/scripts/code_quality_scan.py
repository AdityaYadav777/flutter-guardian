#!/usr/bin/env python3
"""Heuristic Flutter/Dart code-quality and performance smell scanner."""

from __future__ import annotations

import re
import sys
from pathlib import Path

from _common import (
    Finding,
    emit,
    iter_files,
    line_at,
    mask_dart,
    matching_brace,
    project_root_from_argv,
    read_text,
    rel,
    snippet_for_line,
)

LISTVIEW_CHILDREN_RE = re.compile(r"ListView\s*\(\s*children\s*:")
GRIDVIEW_CHILDREN_RE = re.compile(r"GridView(?:\.\w+)?\s*\(\s*children\s*:")
EMPTY_CATCH_RE = re.compile(r"catch\s*\([^)]*\)\s*\{\s*\}")
PRINT_RE = re.compile(r"\bprint\s*\(")
SHRINKWRAP_RE = re.compile(r"shrinkWrap\s*:\s*true")
JSON_DECODE_RE = re.compile(r"\bjsonDecode\s*\(")
SETSTATE_RE = re.compile(r"\bsetState\s*\(")
CLASS_RE = re.compile(r"class\s+(\w+)")
BUILD_RE = re.compile(r"\bWidget\s+build\s*\(")


def add(findings: list[Finding], **kwargs) -> None:
    findings.append(Finding(**kwargs))


def scan_dart(path: Path, root: Path, text: str, findings: list[Finding]) -> None:
    masked = mask_dart(text)
    lines = text.splitlines()
    relative = rel(path, root)

    if len(lines) >= 500:
        add(
            findings,
            id="QUAL-LARGE-FILE",
            severity="low",
            confidence="confirmed",
            category="code-quality",
            title=f"Large Dart file ({len(lines)} lines)",
            file=relative,
            line=1,
            evidence=f"{relative} has {len(lines)} lines",
            recommendation="Split the file by responsibility if it mixes UI, networking, and mapping.",
        )

    for match in CLASS_RE.finditer(masked):
        brace = masked.find("{", match.start())
        end = matching_brace(masked, brace)
        if brace == -1 or end == -1:
            continue
        class_lines = masked[brace:end].count("\n") + 1
        if class_lines >= 250:
            line = line_at(masked, match.start())
            add(
                findings,
                id="QUAL-LARGE-CLASS",
                severity="medium",
                confidence="confirmed",
                category="code-quality",
                title=f"Large class {match.group(1)} ({class_lines} lines)",
                file=relative,
                line=line,
                evidence=snippet_for_line(text, line),
                recommendation="Extract collaborators so the class has one reason to change.",
            )

    checks = [
        (
            LISTVIEW_CHILDREN_RE,
            "PERF-LISTVIEW-CHILDREN",
            "medium",
            "performance",
            "ListView uses an explicit children list",
            "Use ListView.builder for long or unbounded collections. Short static lists can stay as they are.",
        ),
        (
            GRIDVIEW_CHILDREN_RE,
            "PERF-GRIDVIEW-CHILDREN",
            "medium",
            "performance",
            "GridView uses an explicit children list",
            "Use GridView.builder for large grids.",
        ),
        (
            EMPTY_CATCH_RE,
            "QUAL-EMPTY-CATCH",
            "medium",
            "code-quality",
            "Empty catch block",
            "Handle, surface, or log the error without swallowing it.",
        ),
        (
            PRINT_RE,
            "QUAL-PRINT",
            "low",
            "code-quality",
            "print() call",
            "Remove production prints or use a logger that can be disabled.",
        ),
        (
            SHRINKWRAP_RE,
            "PERF-SHRINKWRAP",
            "low",
            "performance",
            "shrinkWrap: true",
            "Confirm the nested list is short. Long shrink-wrapped lists are expensive.",
        ),
    ]

    for pattern, fid, severity, category, title, recommendation in checks:
        for match in pattern.finditer(masked):
            line = line_at(masked, match.start())
            add(
                findings,
                id=fid,
                severity=severity,
                confidence="likely",
                category=category,
                title=title,
                file=relative,
                line=line,
                evidence=snippet_for_line(text, line),
                recommendation=recommendation,
            )

    for match in BUILD_RE.finditer(masked):
        brace = masked.find("{", match.end())
        if brace == -1:
            continue
        end = matching_brace(masked, brace)
        if end == -1:
            continue
        build_body = masked[brace : end + 1]
        build_line = line_at(masked, match.start())
        build_len = build_body.count("\n") + 1
        if build_len >= 80:
            add(
                findings,
                id="QUAL-LARGE-BUILD",
                severity="low",
                confidence="confirmed",
                category="performance",
                title=f"Large build() method ({build_len} lines)",
                file=relative,
                line=build_line,
                evidence=snippet_for_line(text, build_line),
                recommendation="Extract child widgets so rebuild scope and readability improve.",
            )
        if JSON_DECODE_RE.search(build_body):
            add(
                findings,
                id="PERF-JSON-IN-BUILD",
                severity="medium",
                confidence="likely",
                category="performance",
                title="jsonDecode called from build()",
                file=relative,
                line=build_line,
                evidence=snippet_for_line(text, build_line),
                recommendation="Parse JSON outside build(), cache the result, and use an isolate for large payloads.",
            )
        if len(SETSTATE_RE.findall(build_body)) > 0:
            add(
                findings,
                id="PERF-SETSTATE-IN-BUILD",
                severity="high",
                confidence="likely",
                category="performance",
                title="setState called from build()",
                file=relative,
                line=build_line,
                evidence=snippet_for_line(text, build_line),
                recommendation="Do not call setState during build. Move the state change to an event or lifecycle method.",
            )


def main(argv: list[str]) -> int:
    root = project_root_from_argv(argv)
    findings: list[Finding] = []
    scanned = 0
    lib = root / "lib"
    search_root = lib if lib.exists() else root
    for path in iter_files(search_root, suffixes={".dart"}):
        text = read_text(path)
        if text is None:
            continue
        scanned += 1
        scan_dart(path, root, text, findings)
    emit("code_quality_scan", root, findings, {"files_scanned": scanned})
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
