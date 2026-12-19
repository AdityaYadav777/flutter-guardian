# Provider and ChangeNotifier

## Flag

- `ChangeNotifierProvider(create: (_) => MyNotifier())` inside `build()`
- `notifyListeners()` called for unrelated fields, rebuilding the whole subtree
- `Provider.of<T>(context)` with `listen: true` (default) when the widget only needs a one-off read
- Missing `dispose()` on a notifier that owns controllers or subscriptions
- `ChangeNotifier` registered without disposal when the provider should own it
- Nested providers that recreate services on every parent rebuild
- UI state duplicated in both a notifier and widget fields

## Prefer

- Create providers above `MaterialApp` or at route scope, not in `build()`
- `context.watch<T>()`, `context.select`, or `Consumer` for listening
- `context.read<T>()` in callbacks
- Split notifiers so unrelated state does not share notifications

## Do not flag

- App-level providers created once in `main()`
- `listen: false` / `read` in event handlers

## Fix

Stabilize provider creation, notify only when needed, and dispose owned resources with the notifier.
