# Interview dialogue playback — 2026-12-10

Owner instruction: use the existing website's browser speech function with distinct question and answer voices, without pre-rendering MP3s. No change to owner-authored interview HTML or transcript JSON; no private IAPE source, model assets, audio or data are published. Static client-side presentation only; no hosted application, accounts, payment or database.

## Implementation

- `assets/interview-dialogue.js`: detects interview chapter/exchange markup within the main element; reads all questions and answer paragraphs in order, preserving repetitions and normalized text. Chapter labels and unrelated page prose are not spoken in interview mode.
- Prefer an English female-named voice for questions and male-named voice for answers, when available. Choose distinct language-compatible voices, prefer higher-quality named variants and provide an explicit two-role Voices selector. Browser voice names are heuristics, not verified gender. If only one compatible voice or no enumerated voice is available, show the limitation and fall back to single/default narration; no false claim of two voices. Voice choice fixed during playback. Synthetic audio disclosure in Voices controls.
- `assets/male-voice.js`: expose explicit native speaking path for dialogue roles; keep ordinary male-preference override unchanged. `assets/audio-core.js`: install dialogue only on pages with interview chapters and loaded dependencies; otherwise retain normal read-aloud behavior. Existing music controls and ducking retained. `assets/audio-player.js`: versioned dependent scripts; ordinary browser cache revalidation may be needed for loader.
- User click starts playback. Pause/resume, stop, speed adjustment (next sentence), active-text highlighting and safe retry of failed speech sentence. No automatic interview refresh or production. No silent skipping on speech error in dialogue mode. Voice selection and actual synthesis depend on browser/OS/provider; no fixed acoustic or mastering guarantee. Some browser voices may be remote services.
- Future owner-authored interviews using the same structure automatically use the same dialogue UI when a visitor presses play.

## Validation

Chromium headless, mocked Web Speech engine, 24/24 control and DOM checks passed in tests/test_dialogue.py. Synthetic markup uses both real chapter/pair count structures. Exact actual website source checked separately via connector: OME 7 chapters, 17 pairs, 34 turns, 114 answer paragraphs; FusionLunar 13 chapters, 47 pairs, 94 turns, 355 answer paragraphs. Both full source markup grammars pass; source blobs remain unchanged. Actual browser-provided voice sound, provider availability and live site playback not yet owner-tested. This is not a qualification of identical speech across platforms or a replacement for independently mastered IAPE audio. No new MP3 rendered. The private approved OME IAPE artifact remains untouched; FusionLunar MP3 production is not required for this website change.

## Integrated browser validation

11/11 additional Chromium integration checks PASS (`tests/test_dialogue_integration.py`), 35/35 total. Actual candidate JavaScript files were reproduced byte-for-byte and verified against Git blob hashes; all four scripts passed `node --check`. Chromium 144.0.7559.96 headless on Linux. Browser DOM and actual complete versioned loader, voice policy, core and dialogue code exercised with simulated script transport and speech engine because network/file navigation is prohibited in the test runtime. The ordinary read-aloud controls and male preference remain intact; dialogue question voice bypasses that preference; answer voice switches; repeated answer remains; manual start, music controls, mobile voice selector and no uncaught browser errors verified. This is not live-site deployment or genuine acoustic validation.

Reproduction: install Python Playwright and Chromium (the test expects `/usr/bin/chromium`); run `python tests/test_dialogue.py` and `python tests/test_dialogue_integration.py`. No new runtime or CI workflow required.

## Merge and main verification

PR #51 merged at `2bae67d30cf00f8b1a625fb96dea45e1597aea41`. All six tested source/test blobs verified on main; all pre-existing interview files (including both HTML pages and transcripts) retained byte-identically; no files removed and no audio assets changed. 35/35 local checks passed with simulated speech and script transport. Public deployment and actual device listening are separate from repository verification. No IAPE repository or approved OME audio changes.
