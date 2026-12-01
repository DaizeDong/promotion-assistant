# L0, Configuration and the Private Companion

The skill is product-agnostic. Copy, audiences, channel policy, runtime records and credential
references live in a separate, versioned PRIVATE companion repository. Required fields, the
initializer and the doctor are declared in [config.contract.json](../../../config.contract.json);
companion artifacts and their retention are declared in
[storage.contract.json](../../../storage.contract.json).

## Discovery

An explicit `--config` / `--config-dir` path is authoritative. Otherwise `scripts/config.py` tries:

1. `$PROMOTION_ASSISTANT_CONFIG`.
2. The proven sibling `promotion-assistant-config/` beside this repository, through the installed
   `fleet_guards.runtime` companion resolver. Without that package every command fails with the
   install instruction.

A set but missing or malformed selection fails without falling through to another product, and
when nothing resolves the engine fails closed; it never invents a default product. The selected
directory must sit inside a separate Git worktree outside this source tree. These checks are
path-only and start no process: unversioned, source-tree, `.git`-traversing or escaping DATA paths
and hardlinked runtime files fail before use. Repository visibility is not checked at runtime, so
keep the companion PRIVATE. `doctor` names the resolved companion root. Local absolute helper and
interpreter paths are resources and need not be inside the companion.

## Companion Layout

```
<product>-promo-config/
  product.json                  # profile + the GLOBAL send gate
  registry.json                 # one row per channel
  channels/<slug>/policy.json   # throttle policy (hot-swappable; never hardcoded in the skill)
  copy/<campaign>.json|.yaml    # campaign arms: {id, channel, segment, hook, body, cta, utm, status}
  audiences.json|.yaml          # segment definitions
  compliance/consent-ledger.jsonl   # lawful-basis records
  metrics/                      # events, previews, bandit/throttle state, suppression
  metrics/runs/<run-id>.json    # frozen intent and per-item receipts
  runtime.env                   # provider mapping: cv:// references + literal non-secret values
  secrets/                      # gitignored; README and templates only are versioned
  runbooks/                     # new-machine.md, live-authorize.md, ban-recovery.md
```

`copy` and `audiences` load as `.json`; `.yaml` is accepted when PyYAML is installed, otherwise the
loader falls back to a `.json` sibling, so the engine has no hard third-party dependency.

## Fields

**`product.json`**

| Field | Type | Required | Notes |
|---|---|---|---|
| `schema_version` | int | Yes | Config contract version (init stamps `1`) |
| `name` | str | Yes | Product name |
| `send_mode` | `dry_run` \| `live` | No (default `dry_run`) | Global send gate; live also needs `PROMO_LIVE_AUTHORIZED_<CHANNEL>` |
| `aff_base` | str | No | Conversion anchor; the per-channel ref code is channel attribution |
| `banned_claims` | list[str] | No | Compliance blocklist |
| `compliance.physical_address` | str | No (recommended) | CAN-SPAM footer |
| `compliance.unsubscribe_url` | str | No (recommended) | CAN-SPAM footer |

