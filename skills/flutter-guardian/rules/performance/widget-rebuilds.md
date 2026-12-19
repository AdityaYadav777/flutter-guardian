# Widget rebuilds

## Flag

- Large `build()` methods that rebuild an entire screen on a small state change
- `setState` high in the tree for local UI such as a checkbox or animation tick
- `Provider.of<T>(context)` or broad `watch` when only one field is needed
- Creating new `TextEditingController`, `GlobalKey`, futures, or lists inside `build()`
- `MediaQuery.of(context)` or `Theme.of(context)` causing wide rebuilds when a narrower API would do
- Passing non-const lambdas that force child rebuilds on hot lists, when evidence shows a hot path

## Prefer

- Split widgets so state lives near the widgets that need it
- `const` constructors and `const` widgets where arguments are compile-time constant
- Selective listening: `Selector`, `context.select`, Riverpod `select`, Bloc `buildWhen`
- `AnimatedBuilder`, `ValueListenableBuilder`, or `ListenableBuilder` for animation and controller ticks

## Evidence

Missing `const` on a static icon is usually Low / Theoretical.
A root `setState` that rebuilds a large list during typing is Medium or High if the code path is obvious.

Do not claim dropped frames without profile evidence. Recommend Flutter DevTools performance view and the widget rebuild profiler.

## Fix

Move state down, listen narrowly, extract widgets, and add `const` where the analyzer agrees. Measure if the user reported jank.
