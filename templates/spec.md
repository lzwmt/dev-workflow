# Spec — <title>

## Goal (one paragraph, plain language)

## User impact
Who uses this, in what situation, and what feels different afterwards?

## Scope
- In:
- Out (explicitly not doing):

## Design
Key decisions and why. Name files/modules by path.

## Acceptance matrix

One row per criterion. Every criterion is falsifiable, carries a
**counterexample** (a deliberately wrong variant) and the assertion that
the variant fails the criterion — the implementation's test suite must
actually run the counterexamples and assert their failure. The evidence
list is frozen together with this spec in `EVIDENCE.md` (same directory):
one row per criterion ID, kind one of file / command output / baseline
hash / counterexample run, plus where the artifact will live. Review
only certifies artifacts on that frozen list.

| Item | Criterion | Counterexample | Counterexample assertion | Evidence |
|---|---|---|---|---|
| AB-01 | <observable, falsifiable statement> | <deliberately wrong variant, distinguishable from the criterion> | Running the criterion against the variant must fail | EVIDENCE.md AB-01 |

## Risks & rollback
What can break, and how to roll back.

## Open questions
Anything the owner must decide before approval.
