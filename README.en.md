[中文](README.md) | [English](README.en.md)

# dev-workflow

A gated development workflow for AI coding agents: no skipped steps, no
self-review, verifiable delivery.

Tell your agent "use dev-workflow to do X" and it follows fixed gates:
spec first, spec reviewed by a different context, your approval, freeze,
restate-and-go before any code, an independent completion review,
per-item acceptance, and a merge only with your approval. You decide at
exactly two points: approving the spec, and approving the merge.

## What you get

- **7 hard gates**: spec review, owner spec approval, freeze,
  restate-and-go, completion review, acceptance, owner merge approval
- **Hard round caps, capped exceptions**: spec review 1 round, completion
  review 2 rounds; owner-granted exception rounds at most 2 per ticket
  across both phases — beyond that: cut-scope merge, close unmerged, or park
- **Bound, guaranteed review delivery**: a report counts only when
  machine-bound to its dispatch (slug / freeze hash / issue id / tip
  hash); the dispatch guard watches until the report lands, unsticking
  or re-dispatching a stalled reviewer automatically
- **Counterexample-tested criteria**: every acceptance criterion ships a
  deliberately wrong variant that must fail it, and the evidence list is
  frozen with the spec — both enforced by the checklist lint
- **Three lanes**: full flow for features, a 5-step lane for delivered
  bugs (triage, assess, fix, test, retro), a micro lane for small safe changes
- **Templates included**: spec, acceptance checklist, brief, decision
  page, review brief, delivery report
- **Zero-dependency core**: two small scripts only keep score — a freeze
  hash so specs cannot be silently edited, and a checklist lint so
  checklists cannot be empty theatre
- **Agent-agnostic**: works with any agent that can read a SKILL.md
- **Completion signals don't rely on luck**: level-triggered watching,
  an event ledger pending acknowledgement, and snapshot flash reports —
  a finished executor is noticed within seconds, and unclaimed events
  keep reminding until picked up (see
  [references/watching.en.md](references/watching.en.md))
- **Coordinator direct signalling**: dispatch records the coordinator's
  coordinates; restate/done/report-landed signals are dual-delivered to
  the coordinator itself, never relayed through a third party, and a
  failed delivery alarms instead of vanishing
- **Review runner choice**: visible pane or headless, same review
  contract; completion means the report file landed. The review model
  defaults to the tool's own default and can be named per round, with
  switches recorded; verification commands always run under a timeout
- **Scripts ship with the skill**: dispatch/review/merge scripts resolve
  paths relative to themselves and sync byte-identically; merge has a
  generic mode for any repository, and a local mode when the coordinator
  already runs on the target machine instead of SSH-hopping to itself
- **Restatement anchor appendix**: dispatch generates an anchor appendix
  from the brief with the check script and ships it with the brief; the
  restatement carries it verbatim while the body covers only divergences
  — the words the machine check looks for are visible up front
- **Optional adapters**: reviewer / tracker / executor are interfaces;
  add dual review, GitHub Issues, Linear, or multi-agent execution later

## Install

```bash
git clone https://github.com/lzwmt/dev-workflow ~/.claude/skills/dev-workflow
```

Copy `config.example.yaml` to `config.yaml` in your project. Defaults
(single agent, local markdown tracker, fresh-context review) work as-is.

Two entry commands (thin entry skills under `skills/`): `dev-new` for new work (full mainline), `dev-bug` for bug fixes (five-step bug-fix track).

## Example

See [examples/mini-project/](examples/mini-project/) for one small
feature carried from spec to merge.

## License

MIT
