# J2 — standing editorial mandate and repeatable publication controls

Date: 11 December 2026. Base main: 758ee126d4c6cc4ffa1945953c670ef90d38ef5d. Owner granted standing conditional authorization for qualifying future Journal uploads. MANDATE.json is the authoritative policy; historical TA-J-0001 direct approval remains unchanged.

## Acceptance evidence
- Six policy/scope checks PASS: exact initial ten-file scope, preserved historical approval, active conditional mandate, policy consistency, public disclosure and Journal-only scope.
- Ten validator core checks PASS: actual repository data baseline accepted; nine intentionally invalid cases rejected (revoked mandate, duplicate issue/date, future date, missing approval, missing artwork, missing RSS item, missing sitemap route, missing category link, missing standing-mandate clearance record).
- The same validation function was serialized into journal/tools/validate.mjs. The validation core was executed with repository readback data; the Node CLI wrapper and a real second delegated issue have not yet been executed. No independent factual, browser, accessibility or full-site certification claimed.
- Existing article, artwork, registry, RSS and sitemap unchanged by this policy build. One issue already recorded for 11 December; next issue eligible on 12 December. No future-dated article.
- Public Journal and first article URLs returned inaccessible-tool errors in a fresh retrieval attempt; deployment remains unconfirmed, not proven down.

J2 controls implemented; phase remains open until the second consecutive quality-cleared daily release and verification. Scheduling is a separate ChatGPT task, not GitHub Actions or a website runtime. A scheduled run must fail closed if permissions, mandate or editorial gates are unavailable.

## Merge and scheduling

PR #71 merged at 4dac52266348ad4d6bab04d3b87d3e2fe4c022bc. Comparison against the accepted branch: zero changed files, zero commits behind. A daily ChatGPT editorial task was created and confirmed active, starting 12 December 2026 around 08:00 Europe/Amsterdam. The task is instructed to enforce the mandate and fail closed. Its first execution, scheduled-run GitHub write permissions, and live deployment have not yet been verified. This is an editorial scheduling mechanism, not a website runtime.
