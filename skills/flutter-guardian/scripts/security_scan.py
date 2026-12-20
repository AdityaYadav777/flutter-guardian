#!/usr/bin/env python3
"""Scan a Flutter project for likely secret leaks and insecure platform config."""

from __future__ import annotations

import re
import sys
from pathlib import Path

from _common import (
    Finding,
    TEXT_SUFFIXES,
    emit,
    iter_files,
    line_at,
    looks_like_placeholder,
    project_root_from_argv,
    read_text,
    redact_evidence,
    rel,
    snippet_for_line,
)

SECRET_PATTERNS = [
    (
        "SEC-GOOGLE-KEY",
        "critical",
        "Hardcoded Google/Firebase API key",
        re.compile(r"AIza[0-9A-Za-z\-_]{35}"),
        "Remove the key from source. Restrict the key in Google Cloud and rotate it if it was committed.",
    ),
    (
        "SEC-AWS-KEY",
        "critical",
        "Hardcoded AWS access key id",
        re.compile(r"AKIA[0-9A-Z]{16}"),
        "Remove the key from source and rotate the AWS credential.",
    ),
    (
        "SEC-PRIVATE-KEY",
        "critical",
        "Private key material in source",
        re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----"),
        "Remove the private key from the app. Private keys must not ship in a client binary.",
    ),
    (
        "SEC-JWT",
        "high",
        "Hardcoded JWT",
        re.compile(r"eyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}"),
        "Remove the token from source and rotate the session or signing secret if it was real.",
    ),
    (
        "SEC-SERVICE-ACCOUNT",
        "critical",
        "Service account JSON in the project",
        re.compile(r'"type"\s*:\s*"service_account"'),
        "Service account credentials must not ship in a Flutter client. Move them to a backend.",
    ),
]

ASSIGN_RE = re.compile(
    r"""(?i)\b(api[_-]?key|apikey|secret|client[_-]?secret|password|passwd|token|auth[_-]?token|access[_-]?token|refresh[_-]?token)\b\s*[:=]\s*['"]([^'"]{8,})['"]"""
)

HTTP_RE = re.compile(r"""['"]http://(?!localhost|127\.0\.0\.1|10\.0\.2\.2|\[::1\])[^'"]+['"]""")
BAD_CERT_RE = re.compile(r"badCertificateCallback\s*[:=]")
CLEARTEXT_RE = re.compile(r'usesCleartextTraffic\s*=\s*"true"')
ARBITRARY_LOADS_RE = re.compile(r"NSAllowsArbitraryLoads")
BACKUP_RE = re.compile(r'android:allowBackup\s*=\s*"true"')
PREFS_SECRET_RE = re.compile(
    r"""(?i)(SharedPreferences|GetStorage|Hive).{0,80}(token|password|secret|jwt)"""
)
SECURE_STORAGE_WRITE_RE = re.compile(r"FlutterSecureStorage")
FIREBASE_OPEN_RE = re.compile(r"allow\s+read\s*,\s*write\s*:\s*if\s+true")
FIREBASE_AUTH_ONLY_RE = re.compile(r"allow\s+read\s*,\s*write\s*:\s*if\s+request\.auth\s*!=\s*null")
RLS_DISABLE_RE = re.compile(r"DISABLE\s+ROW\s+LEVEL\s+SECURITY", re.IGNORECASE)
SERVICE_ROLE_RE = re.compile(r"""(?i)(service[_-]?role|SUPABASE_SERVICE_ROLE)""")


def add(
    findings: list[Finding],
    *,
    fid: str,
    severity: str,
    title: str,
    path: Path,
    root: Path,
    line: int,
    evidence: str,
    recommendation: str,
    confidence: str = "likely",
) -> None:
    findings.append(
        Finding(
            id=fid,
            severity=severity,
            confidence=confidence,
            category="security",
            title=title,
            file=rel(path, root),
            line=line,
            evidence=redact_evidence(evidence),
            recommendation=recommendation,
        )
    )


