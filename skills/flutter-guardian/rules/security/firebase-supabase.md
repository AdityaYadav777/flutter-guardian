# Firebase and Supabase security

## Firebase

Inspect `firestore.rules`, `storage.rules`, `database.rules.json`, and client writes.

Flag:

- `allow read, write: if true`
- Rules that check only `request.auth != null` for per-user data
- Client-side only validation of roles stored in a user-writable document
- Storage rules that allow any authenticated user to read or write any path
- Admin SDK or service-account JSON in the Flutter app
- App Check discussed as optional when the backend is otherwise open — recommend it as defense in depth, not as the only control

Safe pattern for user data:

```
allow read, write: if request.auth != null && request.auth.uid == userId;
```

Also validate field types and forbid privilege fields (`role`, `isAdmin`) from client writes.

## Supabase

Inspect SQL migrations, docs, and client usage.

Flag:

- Tables without Row Level Security
- `DISABLE ROW LEVEL SECURITY`
- Policies using `true` or `auth.role() = 'authenticated'` for private rows
- Service role key in the Flutter app
- Storage buckets marked public that hold private files

The anon key is expected in the client. The service role key is Critical if present.

## Client code

- Do not trust hidden fields or UI role checks
- Use user-scoped queries, but remember queries are not a security boundary
- Handle permission-denied errors without leaking rule details to end users

## Fix

- Tighten rules and policies to owner or role checks enforced by the backend
- Keep privileged keys off the device
- Ask the user to deploy rule changes; client code changes alone do not secure Firebase or Supabase
