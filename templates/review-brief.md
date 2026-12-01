# Review brief — <issue-id> round <n> (<spec | completion | re-review>)

## Review grade （分级依据，必填）
Grade: <single | dual> — basis: <one line citing the grading rule:
single is the default; dual only for data/backend-contract changes
(data migration, persistence structure, server contract, delete/merge
semantics), naming which criterion is hit. A dual grade with no basis,
or a missing grade section, is refused at submission.>

## Round cap （轮次）
Round <n> of cap <1 for spec reviews | 2 for completion reviews>. If
this is the cap round, state verbatim: if the verdict is reject, the
reviewer must attach a complete, directly executable fix plan to the
report. Past the cap there is no next round: the coordinator packages
status + gap list + the reviewer's fix plan for the owner's decision.

## What to review
One line: what, which range (<base>..<tip> for completion reviews).
The frozen snapshot is authoritative; cite its FREEZE.md hash.

## Materials (one judgement per line)
Format: `- <judgement> | basis: `file1`, `file2`` — every line must name
at least one file included in the review package.

- <judgement> | basis: `SPEC.md`, `CHECKLIST.md`

## Exclusions
Files intentionally not in the package, each with a reason. None = delete this section.
- `path` — <reason>

## Step zero (do not skip)
Check material completeness first. If anything needed is missing, write
MATERIALS-MISSING.md (missing what / which judgement needs it / where to
get it) and stop. Do not guess.

## Focus
<one or two lines: this change's real risk points>

Coordinator verification stance: the executor's verify-bundle summary
attached to RESULT is checked for tip consistency (summary tip == the
range under review) plus spot re-runs of the written-down key items
(red-line diff and build-log hashes) — not a default full re-run. A
missing or tip-mismatched bundle summary is itself a finding.

## Mandatory checks (a pass must address every one)
1. Scope: does the change stay inside the frozen spec/checklist, item by item?
2. Negative cases: for each behaviour item, is there a failing/edge case,
   and is it handled or explicitly out of scope?
3. Runnable verification: does every checklist `verify:` command actually
   run as written in this environment? Name any that cannot.
4. Evidence honesty: does the evidence match the claims (real outputs,
   this run, this code) — or is anything recycled, partial, or substituted?
5. Machine-check list: does the verify-bundle summary attached to
   RESULT bind to the final tip, with one machine-checked result per
   checklist item (PASS, or FAIL explained)? A missing or
   tip-mismatched bundle summary is itself a finding.
6. Evidence = machine artifacts: are RESULT's claims traceable to
   artifacts the bundle actually produced (verbatim raw logs, itemized
   lists, hash lists, bindings.json)? A count-only hand-written summary
   standing in for machine output is a finding. No hand-written
   evidence coverage table or originals package is required, and none
   is accepted as evidence.
A verdict of "pass" with zero findings is only valid if the report states,
per point above, what was checked and what was seen. A bare "looks good"
is not a review.

## Fixed clauses (standing — do not edit, delete, or soften)
F1. Evidence closure: only the verify-bundle machine-check list counts
   as evidence. Any claim in RESULT or the materials with no
   corresponding machine-check row is recorded as a gap only; it must
   not be cited as the basis for a blocker or a major finding.
F2. Drill claims: a drill/rehearsal claim in RESULT with no
   machine-check row (the verify-bundle `drills` check) is recorded as
   a gap only and does not block. A drill claim backed by a
   machine-check row is judged on that row's result.
F3. Family tags and anchors: every blocker/major finding must carry,
   in its heading line, a defect-family tag, a category tag, and a
   frozen-matrix anchor, in the form
   `### <id>｜<title> 族：<family> 分类：<category> 锚点：<row-id>`
   (e.g. `### B-1｜<title> 族：B-1 分类：代码缺陷 锚点：DL-04`).
   <category> is exactly one of 代码缺陷 / 规格文本 / 证据材料 /
   文档分类 / 演练证据 / 流程投递. The family names the defect family
   the finding belongs to; the same family keeps the same tag across
   rounds. The anchor is the frozen checklist/matrix row the finding
   is judged against. At conclusion lock: a finding with no anchor is
   downgraded to a gap (data-loss findings excepted — category
   代码缺陷 whose text states a data-loss risk); a new variant of a
   family already sealed in an earlier round is recorded as a gap
   only and does not block (convergence rule 1). A blocking finding
   whose category already has a landed gate is treated as a gate
   failure and alarmed to the owner (fix the gate, not the ticket).

## Report format
Verdict first (pass | conditional pass | reject). Then findings, one per
line: level / location / quote (verbatim) / evidence / counter-evidence /
suggestion. Read-only: do not modify code. The report file is the delivery;
a chat reply alone does not count.
