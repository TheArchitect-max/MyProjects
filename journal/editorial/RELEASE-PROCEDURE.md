# Daily editorial release procedure v1.0

Authority: TA-J-MANDATE-20261211-V1. The owner expressly granted standing conditional approval on 11 December 2026 for future Journal uploads meeting the house style and evidentiary standard. No repeated permission request is required for compliant issues. This is not a guarantee of quality or a claim that the owner personally reviewed each text. Historical direct approvals remain as recorded.

## 1. Start and scope
Read main, current issue registry, mandate, Style Bible, contract and roadmap. Check mandate status and local date (Europe/Amsterdam). If an issue already exists for today, do not release another. Do not predate or future-date public records. Preserve all prior articles, artwork, public catalogue content, interviews and financial information. If authority is revoked or a gate is unresolved, HOLD and report the specific reason, not a generic approval request.

## 2. Editorial work
Choose a non-duplicative subject; target 800–1,200 words with a clear thesis, argument, counterargument and appropriate limits. The next suggested issue is The Engineering of Independence (engineering-intelligence); the proposed fourteen-essay sequence remains a guide, not a promise or reservation of IDs. Where facts matter, consult primary/reliable sources, verify supported claims, record source title/URL/access date, cite claims within the essay. Separate examples from evidence. No invented autobiography, personal quotes, confidential IP or sensitive data. Create a relevant original local illustration with descriptive alt text, rights and provenance or justify text-only. Draft off the public repository.

## 3. Release record
For a future standing-mandate issue, use disclosure: "AI-assisted editorial essay, published under the author's standing editorial mandate." Set approval_ref to TA-J-MANDATE-20261211-V1, revision to R1 (or actual revision), and release_record to the repository-relative issue-specific JSON path. Record issue_id, revision, date, mandate_ref, gates (style, evidence, counterargument, confidentiality, rights, disclosure), decision, limitations and source basis. Each editorial gate must be true before commit; a human or independent review is not claimed. A new material revision requires a new dated record and technical review, not a fabricated fresh owner approval.

## 4. Build and validate
Use one branch based on current main. Assign next unused ID and actual local release date. Add article, optional local art, release record; update registry, latest, category, annual archive, RSS newest first, sitemap and status documents. Preserve all prior canonical routes. Preserve the existing shared music and read-aloud controls on the landing page and every issue page; include exactly one `<script src="/MyProjects/assets/audio-player.js?v=music4" defer></script>` before `</body>`. Do not add a separate audio engine or modify shared assets. Run the dependency-free validator from the repository root: node journal/tools/validate.mjs. Its structural checks do not certify truth, rights or accessibility. Also check source links, HTML semantics and browser rendering where available; record actual results. No GitHub Actions required.

## 5. Merge and verify
BUILD → TEST → FIX → VALIDATE → MERGE → VERIFY MAIN → UPDATE DOCUMENTS → NEXT BUILD. Create scoped PR and merge only after passing checks and confirming current base and expected head. Compare accepted branch against main, record merge SHA and verify the public URL separately. A failed deployment check must not be reported as live publication. Record correction history, not silent edits.

## 6. Cadence
One new issue per local day is the default. Do not fill missed days with fabricated dates. Daily scheduling is separate from editorial authorization and is not a GitHub-hosted runtime. If a scheduled task lacks write access or cannot complete validation, report HOLD and preserve the draft privately. No automatic bypass of editorial gates. Report issue ID, links, sources, tests, merge and actual deployment status to the owner.
