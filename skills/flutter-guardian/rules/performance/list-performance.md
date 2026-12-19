# List and grid performance

## Flag

- `ListView(children: ...)` or `Column` + `map` for long or unbounded collections
- `GridView.count` / `GridView(children:)` for large datasets
- `shrinkWrap: true` nested lists without a bounded need
- Missing `itemExtent` or prototype when items are uniform and the list is long
- Expensive item widgets with no `const` or key strategy on dynamic lists
- Loading the entire remote collection to show the first page

## Prefer

- `ListView.builder` / `ListView.separated`
- `GridView.builder`
- Pagination or lazy loading for remote data
- Stable keys when items can reorder

## Do not flag

- Short static lists: settings pages, a handful of menu items, form fields
- `shrinkWrap` for a short nested list inside another scroll view when the item count is small

## Severity

- High: unbounded or clearly large collections built eagerly
- Medium: medium lists on a hot screen with extra work per item
- Low: small lists that could use a builder but will not matter

## Fix

Switch to builder constructors, paginate remote data, and keep item `build()` cheap.
