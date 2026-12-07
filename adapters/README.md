# Adapters

The core runs with zero external services. Each integration point is an
interface with a built-in default; replace it only when you need more.

## reviewer/ — who reviews
Default: `prompt-only` — a fresh context (sub-agent or a second session)
with the review brief, read-only, report file as delivery.
Alternatives: a second model/agent CLI, or an external review API.
Contract: input = review brief + frozen package; output = REPORT file
with verdict + findings (level/location/verbatim quote/evidence).

## tracker/ — where issues live
Default: `local` — one markdown file per issue under `issues/`.
Alternatives: GitHub Issues, Linear.
Contract: create issue, move status, close with a comment linking the
delivery report.

## executor/ — who writes code
Default: `single` — the current agent, in a git worktree.
Alternatives: an external agent CLI, or a multi-agent session manager.
Contract: input = brief + frozen package; output = commits + RESULT.md;
must restate and wait for go before writing code.
Session-manager executors: some agent TUIs never register a name with
the session manager, so the pane's agent name stays empty. Release
routing must not hard-stop on that: when the name is empty, synthesize
`<engine>-<slug>` and route delivery by engine prefix, exactly as for a
registered agent.
Delivery verification: when confirming a prompt actually landed in the
executor's input (e.g. by reading the pane screen), accept either
marker — the restatement file (`RESTATED`) or the release note
(`RELEASE-R`). A release prompt references the release note, not the
restatement, so checking for `RESTATED` alone false-rejects every
release.
