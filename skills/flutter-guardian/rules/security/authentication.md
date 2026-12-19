# Authentication and authorization

## Look for

- Client-only auth checks that the backend does not enforce
- Tokens stored in memory only with no refresh or expiry handling, or never cleared on logout
- Authorization decided solely from local UI flags (`isAdmin` from a local bool)
- Deep links or routes that open privileged screens without a session check
- Password reset, OTP, or magic-link flows that trust client-side success only
- Missing logout cleanup: tokens, cached user data, websocket sessions
- Biometric unlock that reveals data without validating a still-valid session

## Flutter specifics

- Route guards in `GoRouter.redirect`, `Navigator`, or GetX middleware must not be the only control
- Firebase/Supabase auth state listeners must handle signed-out and token-refresh failures
- Do not treat a decoded JWT payload as proof of authorization without signature verification on a trusted backend

## Severity

- Critical: privileged action possible with no server-side authorization
- High: tokens persist after logout, or session fixation / missing expiry handling
- Medium: incomplete route guards, weak client validation
- Low: auth UX issues with no security impact

## Fix

- Enforce authorization on the server or in backend security rules
- Clear credentials and user caches on logout
- Refresh tokens securely and fail closed when refresh fails
- Keep route guards as UX, not as the security boundary
