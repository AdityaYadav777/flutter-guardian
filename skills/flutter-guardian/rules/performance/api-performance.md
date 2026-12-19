# API performance

## Flag

- N+1 requests: fetch a list, then fetch each item in a loop
- Missing pagination on endpoints that can return large collections
- The same request fired from multiple widgets on first build
- No request cancellation when a search query changes or a screen is popped
- Polling with a short interval and no backoff
- Parsing large JSON on the UI isolate
- Chatty waterfalls that could be one backend call
- Retry storms

## Prefer

- Batch or include related resources in one request
- Page or cursor APIs
- In-flight request deduplication and a cache with a clear TTL
- Cancel tokens (`Dio`) or ignore stale responses by request id
- Debounce search

## Do not flag

- A single startup request for required session data
- Parallel requests for independent resources that the screen needs immediately

## Evidence

Count request sites in repositories and widgets. If the backend contract is unknown, recommend pagination rather than inventing query parameters.

## Fix

Deduplicate, cache, paginate, cancel stale work, and move heavy parsing off the UI isolate when payload size justifies it.
