# Async lifecycle

## Flag

- `await` then `setState`, `Navigator`, `ScaffoldMessenger`, or `Theme.of(context)` with no `mounted` check
- Futures started in `initState` that complete after dispose and write to disposed controllers
- `BuildContext` stored on a field and used later
- `unawaited` work that captures `State` and updates UI
- Missing cancellation of in-flight HTTP when the screen is popped, if the result would update disposed state
- `compute` or isolate callbacks that touch UI objects directly

## Required pattern

```dart
final result = await repository.load();
if (!mounted) return;
setState(() => _data = result);
```

For `BuildContext` after async gaps, check `context.mounted` on current Flutter versions, or `mounted` on `State`.

## Unnecessary retention

Flag when it is clear from code:

- Unbounded lists or maps used as caches with no eviction
- Static fields holding `BuildContext`, controllers, or large images
- Closures that capture a large state object for app lifetime

Do not flag ordinary state kept for the life of a screen.

## Confidence

Missing `mounted` checks are often Likely bugs, not proven memory leaks. Missing disposal of owned resources is a stronger lifecycle finding.

Static analysis cannot reliably prove runtime memory leaks. Recommend DevTools memory snapshots for suspected retention after navigation.
