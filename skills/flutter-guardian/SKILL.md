---
name: flutter-guardian
description: Audits Flutter and Dart projects for security vulnerabilities, memory leaks, performance bottlenecks, architecture problems, state-management misuse, and code-quality issues, then proposes safe, testable improvements. Use when reviewing a Flutter app, running /audit-all, /audit-security, /audit-memory, /audit-performance, /audit-quality, /audit-state, /optimize-flutter, or /fix-security, or when the user asks about Flutter memory leaks, widget rebuilds, hardcoded secrets, Firebase or Supabase rules, or Flutter code health.
---

# Flutter Guardian

An intelligent Flutter project auditor that detects security vulnerabilities, memory leaks, performance bottlenecks, architectural problems, and code-quality issues, then proposes safe, testable improvements.

Act as a senior Flutter developer and application security engineer reviewing the entire project. Distinguish confirmed issues, likely issues, and theoretical improvements. Static analysis cannot reliably prove runtime memory leaks. Some findings need lifecycle inspection, tests, or DevTools profiling.

## When to use

Apply this skill when the project contains `pubspec.yaml` with a Flutter SDK dependency, or when the user asks to audit, review, optimize, or secure a Flutter app.

Do not apply Flutter-specific rules to unrelated codebases.

## Commands

Treat these chat phrases as commands. If the user asks without a command, default to `/audit-all` for a full review, or the matching focused audit.

| Command | Function | Load these rules |
|---|---|---|
| `/audit-all` | Complete project audit | All rule files below |
| `/audit-security` | Security vulnerabilities | `rules/security/` |
| `/audit-memory` | Memory leaks and lifecycle | `rules/memory/` |
| `/audit-performance` | Performance bottlenecks | `rules/performance/` |
| `/audit-quality` | Code quality and architecture | `rules/code-quality/` |
| `/audit-state` | State management problems | `rules/state-management/` plus relevant memory rules |
| `/optimize-flutter` | Apply approved optimizations | Performance, memory, quality, state rules |
| `/fix-security` | Apply approved security fixes | Security rules |

## Three-stage workflow

Use a three-stage workflow:

1. Analyze: Scan and understand the existing project.
2. Report: Identify problems with evidence, severity, and suggested fixes.
3. Optimize: Apply approved fixes and run regression checks.

Never skip Analyze. Never start Optimize unless the user asked to apply fixes or approved specific findings. Never rewrite Riverpod, Bloc, Provider, or GetX code unless that exact finding was approved. A silent provider rewrite is a defect, even if the new code looks cleaner.

### 1. Analyze

Copy and track:

```
Audit Progress:
- [ ] Confirm Flutter project root (pubspec.yaml)
- [ ] Read pubspec.yaml, analysis_options.yaml, lib/, test/, android/, ios/, web/
- [ ] Identify architecture and state-management libraries
- [ ] Run available toolchain commands
- [ ] Run Flutter Guardian scanners
- [ ] Read the rule files for this command
- [ ] Inspect ownership, lifecycle, and trust boundaries by hand
- [ ] Record every surface inspected and every surface that could not be inspected
```

Confirm the Flutter project root first. If `pubspec.yaml` is missing, stop and say the folder is not a Flutter project.

Identify:

- State management: Riverpod, Bloc/Cubit, Provider, GetX, setState, or mixed
- Backend: Firebase, Supabase, custom API, local DB
- Platforms: Android, iOS, web, desktop
- Architecture: feature folders, repositories, services, clean architecture layers

Run tools from the project root when the toolchain is installed. Skip a tool if it is unavailable and record that in the report. Do not invent tool output.

```bash
flutter analyze
dart fix --dry-run
dart format --output=none --set-exit-if-changed .
flutter pub outdated
```

Resolve `SKILL_DIR` as the directory that contains this `SKILL.md`. That folder is wherever the skill was installed, for example `~/.agents/skills/flutter-guardian` or `.agents/skills/flutter-guardian`. Then run:

```bash
python "$SKILL_DIR/scripts/security_scan.py" <project-root>
python "$SKILL_DIR/scripts/memory_scan.py" <project-root>
python "$SKILL_DIR/scripts/dependency_scan.py" <project-root>
python "$SKILL_DIR/scripts/code_quality_scan.py" <project-root>
```

On Windows, `python` or `py -3` is typical. On macOS/Linux, `python3` is typical. Use absolute paths so the scanners work from any IDE and any project root.

Scanner findings are leads. Confirm each lead in source before reporting it. Discard false positives with a one-line reason in working notes. Do not dump raw scanner JSON at the user.

