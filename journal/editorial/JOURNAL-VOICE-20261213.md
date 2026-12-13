# Shared interview answer voice for Journal — 13 December 2026

Journal landing and article pages use the interview dialogue engine's single Harm narrator mode. The shared male-hinted voice preference is stored locally in the visitor's browser, not sent to a server. Selecting a male-hinted answer voice in an interview or a journal voice updates that preference; unavailable or incompatible preferences fall back only to a compatible male-hinted voice. No identifiable male voice: no journal speech, with a visible status. Browser/provider naming is heuristic, not verified gender or a recording of the author. Existing interview two-role mode and general portfolio narration retained. Music, pause/resume, speed, stop, highlighting and retry use the existing playback engine. No audio files or external service added.

## Candidate validation
- PASS: default interview roles
- PASS: journal same default answer
- PASS: manual shared selection
- PASS: female preference rejected
- PASS: unknown preference rejected
- PASS: no male fail closed
- PASS: empty fail closed
- PASS: single male available
- PASS: foreign excluded
- PASS: only male options
- PASS: existing single interview fallback
- PASS: long split exact
- PASS: journal text ordered, no repetitions lost
- PASS: journal only Harm role
- PASS: core fail closed
- PASS: loader cache revisions

Executed exact candidate script syntax and deterministic checks in isolated JavaScript; added Node regression fixture. No full Chromium DOM, existing Playwright suite, native speech/audio or deployment check executed in this session. No live claim. Existing journal markup and audio loader URL contract unchanged; browser cache revalidation may be needed.

## Additional verification

- 10/10 mocked DOM/control-flow checks passed against the committed candidate: two interview roles, selected answer voice, single journal voice control, cross-page shared preference in both directions, retry same sentence without skipping, all journal chunks same voice, no synthesis without male-hinted voice.
- 26/26 total isolated checks; the mock DOM is not Chromium or a native speech engine.
- PR #84 merged with expected head `56fd74fd6a26d8ff479c8c5acec9c688e99158c6` at `768e632803ef599cc21a58502faffbd90e9f669a`; all six candidate blobs verified on main. Existing interview and journal HTML and music files unchanged.
- Live deployment and genuine audible voice verification remain unverified.