def scan_file(path: Path, root: Path, findings: list[Finding]) -> None:
    text = read_text(path)
    if text is None:
        return
    suffix = path.suffix.lower()
    name = path.name.lower()

    for fid, severity, title, pattern, recommendation in SECRET_PATTERNS:
        for match in pattern.finditer(text):
            add(
                findings,
                fid=fid,
                severity=severity,
                title=title,
                path=path,
                root=root,
                line=line_at(text, match.start()),
                evidence=snippet_for_line(text, line_at(text, match.start())),
                recommendation=recommendation,
                confidence="confirmed",
            )

    if suffix in {".dart", ".yaml", ".yml", ".json", ".env", ".properties", ".gradle", ".kts"} or name.startswith(
        ".env"
    ):
        for match in ASSIGN_RE.finditer(text):
            value = match.group(2)
            if looks_like_placeholder(value):
                continue
            line = line_at(text, match.start())
            add(
                findings,
                fid="SEC-HARDCODED-SECRET",
                severity="high",
                title=f"Hardcoded {match.group(1)}",
                path=path,
                root=root,
                line=line,
                evidence=snippet_for_line(text, line),
                recommendation="Load secrets from a backend or CI. Client binaries cannot hide secrets. Rotate any exposed value.",
            )

    if suffix == ".dart":
        for match in HTTP_RE.finditer(text):
            line = line_at(text, match.start())
            add(
                findings,
                fid="SEC-HTTP",
                severity="high",
                title="Cleartext HTTP URL",
                path=path,
                root=root,
                line=line,
                evidence=snippet_for_line(text, line),
                recommendation="Use HTTPS for non-local endpoints.",
            )
        if BAD_CERT_RE.search(text):
            match = BAD_CERT_RE.search(text)
            assert match is not None
            line = line_at(text, match.start())
            add(
                findings,
                fid="SEC-BAD-CERT",
                severity="critical",
                title="Custom TLS certificate callback",
                path=path,
                root=root,
                line=line,
                evidence=snippet_for_line(text, line),
                recommendation="Do not bypass certificate validation. Keep platform TLS defaults in release builds.",
                confidence="confirmed",
            )
        if PREFS_SECRET_RE.search(text) and not SECURE_STORAGE_WRITE_RE.search(text):
            match = PREFS_SECRET_RE.search(text)
            assert match is not None
            line = line_at(text, match.start())
            add(
                findings,
                fid="SEC-PLAINTEXT-STORAGE",
                severity="high",
                title="Possible secret stored in plaintext local storage",
                path=path,
                root=root,
                line=line,
                evidence=snippet_for_line(text, line),
                recommendation="Store session secrets in flutter_secure_storage or the platform keystore.",
                confidence="likely",
            )
        if SERVICE_ROLE_RE.search(text):
            match = SERVICE_ROLE_RE.search(text)
            assert match is not None
            line = line_at(text, match.start())
            add(
                findings,
                fid="SEC-SERVICE-ROLE",
                severity="critical",
                title="Possible Supabase service role reference",
                path=path,
                root=root,
                line=line,
                evidence=snippet_for_line(text, line),
                recommendation="The service role key must never ship in the Flutter app. Use the anon key plus RLS.",
            )

    if name == "androidmanifest.xml" or suffix == ".xml":
        if CLEARTEXT_RE.search(text):
            match = CLEARTEXT_RE.search(text)
            assert match is not None
            line = line_at(text, match.start())
            severity = "medium" if "debug" in path.as_posix().replace("\\", "/") else "high"
            add(
                findings,
                fid="SEC-CLEARTEXT",
                severity=severity,
                title="Android cleartext traffic enabled",
                path=path,
                root=root,
                line=line,
                evidence=snippet_for_line(text, line),
                recommendation="Disable cleartext traffic in release builds.",
                confidence="confirmed",
            )
        if BACKUP_RE.search(text) and "debug" not in path.as_posix().replace("\\", "/"):
            match = BACKUP_RE.search(text)
            assert match is not None
            line = line_at(text, match.start())
            add(
                findings,
                fid="SEC-ALLOW-BACKUP",
                severity="medium",
                title="Android allowBackup is enabled",
                path=path,
                root=root,
                line=line,
                evidence=snippet_for_line(text, line),
                recommendation="Disable backup or exclude sensitive files if the app stores tokens or PII locally.",
                confidence="confirmed",
            )

    if name == "info.plist" or suffix == ".plist":
        if ARBITRARY_LOADS_RE.search(text) and re.search(
            r"NSAllowsArbitraryLoads\s*</key>\s*<true\s*/>", text, re.IGNORECASE
        ):
            match = ARBITRARY_LOADS_RE.search(text)
            assert match is not None
            line = line_at(text, match.start())
            add(
                findings,
                fid="SEC-ATS",
                severity="high",
                title="iOS App Transport Security allows arbitrary loads",
                path=path,
                root=root,
                line=line,
                evidence=snippet_for_line(text, line),
                recommendation="Remove NSAllowsArbitraryLoads from production Info.plist.",
                confidence="confirmed",
            )

    if name.endswith(".rules") or "firestore.rules" in name or "storage.rules" in name:
        for match in FIREBASE_OPEN_RE.finditer(text):
            line = line_at(text, match.start())
            add(
                findings,
                fid="SEC-FIREBASE-OPEN",
                severity="critical",
                title="Firebase rules allow unrestricted read and write",
                path=path,
                root=root,
                line=line,
                evidence=snippet_for_line(text, line),
                recommendation="Require authentication and owner or role checks in security rules.",
                confidence="confirmed",
            )
        for match in FIREBASE_AUTH_ONLY_RE.finditer(text):
            line = line_at(text, match.start())
            add(
                findings,
                fid="SEC-FIREBASE-AUTH-ONLY",
                severity="high",
                title="Firebase rules only check that a user is signed in",
                path=path,
                root=root,
                line=line,
                evidence=snippet_for_line(text, line),
                recommendation="Restrict access to the owning user or an authorized role.",
                confidence="confirmed",
            )

    if suffix == ".sql" or "supabase" in path.as_posix().lower():
        for match in RLS_DISABLE_RE.finditer(text):
            line = line_at(text, match.start())
            add(
                findings,
                fid="SEC-RLS-DISABLED",
                severity="critical",
                title="Row Level Security disabled",
                path=path,
                root=root,
                line=line,
                evidence=snippet_for_line(text, line),
                recommendation="Enable RLS and add owner-scoped policies before exposing the table to the anon key.",
                confidence="confirmed",
            )


