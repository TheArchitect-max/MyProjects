# Evidence and dependency standard

## Classification
Record each item as FIRST_PARTY, RUNTIME_REQUIRED, RUNTIME_OPTIONAL, BUILD, TEST_VALIDATION, DEVELOPMENT_SERVICE, PUBLICATION_SERVICE, EXTERNAL_DATASET, EXTERNAL_MODEL, EXTERNAL_EXECUTABLE, VENDORED_COMPONENT, REFERENCE_ONLY, or UNKNOWN; multiple roles allowed with evidence. Record provider, component, version/revision, source URL, license identifier or UNKNOWN, scope, acquisition mode (bundled, installed separately, fetched on demand, hosted, reference only), commercial restrictions, distribution obligations, and evidence locator. Distinguish direct and transitive dependencies; distinguish declared, installed, and observed use. Historical or optional use is not current required runtime use.

## Evidence acquisition
Freeze repository identity, commit, tree and relevant release/environment. Inspect manifests, locks, imports, build scripts, notebooks, CI configuration, notices, vendored files, binaries, assets, model/dataset receipts, API/network calls, and deployment documentation. Record missing or unsupported locations. Verify licenses against authoritative upstream version-specific terms; retain dated evidence privately. Package manifests alone are not complete SBOMs; reference links alone are not dependencies. Record standard libraries and platform/toolchain requirements separately. No secrets, private URLs, raw source, proprietary paths or detailed vulnerability findings in public outputs.

## Required assessment fields
Repository ID and canonical asset ID (if assigned); source commit and release; environment; audit date; coverage; first-party scope; components and roles; direct/transitive relationships; external providers; model/data provenance; license and notice obligations; commercial/redistribution restrictions; runtime network/service requirements; offline test outcome; replaceability; unresolved issues; evidence references; reviewer and approval state.

## Evidence states
NOT_STARTED: no assessment. IN_PROGRESS: source review incomplete. HOLD: missing evidence, unsupported scope, rights uncertainty or blocked validation. FAIL: explicit criterion failed. PASS: stated gate satisfied for frozen scope only. STALE: source/environment change requires review. NOT_APPLICABLE requires a documented reason. UNKNOWN is never equivalent to NONE. A NONE finding requires bounded inspection and explicit justification. No blanket ownership, security, licensing or production assurance claims.

## SBOM and testing
Use SPDX or CycloneDX with exact versions and dependency graph, hashes where available, package identifiers and provenance; record generator and environment. Validate schema and compare against installed inventory. Do not install or execute untrusted packages automatically. No acquisition of restricted datasets/models without authorization and applicable terms. Offline/online tests must define workload, isolation, external calls and observed result; not tested means UNKNOWN. Keep development and publication services separate from operational execution.
