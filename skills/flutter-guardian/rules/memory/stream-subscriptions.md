# Stream subscriptions

## Flag

- `Stream.listen` assigned to a field with no `cancel()` in `dispose` / `close` / `onDispose`
- Listen without storing the `StreamSubscription`, so it cannot be cancelled
- `await for` in a `State` method with no stop condition when the widget is disposed
- Replacing a subscription without cancelling the previous one
- Broadcast streams listened to from widgets that can unmount
- Firebase, WebSocket, connectivity, or BLE listeners started in `initState` and never cancelled

## Do not flag

- `ref.listen` / `ref.listenManual` — these are Riverpod listeners, not raw `Stream.listen`
- Subscriptions cancelled in `ref.onDispose`, Bloc `close()`, or GetX `onClose()`
- `StreamProvider` that returns a stream and lets Riverpod cancel it

## Ownership

- The object that called `listen` cancels the subscription
- A repository may own app-lifetime subscriptions; that is valid if the lifetime is intentional and documented
- Widgets should not cancel subscriptions owned by a parent or provider unless they created them

## Preferred patterns

```dart
late final StreamSubscription<T> _sub;

@override
void initState() {
  super.initState();
  _sub = stream.listen(_onData);
}

@override
void dispose() {
  _sub.cancel();
  super.dispose();
}
```

Riverpod: cancel in `ref.onDispose`.
Bloc: cancel in `close()`.
ChangeNotifier: cancel in `dispose()`.

## Severity

- High: subscriptions on screens that are pushed and popped, especially if the callback calls `setState`
- Medium: long-lived leaks in services that recreate listeners
- Low: app-lifetime listeners with a clear owner
