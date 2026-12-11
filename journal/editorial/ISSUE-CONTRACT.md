# Public issue contract — v1.0

The registry at ../data/issues.json is the authoritative list of published issues. Unapproved issues are not records. ID format TA-J-0001 (four or more digits); IDs are unique, immutable and never recycled. Canonical route: /MyProjects/journal/articles/YYYY/MM/DD/slug/. All dates are ISO 8601 local dates (Europe/Amsterdam). Use actual publication date; revised date may be null.

Required record fields: id, slug, title, deck, published, revised (nullable), category (one registered slug), author, url, disclosure, approval_ref (non-sensitive reference to actual owner approval), sources (array of public citation objects with title, url and accessed date), artwork (null or object with path, alt, credit, rights and illustrative flag). Never expose private evidence paths. Empty sources are permitted only for essays without externally verifiable material claims.

Every issue page has one H1, title/deck, issue ID, byline, date, category, disclosure, article body, public citations where required, optional rights-cleared artwork and a journal return link. Add correction notes and updated date when material changes occur. Do not silently rewrite history.

The landing page lists approved issues newest first; archive and category sections link to the same canonical URLs. RSS uses immutable GUIDs and actual publication dates. Site sitemap includes only canonical live routes. A published entry must be present in all four views; an unpublished one in none.

Acceptance: full-text owner approval; factual review; confidentiality and rights clearance; accessible static rendering; unique IDs/routes; registry/index/RSS/sitemap parity; readback and deployment checks. Failure = HOLD. Record actual full-text approvals in [APPROVALS.json](APPROVALS.json); approval is immutable per issue revision and is not inferred for future texts.
