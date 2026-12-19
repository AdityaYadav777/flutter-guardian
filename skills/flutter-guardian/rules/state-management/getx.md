# GetX

## Flag

- `.obs` state updated in ways that rebuild large trees unnecessarily
- `Get.put` inside `build()` or repeated `put` without checking registration
- Controllers never deleted: missing `Get.delete` or `fenix` misuse that resurrects stale state
- Workers (`ever`, `debounce`, `interval`) never disposed
- Business logic, navigation, and API calls mixed in widgets with no controller, when the rest of the app uses GetX controllers
- `GetBuilder` vs `Obx` used inconsistently so updates are missed or overly broad
- Reactive collections mutated without notifying, or notified on every tiny change in a hot list

## Prefer

- Register controllers at route or binding scope
- Dispose workers in `onClose()`
- Keep `Obx` subtrees small
- One registration path per controller

## Do not flag

- App-wide services registered once at startup
- `GetMaterialApp` itself

## Fix

Bind controller lifetime to the route, close workers, and keep reactive rebuild scopes small.
