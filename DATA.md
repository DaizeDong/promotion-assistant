# promotion-assistant Data

Everything a real run writes lives in the selected PRIVATE companion, never in this repository.
[layout.json](layout.json) is the companion's tree: every node has an address, a path and a
description, and the code reaches files only by address. How to create and select the companion is
in [CONFIG.md](CONFIG.md).

## The Tree

<!-- generated:layout -->
Generated from `layout.json`. Code asks for an address; the tree decides the path.

- `config/`: owner-written settings, never written by the skill
  - `product.json` `product`: The promoted product: identity, drafting inputs, email footer facts and the global send mode; overrides only (validated by `config.schema.json` document `product`).
  - `providers.json` `providers`: Non-secret provider settings: the email helper, Discord embeds, the Mastodon instance and the Bluesky handle (validated by `config.schema.json` document `providers`).
  - `channels/{channel}.json` `channels`: One registered channel per file, named by its slug: identity, audience mode and throttle policy (validated by `config.schema.json` document `channels`).
  - `audiences.json` `audiences`: Addressed recipient segments that campaign arms target (validated by `config.schema.json` document `audiences`).
  - `campaigns/{campaign}.json` `campaigns`: One campaign per file, named by the campaign: its arms, which the bandit chooses between (validated by `config.schema.json` document `campaigns`).
  - `brief.json` `brief`: Drafting brief: positioning, personas and per-channel notes; no code reads it, Claude reads it before writing copy (asset `brief`).
- `secrets/`: credentials, never printed
  - `providers.env` `provider-credentials`: KEY=VALUE bindings for the posting providers, each a credential-store reference resolved at dispatch, never a value (written by the owner; versioned, recovery credential-store; secret `bluesky_app_password`).
  - `reddit.env` `reader-credentials`: KEY=VALUE login of the read-only forum reader used by participate discover; machine-local (written by the owner; local, ignored, recovery re-login; secret `reddit_user_agent`).
- `data/`: everything else the skill keeps
  - `compliance/` `compliance`: Inputs of the compliance gate, reloaded on every dispatch and resume.
    - `consent.jsonl` `consent`: Lawful-basis and withdrawal records per recipient; the latest row wins. Never delete a withdrawal to enable sending (written by the owner; protected).
    - `suppression.csv` `suppression`: Normalized recipients that are never contacted: unsubscribes, hard bounces and complaints (protected).
  - `runs/{run}.json` `runs`: One reviewed run per file: frozen per-destination payloads, idempotency keys and delivery receipts, used by resume and reconciliation (protected).
  - `events/{machine}.jsonl` `events`: Append-only funnel events (deliveries, simulations, drafts, observations), one lane per machine, merged on read (protected).
  - `previews/{machine}.jsonl` `previews`: Would-send payloads and eligibility from simulated dispatch, one lane per machine; removable once reviewed.
  - `bandit.json` `bandit`: Discounted posterior per arm with the credited observation identities, so no observation is credited twice.
  - `throttle.json` `throttle`: Admission state per channel: token buckets, reservations, warmup stage and cooldowns.
  - `schedules/{request}.json` `schedules`: Frozen calendar requests sent to the scheduler, keyed by idempotency digest, so a replan reuses the same identity and due time.

Skeleton: `.companion`, `.skill-config.json`, `README.md`, `.gitignore`, `notes/` (the owner's, never read by the skill).
<!-- /generated:layout -->

## Where Writes Go

Every writer resolves its destination inside the selected companion. The companion must be a
separate Git worktree outside this source tree; destinations that escape it, traverse `.git` or are
hardlinked fail before anything is written, and nothing falls back to a path in this repository.
These checks are path-only: repository visibility is not checked at runtime, so keep the companion
PRIVATE and commit it like any other repository.

Events and previews are lanes: each machine appends only to `<machine-id>.jsonl` (the id comes from
`CLAUDE_MACHINE_ID`) and readers merge every lane, so two machines never write the same file. Run
locks (`data/runs/<id>.lock`) and atomic staging files (`.<name>-<hex>`) appear beside the file they
guard only while a writer is active or an outcome is unresolved.

## What to Keep

- **Configuration.** `config/` and the stamp `.skill-config.json`. Addressed dispatch needs
  recipient rows in `audiences /segments/<arm segment>`; never invent recipient lists or enable the
  live gate while migrating a companion.
- **Compliance inputs.** Consent and suppression govern every dispatch and resume; keep withdrawals
  and exclusions while contact or compliance obligations remain.
- **Runs.** Keep a run while it is unresolved or referenced by delayed observations, idempotency
  checks or delivery evidence. A completed status alone does not end those references.
- **Learning and admission state.** Events, `bandit.json` and `throttle.json` hold credited event
  identities, reservations and cooldowns. Never reset them to save space.
- **Schedule requests.** Keep them until their plans, scheduler registrations and retries close.
- **Locks.** A leftover lock marks an unresolved transaction; reconcile before removing it.

Previews are removable once their review or diagnosis ends, unless an exact payload is kept as
evidence. The owner's runbooks and notes live in `notes/`, which the skill never reads.

## Removing Data

Before removing anything, prove its writer has stopped and resolve uncertain delivery outcomes.
Retention ends by dependency and purpose, not by age, and local removal does not erase Git history.

## Credentials and Recovery

Credential values are not companion data: they live only in the external credential vault, and the
companion's versioned `secrets/providers.env` names them by `cv://` reference
([CONFIG.md](CONFIG.md#secrets)). To restore a machine, restore the companion and the vault, log the
forum reader in again if `participate discover` is used, select the companion and rerun
`config_cli.py doctor` and `cli.py doctor`.