False-positive checks are mandatory before a memory or state finding is reported:

- Riverpod `autoDispose`, `ref.onDispose`, Bloc `close()`, Provider `dispose`, and GetX `onClose` are valid release paths
- `ref.listen` is not a `Stream.listen` leak
- A widget that reads a provider-owned controller does not need its own `dispose()`
- Do not "fix" a provider by adding a manual `dispose()` on a widget that does not own the resource

If disposal is managed by the state-management library, drop the scanner lead.

Read every rule file required by the command before writing the report:

- [rules/security/secrets.md](rules/security/secrets.md)
- [rules/security/authentication.md](rules/security/authentication.md)
- [rules/security/network-security.md](rules/security/network-security.md)
- [rules/security/storage-security.md](rules/security/storage-security.md)
- [rules/security/firebase-supabase.md](rules/security/firebase-supabase.md)
- [rules/memory/controller-lifecycle.md](rules/memory/controller-lifecycle.md)
- [rules/memory/stream-subscriptions.md](rules/memory/stream-subscriptions.md)
- [rules/memory/timers-listeners.md](rules/memory/timers-listeners.md)
- [rules/memory/async-lifecycle.md](rules/memory/async-lifecycle.md)
- [rules/performance/widget-rebuilds.md](rules/performance/widget-rebuilds.md)
- [rules/performance/image-optimization.md](rules/performance/image-optimization.md)
- [rules/performance/list-performance.md](rules/performance/list-performance.md)
- [rules/performance/api-performance.md](rules/performance/api-performance.md)
- [rules/performance/isolate-usage.md](rules/performance/isolate-usage.md)
- [rules/performance/database.md](rules/performance/database.md)
- [rules/code-quality/clean-architecture.md](rules/code-quality/clean-architecture.md)
- [rules/code-quality/solid-principles.md](rules/code-quality/solid-principles.md)
- [rules/code-quality/dart-best-practices.md](rules/code-quality/dart-best-practices.md)
- [rules/code-quality/error-handling.md](rules/code-quality/error-handling.md)
- [rules/state-management/riverpod.md](rules/state-management/riverpod.md)
- [rules/state-management/bloc.md](rules/state-management/bloc.md)
- [rules/state-management/provider.md](rules/state-management/provider.md)
- [rules/state-management/getx.md](rules/state-management/getx.md)

Use [templates/audit-report.md](templates/audit-report.md) for the report and [templates/optimization-report.md](templates/optimization-report.md) after fixes.

### 2. Report

Every finding needs:

- Severity: Critical, High, Medium, or Low
- Confidence: Confirmed, Likely, Theoretical, or Not verified
- Evidence: file path, line, and the relevant code. For backend rules, also say where you looked.
- Impact
- Recommended fix
- Whether the fix is safe to apply automatically

Evidence rules:

- Quote only the lines needed to prove the issue
- Redact secrets: show type and location, never repeat the full secret
- Do not claim a runtime memory leak as Confirmed from static inspection alone unless disposal is clearly missing for an owned resource
- Do not claim code is slow merely because it looks complicated
- Prefer Flutter DevTools, profile mode, and `flutter test` when a performance claim needs measurement
- Label missing `const`, extra rebuilds, and similar items as Theoretical unless rebuild scope or jank is evidenced
- If Firebase rules, Supabase policies, or other controls live only in a dashboard and are not in the repo, mark that surface **Not verified**. Never write "nothing found", "no issues", or "secure" for a surface you could not inspect. "Nothing found" is an all-clear. **Not verified** is not.

Every security or full audit must include a coverage table:

| Surface | Looked in | Result |
|---|---|---|
| App Dart / platform config | repo paths | Inspected |
| Firebase rules | `firestore.rules` or dashboard | Inspected or Not verified |
| Supabase RLS / policies | SQL migrations or dashboard | Inspected or Not verified |

If the repo uses Supabase or Firebase and the rules are absent, Security cannot be treated as fully reviewed. Do not award a clean Security result for unverified backend policy.

Severity guide:

- Critical: exploitable secret exposure, auth bypass, world-writable backend rules, cleartext credential transport
- High: missing disposal of owned controllers/subscriptions on long-lived screens, broken session handling, sensitive data in insecure storage
- Medium: rebuild waste on hot paths, missing pagination, weak error handling, outdated dependencies with known risk
- Low: style, naming, missing const on cold widgets, minor duplication

