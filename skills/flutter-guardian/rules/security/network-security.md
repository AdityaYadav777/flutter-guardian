# Network security

## Look for

- `http://` API calls for anything other than local development
- `badCertificateCallback` that returns `true`
- Custom `HttpOverrides` that disable certificate checks
- Android `usesCleartextTraffic="true"` in production manifests
- iOS `NSAllowsArbitraryLoads` set to true
- Sensitive tokens in query strings
- Missing timeouts, unbounded retries, or retries of non-idempotent POSTs
- Certificate pinning implemented incorrectly (pinning the leaf only, no backup pin, debug bypass left on)

## Android and iOS

Inspect:

- `android/app/src/main/AndroidManifest.xml`
- `android/app/src/debug/` and profile manifests separately from release
- `ios/Runner/Info.plist`
- Network security config XML if present

Debug-only cleartext can be Medium if release is locked down. Production cleartext is High or Critical when credentials are sent.

## Do not flag

- `http://localhost`, `http://10.0.2.2`, or emulator loopback used only in debug flavors
- Documented certificate pinning with a debug-only bypass that cannot ship

## Fix

- Use HTTPS with platform TLS defaults
- Remove blanket certificate bypasses
- Keep debug network exceptions out of release builds
- Put tokens in headers, not URLs
