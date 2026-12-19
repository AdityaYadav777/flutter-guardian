#!/usr/bin/env python3
"""Heuristic lifecycle scan for Flutter controllers, subscriptions, timers, and listeners."""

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

DISPOSE_TYPES = {
    "TextEditingController": "dispose",
    "ScrollController": "dispose",
    "AnimationController": "dispose",
    "PageController": "dispose",
    "TabController": "dispose",
    "FocusNode": "dispose",
    "VideoPlayerController": "dispose",
    "ChangeNotifier": "dispose",
    "StreamSubscription": "cancel",
    "Timer": "cancel",
}

CLASS_RE = re.compile(
    r"class\s+(\w+)(?:\s+extends\s+([^\n{]+?))?(?:\s+with\s+[^\n{]+?)?(?:\s+implements\s+[^\n{]+?)?\s*\{"
)
FIELD_RE = re.compile(
    r"(?:late\s+)?(?:final\s+)?("
    + "|".join(DISPOSE_TYPES)
    + r")(?:<[^>;]+>)?\??\s+(\w+)\s*[;=]"
)
ASSIGN_RE = re.compile(
    r"(\w+)\s*=\s*(" + "|".join(DISPOSE_TYPES) + r")\s*\("
)
WIDGET_FIELD_RE = re.compile(
    r"(?:final\s+)?(" + "|".join(DISPOSE_TYPES) + r")(?:<[^>;]+>)?\??\s+(\w+)\s*;"
)
LISTEN_NO_STORE_RE = re.compile(r"\.listen\s*\(")
ADD_LISTENER_RE = re.compile(r"\.addListener\s*\(")
REMOVE_LISTENER_RE = re.compile(r"\.removeListener\s*\(")
ADD_OBSERVER_RE = re.compile(r"addObserver\s*\(")
REMOVE_OBSERVER_RE = re.compile(r"removeObserver\s*\(")
CREATE_IN_BUILD_RE = re.compile(
    r"(" + "|".join(t for t in DISPOSE_TYPES if t not in {"StreamSubscription", "Timer"}) + r")\s*\("
)
AWAIT_RE = re.compile(r"\bawait\b")
SETSTATE_RE = re.compile(r"\bsetState\s*\(")
MOUNTED_RE = re.compile(r"\bmounted\b")


def add(findings: list[Finding], **kwargs) -> None:
    findings.append(Finding(category="memory", **kwargs))


def class_spans(masked: str) -> list[tuple[str, str, int, int, int]]:
    spans = []
    for match in CLASS_RE.finditer(masked):
        brace = masked.find("{", match.start())
        end = matching_brace(masked, brace)
        if end == -1:
            continue
        extends = (match.group(2) or "").strip()
        spans.append((match.group(1), extends, match.start(), brace, end))
    return spans


def widget_injected_names(masked: str, spans: list[tuple[str, str, int, int, int]]) -> dict[str, set[str]]:
    widgets: dict[str, set[str]] = {}
    for name, extends, start, brace, end in spans:
        if "StatefulWidget" not in extends and "StatelessWidget" not in extends:
            continue
        body = masked[brace : end + 1]
        names = {m.group(2) for m in WIDGET_FIELD_RE.finditer(body)}
        ctor = re.search(rf"{name}\s*\((.*?)\)\s*(?::|{{|;)", body, re.DOTALL)
        if ctor:
            names.update(re.findall(r"this\.(\w+)", ctor.group(1)))
        widgets[name] = names
    return widgets


def state_widget_name(extends: str) -> str | None:
    match = re.search(r"State<\s*(\w+)\s*>", extends)
    return match.group(1) if match else None


def method_body(masked_body: str, method: str) -> str:
    match = re.search(rf"\b{method}\s*\([^)]*\)\s*(?:async\s*)?\{{", masked_body)
    if not match:
        return ""
    open_index = masked_body.find("{", match.start())
    end = matching_brace(masked_body, open_index)
    if end == -1:
        return ""
    return masked_body[open_index : end + 1]


