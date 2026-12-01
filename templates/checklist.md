# Checklist — <title>
mode: split

Item IDs in this checklist are the single vocabulary for the whole job:
the executor's RESULT evidence coverage table, any acceptance journeys,
and the completion review all cite these IDs, never a parallel naming.

## Evidence declarations (machine-readable; checked at spec review)

Every item declares the evidence artifacts its verification must produce,
in an `evidence-spec` block. The submission gate verifies the *files*,
not just the coverage table: a declared artifact that is missing,
truncated, or whose record count disagrees with the count RESULT claims
is refused at submission. Types:

- `raw-log` — a command's full stdout/stderr, verbatim; no excerpts,
  no tail-only cuts.
- `match-list` — an itemized list, one record per checked unit; count-only
  summaries are not a match list. `count` is the expected record count,
  or the word `claim` to bind it to the count RESULT states.
- `screenshot` — a screenshot file at the declared path.
- `hash-list` — sha256 lines (`<64-hex>  <path>`), one per artifact.
- `report` — a structured report file (e.g. a verify-bundle
  `bindings.json`).

`file` is the artifact path relative to the package evidence dir;
`<ID>` expands to the item ID. Every log must carry its run ID / tree
SHA in its text, or be bound by a bindings file that names it together
with that run ID / SHA.

## C1 <item title>
type: code
verify: <exact command, or concrete manual procedure>
evidence: <repo-relative path to test/evidence file>
evidence-spec:
  - type: raw-log
    file: evidence/<ID>-verify.log

## C2 <item title>
type: ui
verify: <open which page, do what, observe what>
evidence: <repo-relative path>
evidence-spec:
  - type: screenshot
    file: evidence/<ID>-after.png
