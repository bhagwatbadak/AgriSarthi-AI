# Security checklist (do this BEFORE making the repo public)

## Already fixed in this version
| Issue | Fix |
|---|---|
| ThingSpeak key + channel hard-coded in `soil-moisture.html` | Removed; now read from the logged-in user's rover |
| Any logged-in user could open `admin.html` | Page now requires a document in Firestore `admins/<uid>` |
| Device passwords made with `Math.random()` | Uses `crypto.getRandomValues` |
| Alert cards built with `innerHTML` from sensor data | Use `textContent` |
| Firebase config copy-pasted in 5 files | One file: `web/js/firebase-config.js` |

## Still to do (important)
1. **Rotate the ThingSpeak keys.** The old read key `B0QLIDAJ1HQ12XTP` was in your files; treat it as leaked (ThingSpeak → Channel → API Keys → Generate New). Git history keeps old versions, so rotate even though the key is gone from the code.
2. **Write Firestore Security Rules.** Without rules, "test mode" lets anyone read/write everything. Minimum starting point:
```
rules_version = '2';
service cloud.firestore {
  match /databases/{database}/documents {
    function isAdmin() { return exists(/databases/$(database)/documents/admins/$(request.auth.uid)); }

    match /users/{uid}   { allow read, write: if request.auth != null && request.auth.uid == uid; }
    match /admins/{uid}  { allow read: if request.auth != null && request.auth.uid == uid; allow write: if false; }
    match /channels/{id} { allow read, write: if isAdmin(); }   // see note below
  }
}
```
   **Note:** with these strict rules `signup.html` and `dashboard.html` can no longer read `channels` directly. The real fix is to move that logic to a **Firebase Cloud Function** (server side) that (a) verifies the device password, (b) claims the device, and (c) returns the ThingSpeak read key only to the owner. Keys should also live in a separate `channelSecrets` collection, and passwords should be stored hashed.
3. **Restrict the Firebase API key** to your domain (Google Cloud Console → Credentials).
4. **Private MQTT broker** with username/password instead of public `broker.hivemq.com`.
5. **Lock down the AI server** in production: set `ALLOWED_ORIGINS=https://your-site`, serve over HTTPS, and add rate limiting.
6. Never commit `.env` files, `.pt` weights or private datasets (already in `.gitignore`).

## References
* Firestore Security Rules: https://firebase.google.com/docs/firestore/security/get-started
* Cloud Functions for Firebase: https://firebase.google.com/docs/functions
* Restricting API keys: https://cloud.google.com/docs/authentication/api-keys
* OWASP Top 10: https://owasp.org/www-project-top-ten/
