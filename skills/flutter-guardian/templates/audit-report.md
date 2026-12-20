# Flutter project health report

**Project:** `<name>`
**Scope:** `/audit-all` | focused command
**Tools run:** `<flutter analyze, scanners, ...>`
**Tools skipped:** `<reason>`

## Coverage

| Surface | Looked in | Result |
|---|---|---|
| Flutter / Dart source | `lib/`, `test/` | Inspected |
| Android / iOS config | manifest, plist, gradle | Inspected / Not present |
| Firebase rules | repo rule files or dashboard | Inspected / **Not verified** |
| Supabase RLS and policies | SQL migrations or dashboard | Inspected / **Not verified** |

If a backend is used and its rules are not in the repo, write **Not verified**. Do not write "nothing found".

## Scores

| Category | Score |
|---|---|
| Overall health | `NN/100` |
| Security | `NN/100` |
| Code quality | `NN/100` |
| Performance | `NN/100` |
| Memory safety | `NN/100` |

Scores come from confirmed report findings only. Omit a category that was out of scope.

## Detected issues

| Severity | Count |
|---|---|
| Critical | `N` |
| High | `N` |
| Medium | `N` |
| Low | `N` |

## Findings

### [SEVERITY] Short title

- **Confidence:** Confirmed | Likely | Theoretical | Not verified
- **Category:** Security | Memory | Performance | Code quality | State management
- **Evidence:** `path/to/file.dart:LINE`
- **Impact:** What goes wrong for users, security, or maintainability
- **Recommendation:** Smallest safe fix
- **Auto-fix:** Yes | Needs approval | Needs product decision

```dart
// relevant excerpt, secrets redacted
```

## Lifecycle and ownership notes

List resources inspected and whether ownership was local, injected, or managed by Riverpod `autoDispose` / `ref.onDispose`, Bloc `close()`, or GetX `onClose()`. Record discarded false positives in one line each.

## Performance notes

Separate measured issues from theoretical improvements. Note if DevTools or profile mode was not run.

## Dependency notes

Summarize `flutter pub outdated` and any pub.dev advisory research. Do not invent CVEs.

## Residual risk

What still needs runtime profiling, backend rule review, or credential rotation.
