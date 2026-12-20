# Riverpod

## False positives

Riverpod often owns disposal. Do not require a widget `dispose()` for a provider-owned object.

Valid release paths:

- `ref.onDispose(() => controller.dispose())`
- `ref.onDispose(controller.dispose)`
- `ref.onDispose(subscription.cancel)`
- `Provider.autoDispose` / `Notifier` lifetime that already registers `onDispose`

Do not flag:

- `ref.listen` as a leaked `Stream.listen`
- A `ConsumerWidget` that uses `ref.watch` and a controller from the provider
- Missing `autoDispose` on an intentionally long-lived session provider

Do flag a provider that creates a controller, socket, or subscription and never registers `ref.onDispose`.

Never rewrite providers, add `autoDispose`, or move controllers during an audit unless the user approved that finding.

## Flag

- Providers recreated because they are declared inside `build()`
- `ref.watch` on a large object when `select` would do
- Missing `autoDispose` on screen-scoped providers that hold controllers, sockets, or caches
- `autoDispose` on providers that must survive navigation, causing refetch storms
- Async work with no `AsyncValue` error/loading handling
- Using `ref.read` in `build()` to hide a needed subscription
- Controllers created in providers and never closed in `ref.onDispose`
- Duplicate sources of truth: provider state plus local `setState` copies

## Prefer

- Top-level or `static` provider declarations
- `ref.watch` in build, `ref.read` in callbacks
- `select` for narrow rebuilds
- `ref.onDispose` for subscriptions, timers, and controllers
- `family` + `autoDispose` for per-id screen data when appropriate

## Do not flag

- Intentionally long-lived providers for session or app config
- `keepAlive` with a clear cache reason

## Fix

Align provider lifetime with the data lifetime, listen narrowly, and dispose owned resources in `onDispose`.
