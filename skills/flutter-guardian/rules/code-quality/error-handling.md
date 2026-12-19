# Error handling

## Look for

- Empty `catch` blocks
- `catch (e)` that swallows errors and leaves the UI in a loading state
- Showing raw exception strings or stack traces to users
- No timeout or failure path on network calls
- `Future`s without error handling in `initState`
- Using exceptions for ordinary control flow
- Retrying forever
- Mapping every failure to a generic success-looking empty list, which hides outages

## Prefer

- Typed failures or a small result type already used by the project
- User-safe messages
- Logged diagnostic detail without secrets
- Explicit loading / data / error UI state
- Fail closed on auth and permission errors

## Severity

- High: auth or payment errors ignored, or secrets logged in errors
- Medium: swallowed network errors, stuck loaders
- Low: inconsistent message copy

## Fix

Catch at the boundary that can recover, surface a recoverable UI state, and keep secrets out of logs.
