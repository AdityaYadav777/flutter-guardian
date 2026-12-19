# Isolates and main-isolate blocking

## Flag

- Large `jsonDecode` of big payloads on the UI isolate
- Image processing, compression, encryption, or ZIP work on the UI isolate
- Tight loops, sorting huge lists, or crypto in `build()` or gesture handlers
- Synchronous file reads of large files on the UI isolate

## Prefer

- `compute()` for simple one-shot CPU work
- `Isolate.run` on current Dart versions
- Existing project helpers if they already wrap isolate work

## Do not flag

- Small JSON maps
- Ordinary `await http.get` — network I/O does not need an isolate
- Work already done on the backend

## Evidence

Payload size and user-reported jank matter. If size is unknown, mark Theoretical and suggest measuring in profile mode.

## Fix

Move CPU-bound work off the main isolate, pass transferable data, and keep UI updates on the main isolate after the result returns. Check `mounted` before applying results.
