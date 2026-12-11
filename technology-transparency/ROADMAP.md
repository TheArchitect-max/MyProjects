# Master implementation roadmap

## Objective
Create a repository-specific, evidence-governed inventory of first-party scope, third-party software, data, models, external providers and operational dependencies, with defensible public summaries and confidential acquisition evidence. No claim of commercial clearance, production readiness or vendor independence without supporting evidence.

| Phase | Work packages | Deliverables | Exit gate |
|---|---|---|---|
| P0 — Foundation | WP0.1 scope; WP0.2 governance; WP0.3 intake and queue | Roadmap, standards, public intake, templates and ledger | Counts reconcile; no new private identities exposed; documents read back |
| P1 — Source baseline | WP1.1 enumerate; WP1.2 identity mapping; WP1.3 freeze default heads and tree hashes | Private source-linked register, per-asset commit and scope; publication infrastructure separately | All original 149 entries and subsequent inventory changes accounted for or explicitly blocked; no duplicate IDs; approved mapping confirmed |
| P2 — Dependency discovery | WP2.1 manifests and locks; WP2.2 imports, vendored code and executables; WP2.3 services, models, datasets and references | Evidence-backed direct dependency records and provenance | All source locations inspected or gap recorded; roles separated; no unverified negatives |
| P3 — Release SBOM | WP3.1 resolve environment; WP3.2 transitive graph; WP3.3 hashes and SBOM | Release-specific SPDX or CycloneDX output, package versions, environment and generation receipt | Reproducible scope, parsed schema, dependency graph reconciliation; missing releases HOLD |
| P4 — Rights and licensing | WP4.1 upstream terms; WP4.2 restrictions and obligations; WP4.3 redistribution and transfer review | Component license inventory, notices, attribution and unresolved rights register | Official upstream evidence retained; conflicts HOLD; legal clearance not self-certified |
| P5 — Operational dependency | WP5.1 runtime and network paths; WP5.2 offline validation; WP5.3 migration alternatives | Required versus optional service matrix, offline evidence, replacement assessment | Run bounded tests where possible; distinguish architecture intent from observed execution |
| P6 — Public register | WP6.1 approved summaries; WP6.2 website integration; WP6.3 regression and accessibility | English Technology & Transparency section, asset links, filters, aggregate counts | Public allowlist review; no confidential leakage; exact candidate site checks PASS; existing routes and offers preserved |
| P7 — Continuous assurance | WP7.1 drift detection; WP7.2 update on source change; WP7.3 periodic review | Dated history and source-change requalification | Stale records marked; no new dependency or release claim without review |

## Controlled execution batches
B01–B10: public asset identity order (15 entries each, final batch 11). B11: two public publication repositories and one restricted private slot in the original intake. Later inventory changes are recorded separately and assigned to an amended queue only after reconciliation. IDs are existing TA-IP identifiers, not newly assigned IDs. B01 is a pilot; P1/P2 findings refine the method before remaining batches. Each batch traverses P1–P5; downstream work can proceed only on accepted inputs. P6 may publish approved partial coverage explicitly, never represent it as full audit coverage. P7 begins after first published accepted records.

For every work package: BUILD → TEST → FIX → VALIDATE → MERGE → VERIFY MAIN → UPDATE DOCUMENTS → NEXT BUILD. No acceptance gate may be skipped. Record exact candidate commit, checks, evidence locations (confidential when necessary), PASS/FAIL/HOLD and post-merge verification. A changed head invalidates only claims affected by the change, after recorded review. Do not treat GitHub Actions or Pages as application runtime; no user database, sessions or payment processing on GitHub.
