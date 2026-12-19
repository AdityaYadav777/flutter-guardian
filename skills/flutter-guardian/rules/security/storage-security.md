# Local storage security

## Look for

- Access tokens, refresh tokens, passwords, or PINs in `SharedPreferences`, Hive, GetStorage, or plain files
- Sensitive PII in unencrypted local databases
- `android:allowBackup="true"` with sensitive local data and no backup exclusion
- Logs or screenshots of secret screens with no protection on highly sensitive apps
- Web: tokens in `localStorage` when a more appropriate session strategy exists
- Missing encryption for local DBs that store secrets or regulated data

## Preferred storage

- Session secrets: `flutter_secure_storage` or platform keystore/keychain equivalents
- Non-sensitive prefs: `SharedPreferences` is fine
- Large sensitive datasets: encrypted database, with keys in secure storage

## Do not flag

- Theme, locale, onboarding flags, or other non-sensitive prefs in `SharedPreferences`
- Cached public catalog data

## Severity

- High: long-lived auth tokens in plaintext local storage
- Medium: PII in plaintext local DB, backup enabled with sensitive data
- Low: overly broad local caching of non-sensitive data

## Fix

- Move secrets to secure storage
- Clear secure storage on logout
- Disable backup or exclude sensitive files when the data warrants it
- Do not invent a custom crypto scheme
