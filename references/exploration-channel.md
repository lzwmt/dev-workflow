# Exploration channel (direction not decided yet)

The main flow assumes the direction is settled and only the specification
remains. The exploration channel covers the opposite case: **you need to see
options before you can decide, instead of deciding before you build.**

It sits before the hard gates, alongside the bug-fix entry and the
micro-change channel. It is not a shortcut around spec review.

## Admission

- Direction undecided, and the work splits into **>= 3 independent
  options/prototypes** (three gameplay prototypes, three video formats,
  three homepage styles), or parallel multi-angle scouting of one question.
- Not admitted: work with a settled specification (main flow), data or
  backend-contract changes, bug fixes (bug-fix entry), small additive
  changes (micro-change channel).

## Protocol (agent-agnostic)

The protocol is deliberately decoupled from any one agent product. Any
coordinator that can spawn parallel subagents can run it; swapping the
coordinator does not change the rules.

- **Brief**: one file stating the goal, the option list (one option per
  worker, file ownership mutually exclusive), timebox, quota ceiling,
  isolation clauses, deliverables, and hard limits. Template:
  `templates/explore-brief.md`.
- **File board**: everything lands in `explore/` inside an isolated
  worktree — one artefact per option plus `RESULT-<name>.md` (<= 3 lines:
  intent / strength / weakness), a coordinator-written `EXPLORE.md` and
  `LOG.md` (start/end time, spawn method, verbatim errors), and `RESULT.md`
  at the root as the completion signal.
- **EXPLORE.md fixed structure**: ranking by impact vs. cost to
  productionize, a recommendation, and three marker sections —
  *Decisions made for the owner* / *Confirm or strike* /
  *Not specified yet*. For idea-style exploration, rank by clip/viral
  potential and cost instead.
- **Caps**: <= 4 workers + 1 verifier (verifier checks and reports, never
  fixes; roughly one verifier per 2–4 workers). One worker per
  file/option — two workers editing the same file is a design error.
- **Isolation clauses (mandatory in the brief)**: isolated worktree/branch;
  never touch production, the owner's open editor/browser, focus, or
  screen; verification runs offscreen with screenshots as evidence, and if
  offscreen cannot be guaranteed, do not run it; no package installs or dev
  servers unless the brief explicitly allows them; memory gate before
  starting (stop and report if available RAM is too low).
- **Cost gate**: before starting, the coordinator reports the expected
  quota and timebox and waits for the owner's go-ahead. Workers usually
  inherit the coordinator's model, so pick the tier for the workers, not
  for the coordinator.

## Adapters (measured 2026-12-15, same task: three homepage styles)

| Coordinator | Spawn mechanism | Wall clock | Notes |
|---|---|---|---|
| Antigravity CLI (agy) | Built-in `/swarm`; add all workers in one turn, collaborate via the board | 97 s | Smoothest startup; workers default to the coordinator's model; labelled quota-heavy (monitor/narrator are two extra resident workers) |
| Claude Code | Agent tool, 3 `general-purpose` subagents in one message | 77 s | New-folder trust dialog can block the first dispatch — check the pane screen before sending |
| pi | pi-subagents `subagent` tool, `workflow: "parallel"`, agent name must be `worker` | 5 m 49 s | Workers default to high thinking regardless of the coordinator's tier — constrain worker tier in the brief; an auth-picker dialog can block the first dispatch |

All three produced identical artefact structure and, independently, the same
ranking and recommendation — the protocol is portable, and the output is
usable directly as decision material. Speed differences came from model and
thinking tier, not from the protocol.

Fallback with no native subagents: open parallel panes/worktrees with your
normal dispatch tooling, one option per pane, and let the coordinator write
`EXPLORE.md` from the `RESULT-<name>.md` files.

## Exit

- Exploration output is decision material only: **no merge, no push, no
  deploy**. Unchosen branches are archived, not left as half-finished work.
- Once the owner picks a direction, carry `EXPLORE.md` back into the main
  flow at grill -> spec. Production implementation is redone under spec, or
  extracted code still passes completion review and the scripted merge.
  Exploration code never goes straight to main.
- Score the ticket like any other; for the first runs, record quota,
  duration, and usefulness before adjusting the caps.
