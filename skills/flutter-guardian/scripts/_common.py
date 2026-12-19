"""Shared helpers for Flutter Guardian scanners. Stdlib only."""

from __future__ import annotations

import json
import os
import re
import sys
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Iterable, Iterator

SKIP_DIRS = {
    ".git",
    ".dart_tool",
    ".idea",
    ".vscode",
    "build",
    "Pods",
    ".symlinks",
    "node_modules",
    ".pub-cache",
    "coverage",
    ".gradle",
}

GENERATED_SUFFIXES = (".g.dart", ".freezed.dart", ".gr.dart", ".config.dart", ".mocks.dart")

TEXT_SUFFIXES = {
    ".dart",
    ".yaml",
    ".yml",
    ".json",
    ".xml",
    ".plist",
    ".gradle",
    ".kts",
    ".properties",
    ".env",
    ".rules",
    ".md",
    ".swift",
    ".kt",
    ".java",
    ".sql",
}


@dataclass
class Finding:
    id: str
    severity: str
    confidence: str
    category: str
    title: str
    file: str
    line: int
    evidence: str
    recommendation: str


def project_root_from_argv(argv: list[str]) -> Path:
    root = Path(argv[1] if len(argv) > 1 else ".").resolve()
    if not root.exists():
        raise SystemExit(f"Project root does not exist: {root}")
    return root


def rel(path: Path, root: Path) -> str:
    try:
        return path.resolve().relative_to(root.resolve()).as_posix()
    except ValueError:
        return path.as_posix()


def is_generated(path: Path) -> bool:
    name = path.name
    return name.endswith(GENERATED_SUFFIXES)


def iter_files(root: Path, suffixes: Iterable[str] | None = None) -> Iterator[Path]:
    allowed = set(suffixes) if suffixes is not None else None
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS and not d.startswith(".")]
        for filename in filenames:
            path = Path(dirpath) / filename
            if is_generated(path):
                continue
            if allowed is not None and path.suffix.lower() not in allowed and path.name not in allowed:
                continue
            yield path


def read_text(path: Path) -> str | None:
    try:
        return path.read_text(encoding="utf-8")
    except (UnicodeDecodeError, OSError):
        try:
            return path.read_text(encoding="latin-1")
        except OSError:
            return None


def line_at(text: str, index: int) -> int:
    return text.count("\n", 0, index) + 1


def snippet_for_line(text: str, line: int) -> str:
    lines = text.splitlines()
    if 1 <= line <= len(lines):
        return lines[line - 1].strip()[:240]
    return ""


def redact_evidence(line: str) -> str:
    redacted = re.sub(
        r"(['\"])([^'\"]{8,})\1",
        lambda m: f"{m.group(1)}[redacted {len(m.group(2))} chars]{m.group(1)}",
        line,
    )
    redacted = re.sub(r"AIza[0-9A-Za-z\-_]{20,}", "[redacted google api key]", redacted)
    redacted = re.sub(r"AKIA[0-9A-Z]{16}", "[redacted aws access key]", redacted)
    redacted = re.sub(
        r"eyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}",
        "[redacted jwt]",
        redacted,
    )
    return redacted[:240]


PLACEHOLDER_RE = re.compile(
    r"(your[_-]?api|changeme|placeholder|example|dummy|todo|xxx+|<.*>|\$\{)",
    re.IGNORECASE,
)


def looks_like_placeholder(value: str) -> bool:
    return bool(PLACEHOLDER_RE.search(value))


def emit(scanner: str, root: Path, findings: list[Finding], stats: dict) -> None:
    payload = {
        "scanner": scanner,
        "root": str(root),
        "finding_count": len(findings),
        "stats": stats,
        "findings": [asdict(item) for item in findings],
    }
    json.dump(payload, sys.stdout, indent=2)
    sys.stdout.write("\n")


def mask_dart(source: str) -> str:
    """Replace comments and string contents with spaces, preserving offsets."""
    out = list(source)
    i = 0
    n = len(source)
    while i < n:
        ch = source[i]
        nxt = source[i + 1] if i + 1 < n else ""
        if ch == "/" and nxt == "/":
            while i < n and source[i] != "\n":
                out[i] = " "
                i += 1
            continue
        if ch == "/" and nxt == "*":
            out[i] = " "
            out[i + 1] = " "
            i += 2
            while i < n - 1 and not (source[i] == "*" and source[i + 1] == "/"):
                if source[i] != "\n":
                    out[i] = " "
                i += 1
            if i < n:
                out[i] = " "
            if i + 1 < n:
                out[i + 1] = " "
                i += 2
            continue
        if ch in ("'", '"'):
            quote = ch
            triple = source[i : i + 3] == quote * 3
            raw = i > 0 and source[i - 1] == "r"
            width = 3 if triple else 1
            i += width
            while i < n:
                if not raw and source[i] == "\\":
                    out[i] = " "
                    if i + 1 < n and source[i + 1] != "\n":
                        out[i + 1] = " "
                    i += 2
                    continue
                if triple:
                    if source[i : i + 3] == quote * 3:
                        break
                elif source[i] == quote:
                    break
                if source[i] != "\n":
                    out[i] = " "
                i += 1
            i += width
            continue
        i += 1
    return "".join(out)


def matching_brace(masked: str, open_index: int) -> int:
    depth = 0
    for i in range(open_index, len(masked)):
        if masked[i] == "{":
            depth += 1
        elif masked[i] == "}":
            depth -= 1
            if depth == 0:
                return i
    return -1
