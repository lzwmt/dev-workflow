# Watching: completion signals that arrive in seconds and don't get lost

With several agents running in parallel, the coordinator's worst failure
isn't a slow executor — it's an executor that already finished while
nobody received the signal. This watching design separates *detection*
from *verification* and uses four rules to keep signals fast and lossless.

## 1. Snapshot manifest: flash report first, verify after

A local daemon on the execution machine writes a state manifest every
~2 seconds: task status, result-file path and landing time, latest
commit, whether the worktree is clean. The coordinator side reads and
diffs the manifest every 5–10 seconds.

The manifest carries snapshot fields, so on wake-up the coordinator
sends a one-line flash report first (who finished, which commit, where
the result is), then does the full verification at leisure. Detection
takes seconds; the flash report never waits for verification.

## 2. Level-triggered, not edge-triggered

The watcher judges the state itself — "is it finished / blocked right
now" — not the instant it changed. A task first seen already finished
is reported just the same; the signal doesn't need to be caught at the
exact moment of transition.

## 3. Event ledger with acknowledgement

Events like completion and blocked are written to a ledger first and
cleared only when the coordinator acknowledges pickup (ack).
Unacknowledged events repeat on an interval — dense at first, then a
long tail — until someone takes over. No single notification decides
the outcome.

## 4. Blindness alarms by duration

When the manifest can't be read, alarm on *how long* it has been
unreadable: report at 2 minutes, re-report every 30 minutes while
blind. The threshold is duration, not failure count, so a broken
channel surfaces quickly instead of after failures accumulate.

## Measured

A probe task was detected finished 12 seconds after registration, with
complete flash-report fields; after acknowledgement the ledger recorded
both detection and closure, and the probe was cleaned up.
