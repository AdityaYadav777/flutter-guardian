# Flutter project health report

**Project:** `<name>`
**Scope:** `/audit-all` | focused command
**Tools run:** `<flutter analyze, scanners, ...>`
**Tools skipped:** `<reason>`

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

- **Confidence:** Confirmed | Likely | Theoretical
- **Category:** Security | Memory | Performance | Code quality | State management
- **Evidence:** `path/to/file.dart:LINE`
- **Impact:** What goes wrong for users, security, or maintainability
- **Recommendation:** Smallest safe fix
- **Auto-fix:** Yes | Needs approval | Needs product decision

```dart
// relevant excerpt, secrets redacted
```

## Lifecycle and ownership notes

List resources inspected and whether ownership was local or injected.

## Performance notes

Separate measured issues from theoretical improvements. Note if DevTools or profile mode was not run.

## Dependency notes

Summarize `flutter pub outdated` and any pub.dev advisory research. Do not invent CVEs.

## Residual risk

What still needs runtime profiling, backend rule review, or credential rotation.