FIREBASE_RULE_NAMES = {"firestore.rules", "storage.rules", "database.rules.json"}
FIREBASE_MARKERS = ("firebase_core", "cloud_firestore", "firebase_auth", "package:cloud_firestore", "FirebaseFirestore")
SUPABASE_MARKERS = ("supabase_flutter", "package:supabase", "Supabase.instance")


def project_text_blob(root: Path) -> str:
    chunks: list[str] = []
    pubspec = root / "pubspec.yaml"
    if pubspec.exists():
        chunks.append(read_text(pubspec) or "")
    lib = root / "lib"
    search_root = lib if lib.exists() else root
    for path in iter_files(search_root, suffixes={".dart"}):
        chunks.append(read_text(path) or "")
    return "\n".join(chunks)


def collect_coverage(root: Path) -> dict:
    names = {path.name.lower() for path in iter_files(root)}
    sql_files = [rel(path, root) for path in iter_files(root, suffixes={".sql"})]
    blob = project_text_blob(root)
    firebase_used = any(marker in blob for marker in FIREBASE_MARKERS)
    supabase_used = any(marker in blob for marker in SUPABASE_MARKERS)
    firebase_rules = sorted(name for name in FIREBASE_RULE_NAMES if name in names)
    return {
        "firebase_used": firebase_used,
        "firebase_rule_files": firebase_rules,
        "firebase_rules": "inspected" if firebase_rules else ("not_verified" if firebase_used else "not_applicable"),
        "supabase_used": supabase_used,
        "supabase_sql_files": sql_files,
        "supabase_rls": "inspected" if sql_files else ("not_verified" if supabase_used else "not_applicable"),
    }


def add_coverage_findings(root: Path, coverage: dict, findings: list[Finding]) -> None:
    if coverage["firebase_rules"] == "not_verified":
        findings.append(
            Finding(
                id="SEC-FIREBASE-NOT-VERIFIED",
                severity="info",
                confidence="not_verified",
                category="coverage",
                title="Firebase security rules were not found in the repository",
                file=".",
                line=1,
                evidence="Looked for firestore.rules, storage.rules, and database.rules.json",
                recommendation="Mark Firebase rules as Not verified. Do not report 'nothing found'. Ask for the dashboard rules.",
            )
        )
    if coverage["supabase_rls"] == "not_verified":
        findings.append(
            Finding(
                id="SEC-SUPABASE-NOT-VERIFIED",
                severity="info",
                confidence="not_verified",
                category="coverage",
                title="Supabase RLS policies were not found in the repository",
                file=".",
                line=1,
                evidence="Looked for *.sql migrations and policy files; none were present",
                recommendation="Mark Supabase RLS as Not verified. Dashboard-only policies are not an all-clear.",
            )
        )


def main(argv: list[str]) -> int:
    root = project_root_from_argv(argv)
    findings: list[Finding] = []
    scanned = 0
    extra_names = {".env", "firestore.rules", "storage.rules", "AndroidManifest.xml", "Info.plist"}
    for path in iter_files(root):
        if path.suffix.lower() not in TEXT_SUFFIXES and path.name not in extra_names and not path.name.startswith(
            ".env"
        ):
            continue
        scanned += 1
        scan_file(path, root, findings)
    coverage = collect_coverage(root)
    add_coverage_findings(root, coverage, findings)
    emit("security_scan", root, findings, {"files_scanned": scanned, "coverage": coverage})
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
