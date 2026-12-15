# Optional gates (not in the core)

Enable per project when the risk justifies it:

- **Dual review** — two independent reviewers for large or security
  changes; simple changes get one. Grade the change and state the basis
  when dispatching the review.
- **Lens pass** — after the main review passes, a different reviewer
  narrowly scans the same frozen snapshot for: dead tests, stale text,
  leftovers, contract-shape drift, small errors. New findings only.
- **Coverage gate** — report total coverage and changed-line coverage;
  ratchet only (never decrease) once a baseline exists.
- **Product test bench + golden-path probe** — for products with a
  production environment: an in-repo E2E bench the executor must run
  every change, and the same runner pointed at production after every
  deploy. A failed probe means the deploy is not done.
- **Acceptance cap** — max 3 full acceptance re-runs; afterwards only
  unrelated pre-existing items may be batch-disposed with written
  reasons; a real defect in this change stops and goes to the owner.
- **Watching** — completion/blocked signals that arrive in seconds and
  don't get lost: snapshot manifest with flash report first,
  level-triggered detection, event ledger with acknowledgement,
  blindness alarms by duration. See [watching.md](watching.md) /
  [watching.en.md](watching.en.md).
- **Factory registry & per-ticket scoring** — one machine-readable
  registry for workers, triggers and the 14 stage gates; an append-only
  score ledger per delivered ticket; red/green benchmark tasks for
  replayable model comparison. See [factory-registry.md](factory-registry.md).
- **Exploration channel** — direction undecided? Parallel workers
  produce options first, decision second; agent-agnostic protocol with
  measured adapter comparison. See [exploration-channel.md](exploration-channel.md).
