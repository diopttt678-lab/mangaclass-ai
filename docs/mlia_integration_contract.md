# MLIA SVT integration contract

## Availability audit

During initial preparation, `diopttt678-lab/mliabot_svt_lycee` was not accessible
with the available GitHub credentials (HTTP 404; GitHub API repository resolution
failed). This means:

- no live MLIA API endpoint was verified;
- no MLIA RAG request or response schema was inspected;
- no live integration is enabled;
- no MLIA database identifier or internal credential is represented here.

If MLIA repository/API access is granted later, this document must be updated from
observed read-only evidence.

## Required MLIA boundary

The MLIA integration must be exposed through an API owned by MLIA. MangaClass AI
must not connect directly to MLIA's internal database.

The adapter configuration is:

- `MLIA_SVT_API_BASE_URL`
- `MLIA_SVT_RAG_SEARCH_PATH`
- `MLIA_SVT_API_KEY`
- `MLIA_SVT_API_TIMEOUT_SECONDS`

Both base URL and search path are required for activation. The search path should
be the MLIA service's documented RAG search route.

## Proposed neutral contract

MangaClass AI requests:

```json
{"query": "text", "limit": 5}
```

MLIA should return JSON containing a collection of passages. MangaClass AI can
support equivalent response shapes only after the real contract is documented.
The adapter's current implementation deliberately does not assume undocumented
live routes or schemas.

## Provenance

Every returned result should include, when permitted:

- source identifier;
- document title;
- passage/excerpt;
- page or locator, if available;
- source-system identifier (`mlia_svt`);
- usage permission/license metadata.

MangaClass AI must retain these references alongside generated content. No
credentials or internal database details belong in MangaClass AI.
