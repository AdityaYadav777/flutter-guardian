# Dart and Flutter best practices

## Look for

- Missing or ignored null safety: unnecessary `!`, `late` used to silence the analyzer
- `dynamic` where a type is known
- Non-idiomatic naming: types not `UpperCamelCase`, members not `lowerCamelCase`
- `print` left in production paths
- Unused dependencies in `pubspec.yaml`
- Duplicate helpers
- Mutable public fields on widgets
- `BuildContext` used across async gaps
- Ignoring `flutter_lints` / `analysis_options.yaml` without reason

## Analyzer

Run `flutter analyze` and `dart fix --dry-run`. Treat analyzer errors as Confirmed. Treat infos as Low unless they hide a real bug.

## Dependencies

- Flag unused or overlapping packages that do the same job
- Flag abandoned packages only with pub.dev evidence
- Do not upgrade major versions during an audit unless the user asked

## Do not flag

- Generated files: `*.g.dart`, `*.freezed.dart`, `*.gr.dart`
- Intentional `// ignore:` with a still-valid reason

## Fix

Prefer analyzer-backed fixes, clearer types, and removal of dead code. Keep the project's existing lint set.
