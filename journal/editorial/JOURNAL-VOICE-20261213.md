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
