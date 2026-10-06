# BF-05 Crossref lifecycle and failure acceptance

Implemented and checked 2026-10-01 for the existing anonymous metadata adapter. Broad BF-05 remains open for additional integrations and portability scope.

Publication dates now reject impossible calendar values while retaining legitimate year-only, year/month and missing dates without inventing precision. Blank titles and malformed publication objects are rejected. The existing fixed-host, 15-second and 64-KiB transport limits remain unchanged.

Eight new automated tests cover:

- Disconnect/reconnect invalidation of queued searches, prior results and unsaved reports, with an unchanged independent Wikipedia connection.
- Disconnect during a response withholding sources; no replay after reconnect.
- Injected HTTP 429/503/302, oversized bodies, wrong content type and invalid JSON. Each transport attempt targets only api.crossref.org, without redirects or fallback.
- Injected timeout and malformed metadata producing failed/unknown receipts, no report and no automatic replay.
- Calendar validation, missing/partial dates, and disconnect availability after Stop while re-enable remains blocked.

These fault tests use injected transport conditions; they do not establish real-provider outage behavior or a measured slow-network deadline on this PC. The complete regression result is recorded in `docs/implementation/BF-crossref-tests.txt` and `project_status.json`.

## Live evidence

`tools/qualify_crossref_lifecycle.py` made two real anonymous queries for `solar energy` through the running localhost API. It verified pending search and report denial after disconnect, then checked that reconnect did not revive either. A fresh explicitly prepared search retrieved three bibliographic records and produced verified file `literature-discovery-v1-315c9cf5.txt`. Its independently matched SHA-256 is `5e4791655a7c1a54033c9a76ee701194df260f9de6c6942e39bbeeb865f99684`.

Wikipedia connection state was unchanged; Crossref's enabled setting was restored to its initial value. Saved reports were preserved. Connection epochs intentionally changed, so old unsaved Crossref work stays invalid. Exact run IDs and results are in `evidence/BF-crossref-live.json`. No browser controls changed in this increment, and no new browser interaction test was performed.

Supported scope is still public metadata discovery only: no paper reading, independent corroboration, account access or provider writes. This closes the named disconnect/reconnect checks and adds explicit failure-path evidence; it does not claim all provider failures, network conditions or broad BF-05 capability are qualified.
