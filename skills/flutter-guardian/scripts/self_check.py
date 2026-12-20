#!/usr/bin/env python3
"""Self-check Flutter Guardian scanners against fixture sources."""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
FIXTURE = ROOT / "fixtures" / "sample_app"


def run_scanner(name: str) -> dict:
    script = ROOT / name
    completed = subprocess.run(
        [sys.executable, str(script), str(FIXTURE)],
        capture_output=True,
        text=True,
        check=False,
    )
    if completed.returncode != 0:
        raise SystemExit(f"{name} failed:\n{completed.stderr or completed.stdout}")
    return json.loads(completed.stdout)


def ids(payload: dict) -> set[str]:
    return {item["id"] for item in payload["findings"]}


def files_for(payload: dict, finding_id: str) -> set[str]:
    return {item["file"] for item in payload["findings"] if item["id"] == finding_id}


def evidence_blob(payload: dict) -> str:
    return json.dumps(payload)


def main() -> int:
    security = run_scanner("security_scan.py")
    memory = run_scanner("memory_scan.py")
    quality = run_scanner("code_quality_scan.py")
    deps = run_scanner("dependency_scan.py")

    assert "SEC-GOOGLE-KEY" in ids(security), security
    assert "SEC-HARDCODED-SECRET" in ids(security), security
    assert "SEC-FIREBASE-OPEN" in ids(security), security
    assert "SEC-SUPABASE-NOT-VERIFIED" in ids(security), security
    assert security["stats"]["coverage"]["supabase_rls"] == "not_verified", security
    assert security["stats"]["coverage"]["firebase_rules"] == "inspected", security
    blob = evidence_blob(security)
    assert "AIzaSyA-fixture-key-not-real-000000000" not in blob
    assert "super-secret-password" not in blob

    undisposed_files = files_for(memory, "MEM-UNDISPOSED")
    assert "lib/leaky_home.dart" in undisposed_files, memory
    assert "lib/good_home.dart" not in undisposed_files, memory
    assert "lib/injected_child.dart" in files_for(memory, "MEM-DISPOSE-INJECTED"), memory
    injected_undisposed = [
        item
        for item in memory["findings"]
        if item["id"] == "MEM-UNDISPOSED" and item["file"] == "lib/injected_child.dart"
    ]
    assert injected_undisposed == [], injected_undisposed
    riverpod_findings = [
        item for item in memory["findings"] if item["file"] == "lib/riverpod_lifecycle.dart"
    ]
    riverpod_ids = {item["id"] for item in riverpod_findings}
    assert "MEM-RIVERPOD-UNDISPOSED" in riverpod_ids, riverpod_findings
    leaky_lines = [
        item["evidence"]
        for item in riverpod_findings
        if item["id"] == "MEM-RIVERPOD-UNDISPOSED"
    ]
    assert any("TextEditingController" in line for line in leaky_lines), leaky_lines
    assert not any(
        item["id"] == "MEM-LISTEN-UNSTORED" and "ref.listen" in item["evidence"]
        for item in riverpod_findings
    ), riverpod_findings
    disposed_ok = [
        item
        for item in riverpod_findings
        if item["id"] == "MEM-RIVERPOD-UNDISPOSED" and item["line"] <= 10
    ]
    assert disposed_ok == [], disposed_ok

    assert "PERF-LISTVIEW-CHILDREN" in ids(quality), quality
    assert "PERF-JSON-IN-BUILD" in ids(quality), quality
    assert "QUAL-EMPTY-CATCH" in ids(quality), quality
    assert "QUAL-PRINT" in ids(quality), quality

    assert deps["stats"]["pubspec_found"] is True
    assert "http" in deps["stats"]["direct_dependencies"]

    print("self_check: OK")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