def scan_dart(path: Path, root: Path, text: str, findings: list[Finding]) -> None:
    masked = mask_dart(text)
    spans = class_spans(masked)
    injected = widget_injected_names(masked, spans)

    for name, extends, start, brace, end in spans:
        body = masked[brace : end + 1]
        original_body_start = brace
        is_state = "State<" in extends.replace(" ", "")
        is_widget = "StatefulWidget" in extends or "StatelessWidget" in extends
        dispose_body = method_body(body, "dispose")
        close_body = method_body(body, "close")
        on_close = method_body(body, "onClose")
        release_body = dispose_body + close_body + on_close

        owned: dict[str, str] = {}
        for match in FIELD_RE.finditer(body):
            owned[match.group(2)] = match.group(1)
        for match in ASSIGN_RE.finditer(body):
            owned.setdefault(match.group(1), match.group(2))

        widget_name = state_widget_name(extends)
        injected_names = injected.get(widget_name or "", set())

        if is_widget:
            for match in FIELD_RE.finditer(body):
                field_type, field_name = match.group(1), match.group(2)
                if field_name in injected.get(name, set()) and "=" not in match.group(0):
                    continue
                if "=" in match.group(0) or field_type:
                    line = line_at(masked, original_body_start + match.start())
                    add(
                        findings,
                        id="MEM-WIDGET-OWNS-RESOURCE",
                        severity="high",
                        confidence="likely",
                        title=f"{field_type} stored on widget class {name}",
                        file=rel(path, root),
                        line=line,
                        evidence=snippet_for_line(text, line),
                        recommendation="Create controllers on State or another owner with a dispose path. Widget instances are recreated.",
                    )

        if not (is_state or "ChangeNotifier" in extends or "Cubit" in extends or "Bloc" in extends or "GetxController" in extends):
            continue

        for field_name, field_type in owned.items():
            if field_name in injected_names:
                continue
            release = DISPOSE_TYPES[field_type]
            released = bool(re.search(rf"\b{field_name}\s*\.\s*{release}\s*\(", release_body))
            if released:
                continue
            field_match = re.search(rf"\b{field_name}\b", body)
            line = line_at(masked, original_body_start + (field_match.start() if field_match else 0))
            add(
                findings,
                id="MEM-UNDISPOSED",
                severity="high",
                confidence="likely",
                title=f"Owned {field_type} '{field_name}' is not released",
                file=rel(path, root),
                line=line,
                evidence=snippet_for_line(text, line),
                recommendation=f"Call {field_name}.{release}() in dispose()/close()/onClose(), unless a parent owns this object.",
            )

        if is_state:
            for injected_name in injected_names:
                if re.search(rf"widget\.{injected_name}\s*\.\s*dispose\s*\(", dispose_body):
                    match = re.search(rf"widget\.{injected_name}\s*\.\s*dispose\s*\(", dispose_body)
                    assert match is not None
                    dispose_at = body.find(dispose_body)
                    line = line_at(masked, original_body_start + dispose_at + match.start())
                    add(
                        findings,
                        id="MEM-DISPOSE-INJECTED",
                        severity="high",
                        confidence="likely",
                        title=f"Child dispose() releases injected '{injected_name}'",
                        file=rel(path, root),
                        line=line,
                        evidence=snippet_for_line(text, line),
                        recommendation="Do not dispose a controller owned by a parent. Dispose only locally created fallbacks.",
                    )

        build_body = method_body(body, "build")
        if build_body:
            for match in CREATE_IN_BUILD_RE.finditer(build_body):
                line = line_at(masked, original_body_start + body.find(build_body) + match.start())
                add(
                    findings,
                    id="MEM-CREATE-IN-BUILD",
                    severity="high",
                    confidence="likely",
                    title=f"{match.group(1)} created inside build()",
                    file=rel(path, root),
                    line=line,
                    evidence=snippet_for_line(text, line),
                    recommendation="Create the resource once in initState or a state owner, then dispose it.",
                )

        if LISTEN_NO_STORE_RE.search(body) and "StreamSubscription" not in owned.values():
            match = LISTEN_NO_STORE_RE.search(body)
            assert match is not None
            line = line_at(masked, original_body_start + match.start())
            add(
                findings,
                id="MEM-LISTEN-UNSTORED",
                severity="high",
                confidence="likely",
                title=f"Stream.listen in {name} is not stored for cancellation",
                file=rel(path, root),
                line=line,
                evidence=snippet_for_line(text, line),
                recommendation="Keep the StreamSubscription and cancel it when the owner is disposed.",
            )

        if ADD_LISTENER_RE.search(body) and not REMOVE_LISTENER_RE.search(release_body or body):
            match = ADD_LISTENER_RE.search(body)
            assert match is not None
            line = line_at(masked, original_body_start + match.start())
            add(
                findings,
                id="MEM-LISTENER",
                severity="medium",
                confidence="likely",
                title=f"addListener in {name} has no matching removeListener",
                file=rel(path, root),
                line=line,
                evidence=snippet_for_line(text, line),
                recommendation="Remove the same listener tear-off in dispose().",
            )

        if ADD_OBSERVER_RE.search(body) and not REMOVE_OBSERVER_RE.search(release_body or body):
            match = ADD_OBSERVER_RE.search(body)
            assert match is not None
            line = line_at(masked, original_body_start + match.start())
            add(
                findings,
                id="MEM-OBSERVER",
                severity="high",
                confidence="likely",
                title=f"WidgetsBinding observer in {name} is not removed",
                file=rel(path, root),
                line=line,
                evidence=snippet_for_line(text, line),
                recommendation="Call removeObserver in dispose().",
            )

        if is_state and AWAIT_RE.search(body) and SETSTATE_RE.search(body) and not MOUNTED_RE.search(body):
            match = AWAIT_RE.search(body)
            assert match is not None
            line = line_at(masked, original_body_start + match.start())
            add(
                findings,
                id="MEM-ASYNC-MOUNTED",
                severity="medium",
                confidence="likely",
                title=f"Async work in {name} uses setState with no mounted check",
                file=rel(path, root),
                line=line,
                evidence=snippet_for_line(text, line),
                recommendation="After await, return if !mounted before touching UI or controllers.",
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
    emit("memory_scan", root, findings, {"files_scanned": scanned})
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
