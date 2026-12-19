# Secrets

## Look for

- Hardcoded API keys, passwords, tokens, client secrets, private keys, webhook secrets
- Secrets in Dart, `.env` committed to git, `google-services.json` comments, Gradle, plist, CI files
- Secrets logged with `print`, `debugPrint`, or crash reporters
- Secrets in source control history mentions or example files copied into production code

## Patterns

- `AIza...` Google/Firebase keys in client code are still secrets if they are unrestricted. Flag them and recommend restriction, not just hiding.
- `-----BEGIN PRIVATE KEY-----`
- Assignments named `apiKey`, `token`, `password`, `secret`, `clientSecret`
- JWTs (`eyJ...`)

## Do not flag

- Obvious placeholders: `YOUR_API_KEY`, `changeme`, `example`, `<token>`
- Public Firebase project IDs or app IDs with no key material
- Keys loaded from `--dart-define`, flavor config, or a backend, when the value is not in source

## Severity

- Critical: live-looking private keys, passwords, service-account JSON, unrestricted secret keys
- High: hardcoded third-party API keys or session tokens
- Medium: secrets in logs or debug screens
- Low: placeholder secrets left in sample code that ships

## Fix

- Remove the secret from source
- Load from a backend, CI secret, or `--dart-define` for non-confidential client config
- Treat mobile app binaries as public. Anything in the app can be extracted. True secrets belong on a server.
- Tell the user to rotate any exposed credential. Do not reprint the secret.