**`registry.json`** carries its own required `schema_version` (init stamps `1`) and `channels[]`,
each row with `slug` (required), `platform`, `transport`, `account_handle`, `warmup_state` and an
optional `live_authorize_token` (when set, the live second factor becomes a constant-time equality
check). Owned broadcasts (Mastodon, Bluesky) also declare `audience_mode: "owned_broadcast"` and an
account-specific `destination`; accepted formats are in [runs.md](runs.md#owned-account-identity).
Email channels declare `email_helper_contract: "reviewed-email-v1"` once the helper implements
[that contract](email-helper-contract.md).

**`channels/<slug>/policy.json`**: `day`/`hour`/`week` caps, `min`/`max` gap, `warmup_curve`,
`backoff` (AIMD). Loaded at runtime; quota semantics are in [compliance.md](compliance.md).

## First-Time Setup

From the repository root:

```bash
python skills/promotion-assistant/scripts/init_config.py --out <companion dir>
export PROMOTION_ASSISTANT_CONFIG=<companion dir>   # skip for the proven sibling
python skills/promotion-assistant/scripts/verify_config.py
```

The initializer is template-driven and deterministic: re-running with the same `--out` keeps
existing files unless `--force` is given. It writes the companion `.gitignore` exclusions
(`secrets/*` and `*.env`, with `runtime.env` re-included); keep them. Then fill `product.json`,
`registry.json` and `channels/<slug>/policy.json`, write `runtime.env`, and commit the companion.
The skeleton is not READY until those are filled. READY covers schema, companion path and local
resources, not live delivery.

`cli.py init` checks an existing configuration (the global `--config` option precedes the
subcommand). `cli.py apply` runs the same local doctor validation without running companion code or
changing global settings.

## Switching Between Configurations

Each selected root owns its product data and its `runtime.env`, so credential binding changes with
the root. Clear any stale higher-priority selector, select the new root and rerun the doctor:

```bash
export PROMOTION_ASSISTANT_CONFIG=~/configs/product-a
python skills/promotion-assistant/scripts/verify_config.py
export PROMOTION_ASSISTANT_CONFIG=~/configs/product-b
python skills/promotion-assistant/scripts/verify_config.py
```

Live authorization stays process-local and must be reviewed again for the newly selected product.

## Credentials

Credential values are never versioned, here or in the companion. The external credential vault is
their only source and recovery route. `runtime.env` holds UTF-8 `KEY=VALUE` lines; a value of the
form `cv://<record>/<credential>` is resolved through the credvault package when a dispatch reads
it, and any other value is literal and must not be a credential. Blank and comment lines and
matching quotes are supported; shell expansion is not. Unknown or duplicate keys fail without
echoing values. Allowed keys:

`PROMO_SEND_GMAIL`, `PROMO_DISCORD_BOT_TOKEN`, `PROMO_DISCORD_ANNOUNCE_CHANNEL_ID`,
`PROMO_DISCORD_ALLOW_EMBED`, `PROMO_MASTODON_INSTANCE`, `PROMO_MASTODON_TOKEN`,
`PROMO_BLUESKY_HANDLE`, `PROMO_BLUESKY_APP_PASSWORD`.

A relative email-helper path is rooted in the selected companion. Missing bindings report
`not_ready` for automated channels; manual-prep channels need only a valid product, registry and
channel registration. `PROMO_LIVE_AUTHORIZED_*` is deliberately never loaded from this file. The
optional participation reader also reads the gitignored `secrets/reddit.env`
([participation.md](participation.md)); no other `secrets/*.env` file is read.

## Companion Storage

Keep current product, registry, policies, campaign arms and audiences. Addressed dispatch needs
recipient and country fields in `audiences.segments[arm.segment]`; never invent recipient lists or
enable the live gate while migrating a companion.

Consent and suppression govern every dispatch and resume, so preserve withdrawals and exclusions
while contact or compliance obligations remain. Keep `metrics/runs/<id>.json` while a run is
unresolved or referenced by delayed observations, idempotency checks or delivery evidence.
`metrics/events.jsonl.d/`, `bandit-state.json` and `throttle-state.json` are the current
observation, learning and admission state: never reset them to save space. Each machine appends
only to its own lane `events.jsonl.d/<machine-id>.jsonl` (id from `CLAUDE_MACHINE_ID`) and readers
merge every lane; dry-run previews use `dry-run.jsonl.d/` the same way and are rebuildable once their
review ends. Lock files stay. Before removing anything, prove its writer has stopped and resolve
uncertain delivery outcomes; local removal does not erase Git history. The legacy
`compliance/policy.json` and `compliance/consent-ledger.template.jsonl` are kept as review inputs;
they do not enable dispatch.
