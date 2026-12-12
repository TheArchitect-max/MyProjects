# Roadmap and daily operations — v1.1

| Phase | Deliverable | Exit gate |
|---|---|---|
| J0 | Public foundation, identity, disciplines, editorial rules | Navigation and empty state correct; no confidential material |
| J1 | First complete issue, original artwork or justified text-only choice | Owner approves full text; evidence, rights and confidentiality checks pass |
| J2 | Daily workflow and archive | Two consecutive approved releases with unique IDs, correct dates, RSS and sitemap |
| J3 | Discovery and accessibility | Archive by year and category, keyboard/mobile checks, link and feed regression |
| J4 | Long-term editorial library | Periodic thematic review, correction register and export-ready annual collections |

J0 static foundation accepted. J1 first issue approved and prepared for release; deployment verification separate. J2 daily publication controls are being implemented. J3–J4 remain planned. No unconditional publication: execute only under the active standing mandate and passing release gates.

## Daily procedure (Europe/Amsterdam)
1. Select one substantive topic from approved public material, observations or an editorial conversation; keep source notes privately.
2. Frame thesis, counterargument and evidence needs. Research material claims; mark limitations.
3. Draft the English article; select or create public-safe illustration; record rights.
4. Perform editorial, factual, source, confidentiality and accessibility review.
5. Check the standing conditional mandate (MANDATE.json) and record issue-specific editorial clearance. Do not request repeated approval when all conditions pass. HOLD on any unresolved gate, revoked mandate or scope exception.
6. Assign the next unused immutable issue identifier at publication; use actual publication date. Update article page, index/archive, registry, RSS and sitemap together. No backdating or synthetic approvals.
7. BUILD → TEST → FIX → VALIDATE → MERGE → VERIFY MAIN → UPDATE DOCUMENTS → NEXT BUILD. Confirm deployed page separately from Git state. Record corrections and release outcome.

## Editorial disciplines
- Beyond Assumptions — Question inherited premises and definitions.
- Engineering Intelligence — Software architecture, engineering and technological reasoning.
- The Scientific Frontier — Research questions, evidence and falsifiable hypotheses.
- The Human Condition — Human behaviour, institutions and philosophy.
- Inside the Architecture — Public-safe reflections on engineering and development.
- Unexplored Possibilities — Alternative concepts and disciplined speculation.
- The Architect's Reflection — Independent intellectual reflection.

Disciplines are independent of weekdays. Select the most appropriate discipline for the article; never label a discipline with a fixed weekday. Display the actual weekday derived from the recorded publication date, using Europe/Amsterdam, on the latest issue and archive. Inaugural issue TA-J-0001: The Architecture of Unasked Questions; full-text R1 approval recorded. Future issue numbers are assigned only after mandate and quality clearance. Do not publish a second issue on an already occupied local date; resume on the next calendar date. Keep the calendar and drafts private; do not use a public branch as a private workspace.

## Technical boundaries
Static public HTML, local CSS and JSON/RSS; no application server, GitHub Actions runtime, database, users, sessions, payment handling or external API. Existing public catalogue hosting is retained for static publishing only. No hosted GitHub workflow or application runtime. An external ChatGPT editorial task may initiate a daily editorial session; it does not serve the website. Its execution and permissions are verified separately. Archive/category sections start on the landing page and can split into stable year/category routes when volume warrants.

## Validation
Before release: check IDs and dates, exact registry/index/feed/sitemap parity, canonical and internal links, semantic landmarks, heading order, alt text and responsive keyboard navigation. Compare changed files to scope; retain existing catalogue, interviews, prices and other routes. Document actual test results, never imply browser or deployment checks that were not run.
