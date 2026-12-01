# Brief — <issue-id> <title>

Repo: <path>, worktree: <path>, branch: <name>, base: <commit>
Frozen spec/checklist: <pkg dir> (hashes in FREEZE.md). On conflict with
this brief, the frozen version wins and you stop and report.

## Restate first (before any code)
Write RESTATED.md: goal, files you will touch, files you will not touch,
how each checklist item will be verified, baseline numbers, open questions.
Then stop and wait for go.

## Goal
<one paragraph, close to the spec wording>

## Verified commands (coordinator fills this in)
Commands listed here were run once in this repo by the coordinator, or are
quoted from this repo's own docs (note the source). Anything not listed
here is a goal statement, not a ready-to-run command.
- `<command>` — source: <ran OK on YYYY-MM-DD / docs section>

## File map
- Relevant: <path — one-line role>
- Reference pattern: <file/function, or "none">
- Do not copy: <file/shape, or "none">

## Acceptance slice
<checklist items for this issue, copied verbatim>

## Boundaries
No push, no merge to main, no production/data changes, no secrets in
logs/commits/reports. If a command fails because of the environment and
you cannot fix it in 10 minutes, stop and report the exact command and
error instead of inventing a workaround.

## Done means
Local commits; RESULT.md with per-item verdicts, evidence, commit list,
and baseline comparison (baseline N + added M = expected N+M).

The completion evidence is the **verify-bundle machine-check list** (next
paragraph): one machine-checked result per checklist item, bound to the
final tip. There is no hand-written evidence coverage table and no
evidence originals package — the bundle's itemized output is the
evidence, and the checklist item IDs remain the single vocabulary that
RESULT, any acceptance journeys, and the review all cite.

Before signalling done, also run the coordinator's mechanical
verification bundle yourself: `verify-bundle.py` with this job's config
(closed set, protected paths, build/test commands, evidence anchors —
the config ships with the brief or is named in it). Every item must be
PASS; attach the script's summary output (bound to the final tip) to
RESULT.md. A done signal without the bundle output, or with any FAIL
left unexplained, is not a done signal.

Every claim in RESULT must trace to an artifact that verify-bundle (or
an equally scripted generator) actually produced in the evidence
directory: verbatim raw logs, itemized match lists, hash lists, and the
bundle's `bindings.json`. Hand-written summary numbers are not
evidence — a claim that cannot be traced to a produced artifact file
does not go in RESULT.

Receipt/result classification tables in RESULT (any table that says
what each server receipt, status code, or outcome kind counts as —
e.g. whether an idempotent missing-row DELETE counts as a successful
deletion) must be machine-generated, never written by hand: run
verify-bundle with the job's `receipt_classification` config (or
`result-classify.py` directly against the shipped code) and paste the
generated table into RESULT verbatim. The generated table is the only
valid classification; a hand-written or hand-edited classification
table is invalid — the completion review books it as a gap, not as
evidence, and the bundle's `receipt_classification_table` check FAILs
the run.

Keep all evidence files in one directory (e.g. `.handoff/evidence/`):
the coordinator pulls evidence in a single tar batch over one
connection — per-file scp loops are a banned pattern, and scattered
evidence cannot be batched.
