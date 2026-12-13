# Fixed George narrator — 13 December 2026

Owner instruction: George is the narrator on every respective journal article. Supersedes shared selectable narrator policy of JOURNAL-VOICE-20261213.md for journal only. The existing interview voice pair and preferences remain unchanged. The English browser voice with display name George (including provider-qualified names) is selected exclusively, preferring en-GB; no alternative narrator or default voice is permitted. If unavailable, playback does not start. If George disappears during playback, hold the sentence and retry after George returns. Journal voice selection is fixed and cannot alter interview choices. Existing music and controls remain.

Cache-busted loader on journal landing and all 3 existing article pages; future article procedure and structural validator use the same version. No article prose or interview HTML changed.

Validation: 14/14 exact regression assertions executed in isolated JavaScript with module adapter. Script syntax passed. No native speech, browser audio or deployment verification performed. Browser must provide George; provider-specific variants may sound different. No server, audio asset or payment changes.

## Merge verification

- PASS: complete three-issue structural validator on candidate; zero failures.
- PR #85 merged with expected head `1a74c1b292598c90e49cf0968c98e7745d6c705f` at `87b729743ac0770cccda2034be8eeeee72251293`.
- PASS: George voice implementation blob identical on main; all four journal pages reference the new loader.
- Live deployment and audible George playback not verified.
