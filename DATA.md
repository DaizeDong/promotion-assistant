# promotion-assistant Data

Everything a real run writes lives in the selected PRIVATE companion, never in this repository.
[storage.contract.json](storage.contract.json) declares each companion path, relative to the
companion root, with its schema and retention. How to create and select the companion is in
[CONFIG.md](CONFIG.md).

## Where Writes Go

Every writer resolves its destination inside the selected companion. The companion must be a
separate Git worktree outside this source tree; destinations that escape it, traverse `.git` or are
hardlinked fail before anything is written, and nothing falls back to a path in this repository.
These checks are path-only: repository visibility is not checked at runtime, so keep the companion
PRIVATE and commit it like any other repository.

Each machine appends events only to its own lane `metrics/events.jsonl.d/<machine-id>.jsonl` (the
id comes from `CLAUDE_MACHINE_ID`), and readers merge every lane. Dry-run previews use
`metrics/dry-run.jsonl.d/` the same way, so two machines never write the same file.

## What to Keep

- **Configuration.** Keep `config/` and the stamp `.skill-config.json`: the product, channels,
  campaigns, audiences and the drafting brief ([CONFIG.md](CONFIG.md)). Addressed dispatch needs
  recipient rows in `audiences /segments/<arm segment>`; never invent recipient lists or enable the
  live gate while migrating a companion.
- **Consent and suppression.** They govern every dispatch and resume, so keep withdrawals and
  exclusions while contact or compliance obligations remain.
- **Runs.** Keep `metrics/runs/<id>.json` while a run is unresolved or referenced by delayed
  observations, idempotency checks or delivery evidence. A completed status alone does not end
  those references.
- **Learning and admission state.** `metrics/events.jsonl.d/`, `bandit-state.json` and
  `throttle-state.json` hold credited event identities, reservations and cooldowns. Never reset
  them to save space.
- **Schedule requests.** Keep the receipts and staging under `metrics/schedule-requests/` until
  their plans, scheduler registrations and retries close.
- **Locks.** Lock files stay; generic cleanup must not remove them.

Dry-run previews are rebuildable once their review or diagnosis ends, unless an exact payload is
kept as evidence. The legacy `compliance/policy.json` and
`compliance/consent-ledger.template.jsonl` are kept as review inputs; current dispatch does not read
them, and keeping them does not enable dispatch.

## Removing Data

Before removing anything, prove its writer has stopped and resolve uncertain delivery outcomes.
Retention ends by dependency and purpose, not by age, and local removal does not erase Git history.

## Credentials and Recovery

Credential values are not companion data: they live only in the external credential vault, and the
companion's versioned `runtime.env` names them by `cv://` reference ([CONFIG.md](CONFIG.md#secrets)).
To restore a machine, restore the companion and the vault, select the companion and rerun
`config_cli.py doctor` and `cli.py doctor`.
