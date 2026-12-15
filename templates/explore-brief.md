# Exploration brief — <slug>

Channel: exploration (direction undecided; output is decision material, not mergeable code)
Restatement: not required

You are the COORDINATOR. Do not build the options yourself.
Spawn exactly <N> workers IN PARALLEL using your native subagent mechanism
(agy: built-in /swarm · Claude Code: Agent tool, one message ·
pi: pi-subagents workflow "parallel", agent name "worker").

## Goal
<one paragraph: what decision this exploration must enable>

## Options (one worker each, file ownership mutually exclusive)
- worker "<name-a>": explore/<name-a>.<ext> + explore/RESULT-<name-a>.md — <option A>
- worker "<name-b>": explore/<name-b>.<ext> + explore/RESULT-<name-b>.md — <option B>
- worker "<name-c>": explore/<name-c>.<ext> + explore/RESULT-<name-c>.md — <option C>

Each RESULT-<name>.md: <= 3 lines — intent, one strength, one weakness.

## Coordinator duties
1. Record start time and memory check in explore/LOG.md before spawning.
2. Spawn all workers in parallel. If the mechanism is unavailable or fails,
   record the exact error in LOG.md and say so honestly in RESULT.md —
   do not silently fall back to sequential work.
3. Wait for all workers. Do not edit worker files.
4. Write explore/EXPLORE.md: ranking by impact vs. cost to productionize,
   recommendation, and three sections: "Decisions made for the owner" /
   "Confirm or strike" / "Not specified yet".
5. Append end time and spawn method to explore/LOG.md.
6. Write RESULT.md at repo root: start/end, spawn method, whether truly
   parallel, files produced, errors verbatim. Then stop.

## Hard limits
- Only write inside explore/ and RESULT.md. No commits, no push, no merge.
- Isolated worktree only; never touch production, the owner's open
  editor/browser, focus, or screen. Verification offscreen only.
- No package installs, no dev servers, no builds/tests unless stated here.
- Memory gate: check available RAM first; below the agreed floor, write a
  blocked note in RESULT.md and stop.
- Timebox <minutes>. A worker stalled > 10 minutes: note it, finish with
  what exists.
