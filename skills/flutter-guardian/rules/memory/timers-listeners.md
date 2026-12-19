# Timers and listeners

## Timers

Flag:

- `Timer` or `Timer.periodic` started by a `State` and never cancelled
- Periodic timers that call `setState` after unmount
- Debounce timers replaced without cancelling the previous timer
- Timers stored only in a local variable inside `initState`

Fix: keep the timer field, `cancel()` in `dispose()`, and guard callbacks with `mounted` when they touch UI.

## Listeners

Flag:

- `controller.addListener` with no `removeListener`
- `FocusNode.addListener` leaks
- `WidgetsBinding.instance.addObserver` with no `removeObserver`
- `ScrollController` listeners added in `initState` and never removed
- Animation status listeners left attached
- `ChangeNotifier.addListener` from a widget that can dispose

`addListener` + `removeListener` must use the same tear-off or function identity. Removing a new closure does nothing.

## ChangeNotifier

- Owner disposes the notifier
- `dispose()` must not be skipped because listeners exist
- Calling `notifyListeners()` after dispose is a bug
- Do not dispose a notifier owned by Provider unless using a create/dispose API correctly

## Severity

- High: periodic timers or observers on navigable screens
- Medium: missing `removeListener` on short-lived widgets
- Low: app-lifetime observer with a single owner
