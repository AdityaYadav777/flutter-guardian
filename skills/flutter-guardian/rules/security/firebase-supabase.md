# Firebase and Supabase security

## Coverage first

Say where you looked. Repo files and the live dashboard are different surfaces.

| What you found | Report result |
|---|---|
| Rules or SQL policies in the repo | Inspected. Cite the file paths. |
| Client uses Firebase or Supabase, but rules/policies are not in the repo | **Not verified**. They may exist only in the dashboard. |
| No Firebase or Supabase usage | Not applicable |

Never write "nothing found" or "no rule issues" when the policy files were not in the repo. That reads as an all-clear. Use **Not verified** and list the missing paths, for example `firestore.rules`, `storage.rules`, `supabase/migrations/*.sql`.

Ask the user to confirm dashboard rules. Do not invent policy contents.

## Firebase

Inspect `firestore.rules`, `storage.rules`, `database.rules.json`, and client writes. If those files are missing, stop at **Not verified** for Firebase authorization.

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

Inspect SQL migrations, docs, and client usage. If the Flutter app uses Supabase and the repo has no SQL, migrations, or policy files, mark RLS as **Not verified**. Dashboard-only policies are common and invisible to a repo scan.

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
