# Bloc and Cubit

## Flag

- `Bloc` / `Cubit` created inside `build()` so it resets every rebuild
- Missing `close()` when the widget owns the bloc
- Subscriptions started in the bloc and not cancelled in `close()`
- Emitting after `close`
- Huge state objects that rebuild the whole tree on any field change
- Business logic in widgets instead of the bloc, when the project is otherwise bloc-based
- `BlocBuilder` with no `buildWhen` on a hot, frequently changing state
- Duplicate events that retrigger the same network call with no debounce or transformer

## Prefer

- `BlocProvider` at the right lifetime
- Immutable state
- `buildWhen` / `listenWhen` for noisy states
- Event transformers for search (`debounce`, `restartable`) when the project already uses bloc_concurrency

## Do not flag

- A root `BlocProvider` for session state
- Simple Cubits for local form state

## Fix

Create blocs above the widgets that need them, close owned blocs, cancel subscriptions in `close()`, and narrow rebuilds.
