# Image optimization

## Flag

- Full-resolution network or asset images displayed in small avatars or list tiles
- No caching strategy for repeated network images
- `Image.network` in long lists with no size constraints
- Decoding large images on the UI isolate
- Missing placeholders causing layout jumps, when it also retriggers work
- Precaching huge galleries eagerly

## Prefer

- `cacheWidth` / `cacheHeight` sized to the display pixels
- A maintained caching package already used by the project, or Flutter's image cache with sensible sizes
- Thumbnails from the backend when available
- `precacheImage` only for imminent screens

## Do not flag

- Full-screen photo viewers that need high resolution
- Small local assets already sized correctly

## Evidence

File size and decoded dimensions matter more than widget type. If sizes are unknown, mark the finding Theoretical and recommend checking image decode size in DevTools.

## Fix

Resize to layout size, cache, and avoid loading original camera images into list cells.
