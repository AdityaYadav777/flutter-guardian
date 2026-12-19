# Clean architecture and separation of concerns

## Look for

- Widgets that call HTTP, SQL, Firebase, or SharedPreferences directly
- Business rules inside `build()` or button callbacks
- No repository or service boundary when the app has multiple data sources
- Domain logic depending on Flutter widgets
- God screens that own UI, networking, mapping, and persistence
- Duplicate API mapping across features

## Preferred shape

Match the project's existing structure. Do not force a rewrite.

A healthy Flutter app usually has:

- Presentation: widgets, state notifiers / blocs
- Domain or use-case layer when the app is large enough to need it
- Data: repositories, DTOs, API/DB clients

Small apps can keep a simple service + UI split. Flag missing layers only when the current mix causes duplication, untestable logic, or security mistakes.

## Severity

- High: data access and auth decisions buried in widgets
- Medium: feature logic duplicated across screens
- Low: folder naming that is merely inconsistent

## Fix

Extract the smallest boundary that removes the problem: repository method, mapper, or notifier. Do not introduce unused layers.
