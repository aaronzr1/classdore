Classdore / YES endpoint benchmark, 2026-12-03

RESULTS
Mean of 10 per-query speedups: 6.93248x. Range: 3.10137x to 9.29942x.
Each speedup = mean YES full response time / mean Classdore full response time.
Ratio of overall means: 6.32493x. All 60 measured requests returned HTTP 200.
See summary.csv, then requests.csv. Full JSON logs and the response archive
are retained locally; the archive includes session cookies and is not published.

METHOD
10 queries, 3 rounds, 2 endpoints. Sequential requests; endpoint order alternates
by query and round. Fresh curl process per request (no connection or cookie reuse).
Curl --compressed, redirects followed, 15s connect timeout, 60s total timeout.
No retries, cache busting, or discarded measured outliers. Two successful econ
preflight requests were excluded; their bodies are included separately. A failed
sandbox DNS probe preceded them and is not a measured request. This is not a
controlled cold-cache test. Tests took place from 21:17:22 to 21:18:19 UTC.
Full transfer timing includes DNS, TCP, TLS, server wait, and response download;
excludes browser rendering and the UI debounce. TTFB and other curl timings are
also included in the local requests.jsonl. CSV timings are milliseconds; curl raw timings
are seconds. Downloaded bytes reflect compressed transfer; decoded bytes reflect
saved response size. No browser login/session cookies were supplied.

COMPARABILITY
YES sends HTML and paginates at 50 rows; Classdore sends JSON with more rows.
YES reported_total_results is parsed from totalRecords; where no paginator exists,
it is inferred from returned rows (zero confirmed by No classes found).
result_rows is the number of sections actually returned in this response.
Matching semantics differ; this is endpoint responsiveness, not equivalent
database work or search relevance. All nonempty responses used term code 1080.
Three trials per query are a quick snapshot, not a stable production SLA.

REPRODUCE
Python standard library only; no dependencies to install. Requires curl.
Run: python3 benchmark.py /path/to/NEW-empty-output-directory
Use a fresh directory: the JSONL log is append-only for crash recovery.
benchmark.py emits original timing summaries. Published requests.csv adds YES
total counts using the parsing rules above and includes SHA-256 body hashes,
exact URLs, timestamps, sample results, and request order. Every measured response
body and header is retained in the local archive, which is excluded from git.
