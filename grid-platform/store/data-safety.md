# Google Play – Data safety form (recommended answers)
- Does the app collect or share user data? **No**
- Is data encrypted in transit? The app transmits no data → **Not applicable**
- Data deletion requests: data exists only on the device; uninstalling the app (or Settings → "Erase game data") removes it.
- Advertising ID: **Not used**. Content rating questionnaire (IARC): violence / gambling / purchases **No**.
- Target audience: 13+ or "All ages" (choosing 13+ avoids the Families policy requirements).
- App access: no restrictions (no login).

# App Store – App privacy
- "Data Not Collected" → every category **No**.
- No tracking (ATT): do **not** add NSUserTrackingUsageDescription to Info.plist.
- Export compliance: no non-standard encryption → ITSAppUsesNonExemptEncryption = NO (already in Info.plist).
- Age rating: 4+.