Score each category from 100 using only reported findings. Do not score **Not verified** coverage gaps as vulnerabilities. If backend rules were not inspected, qualify the Security score and say it covers repo surfaces only:

- Critical: −15
- High: −8
- Medium: −3
- Low: −1
- Floor at 0

Overall health is the rounded average of Security, Code quality, Performance, and Memory safety. If a category was out of scope, omit it and average the rest. Never invent scores.

If DevTools, tests, or a tool did not run, say so. An illustrative sample score in a template is not a scan result.

### 3. Optimize

`/optimize-flutter` and `/fix-security` apply only approved fixes.

1. Show the report first unless the user already approved specific findings
2. Apply the smallest safe change that fixes the issue
3. Preserve ownership: a child must not dispose a controller owned by a parent, provider, bloc, or `autoDispose` callback
4. Do not rotate, revoke, or publish secrets; tell the user to rotate exposed credentials
5. Do not rewrite architecture unless the user asked for that refactor
6. Run `dart format`, `flutter analyze`, and `flutter test` when available
7. Write the optimization report, including what was skipped and why

If a suggested fix needs product knowledge (auth model, cache TTL, pagination API), propose it and wait.

## Ownership and lifecycle

Understand ownership and lifecycle rather than blindly flagging every controller. A controller owned by a parent should not be disposed by its child.

Flag a resource when the current object created it, or received ownership of it, and does not release it.

Do not flag:

- `widget.controller` or constructor-injected controllers disposed by the child
- Controllers owned by a parent `State`, Form, or state-management object
- Riverpod resources released in `ref.onDispose`, including `autoDispose` providers
- Bloc/Cubit resources released in `close()`
- GetX resources released in `onClose()`
- Framework-owned objects documented as not requiring disposal

Do flag:

- Owned `TextEditingController`, `ScrollController`, `AnimationController`, `PageController`, `TabController`, `FocusNode`, `StreamSubscription`, `Timer`, and listeners with no matching release
- Resources created in `build()`
- `setState`, navigation, or `BuildContext` use after `await` with no `mounted` check
- `ChangeNotifier` that outlives its listeners or is never disposed by its owner

Problematic code:

```dart
class HomeScreenState extends State<HomeScreen> {
  final controller = TextEditingController();
  final scrollController = ScrollController();

  @override
  Widget build(BuildContext context) {
    return TextField(controller: controller);
  }
}
```

The controllers are never disposed.

Recommended implementation:

```dart
class HomeScreenState extends State<HomeScreen> {
  late final TextEditingController controller;
  late final ScrollController scrollController;

  @override
  void initState() {
    super.initState();

    controller = TextEditingController();
    scrollController = ScrollController();
  }

  @override
  void dispose() {
    controller.dispose();
    scrollController.dispose();

    super.dispose();
  }
}
```

## Performance stance

Inspect common Flutter performance problems. Distinguish theoretical improvements from measured performance problems. Use Flutter DevTools and profiling where possible.

| Problem | Recommended solution |
|---|---|
| Excessive rebuilds | Split widgets, use selective listening |
| Missing const | Add const constructors where possible |
| Large lists | ListView.builder / GridView.builder |
| Heavy computation | Isolates where appropriate |
| Expensive build methods | Move calculations outside build |
| Large images | Resize and cache images |
| Unnecessary API calls | Caching and request deduplication |
| Excessive notifications | Selective state updates |
| Animation jank | Profile frames and optimize rendering |

`compute()` / isolates help CPU-bound work such as large JSON parsing or image processing. They do not help ordinary I/O. Do not recommend isolates for small payloads.

## Tools

Use actual development tools rather than relying only on AI code review.

| Tool | Purpose |
|---|---|
| flutter analyze | Dart and Flutter static analysis |
| dart fix --dry-run | Identify automated fixes |
| dart format | Formatting |
| flutter pub outdated | Dependency updates |
| pub.dev advisory information | Dependency security research |
| Dart Code Metrics | Code complexity and maintainability |
| Flutter DevTools | Memory, CPU, frame and widget profiling |
| flutter test | Regression testing |

If Dart Code Metrics or DevTools is unavailable, continue with static inspection and mark those checks as not run. For dependency security, check pub.dev package pages and changelogs. Do not invent CVEs.

## Safety

- Report defensive findings and remediations only
- Do not write exploit PoCs, attack scripts, or steps to abuse a finding
- Do not commit secrets, `.env` files, or keystores
- Keep behavior unchanged unless the finding requires a behavior change, and call that out
- After security or lifecycle fixes, run regression checks when the toolchain exists
