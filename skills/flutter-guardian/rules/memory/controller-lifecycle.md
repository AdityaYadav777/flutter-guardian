# Controller lifecycle

## Owned resources that usually need disposal

- `TextEditingController`
- `ScrollController`
- `AnimationController` (`SingleTickerProviderStateMixin` / `TickerProviderStateMixin`)
- `PageController`, `TabController`
- `FocusNode`
- `VideoPlayerController` and similar plugin controllers
- `ChangeNotifier` created by the `State` or other owner

## Ownership rules

Dispose only what this object owns.

| Situation | Who disposes |
|---|---|
| `State` creates the controller | That `State` |
| Parent passes `controller` into a child | Parent |
| Child uses `widget.controller` | Child does **not** dispose |
| Optional injected controller; child creates a fallback | Child disposes only the fallback |
| Provider / Riverpod / Bloc owns the controller | That owner, not random widgets |

## Flag

- Owned controller field with no `dispose()`
- `dispose()` that forgets one owned controller
- Controller created inside `build()`
- Controller stored on a `StatelessWidget` or `StatefulWidget` object
- `AnimationController` without a ticker provider, or ticker provider without disposing the controller
- `late` controller used after dispose because a callback still fires

## Do not flag

- Injected controllers
- `const` widgets with no controllers
- Ephemeral controllers documented as disposed by a helper that is actually called

## Fix pattern

Create in `initState` or as a field initializer, dispose in `dispose()`, then call `super.dispose()`.

For `AnimationController`, dispose the controller in `dispose()`. Mixins do not dispose the controller for you.
