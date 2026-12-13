# Exact shared synthetic George voice — 13 December 2026

The label synthetic identifies browser-generated speech, not a voice model. Interview answers default to the exact same George resolver as journal narration. The selected George voiceURI, name and language are retained locally on actual speech start or explicit George selection. Both modes use the same utterance creation and native speech path, pitch 1, volume 1 and shared rate. A pinned George identity unavailable on a journal page does not trigger a replacement. Manual non-George interview choices remain available but never override George on journals. No actual provider audio, voice cloning or MP3 generation. Different devices/providers may not expose identical voice identities.

All 3 article pages and journal landing cache-busted; future publication contract and validator updated. Existing interview HTML and music unchanged. 24/24 exact regression assertions passed using isolated JavaScript with module adapter; no native browser/audio or live deployment verification.

## Merge verification

- Full three-issue structural validator: PASS, zero failures.
- PR #86 merged with expected head `761a25e0374efd270c99e628e3411f4cf503fa8e` at `d8452d7fd575f0a432b0d3f7276f61b319e857dd`.
- Voice implementation blob and all four journal loader references verified on main.
- Actual acoustic comparison, browser voice identity on the owner's device and public deployment remain unverified.
