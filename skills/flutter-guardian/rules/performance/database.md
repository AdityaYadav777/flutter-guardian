# Database and local query performance

## Flag

- Queries with no `WHERE` / index for frequent lookups on large tables
- Loading an entire SQLite, Hive, or Isar collection to filter in Dart
- N+1 local queries inside a list build or loop
- Missing pagination for local history or chat tables
- Opening a database repeatedly instead of reusing a connection
- Heavy queries on the UI path during `build()`
- No cache, so every screen visit repeats the same expensive read

## Prefer

- Indexed columns used in filters and joins
- `LIMIT` / pagination
- Query in the repository, not in widgets
- Watch only the rows the screen needs

## Do not flag

- Small lookup tables loaded once
- Prototype apps with tiny local datasets, unless the query pattern will not scale

## Fix

Push filters into the database, add indexes that match real queries, paginate, and keep DB work out of `build()`.
