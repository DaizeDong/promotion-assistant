# Changelog

All notable changes to this project are documented here (Keep a Changelog style).

## [0.5.0] - 2026-12-06

- Install promotion-assistant from its own Claude Code marketplace.
- Find the skill through English and Chinese requests for multi-channel product promotion. Both READMEs compare outreach and publishing workflows using each project's documentation.
- Clarify that the funnel includes simulated sends and that automated delivery records require provider receipts.

## [0.4.2] - 2026-12-04

### Fixed

- Refreshed the vendored config loader and CLI from skill-smith v4.2.1: `config_cli.py migrate` accepts a `*` pattern in the last segment of a `data_moves` source, and the loader marks nodes under a pinned data node so a pinned config document passes the config check.

## [0.4.1] - 2026-12-04

### Fixed
- `PROMOTION_ASSISTANT_DATA_DIR` is refused with a rename instruction to `PROMOTION_ASSISTANT_CONFIG`, as schema 2 requires; the vendored `skill_config.py` no longer honours it.

### Added
- `config_cli.py migrate --inventory-local` records this machine's untracked companion and machine-local files (path, size, sha256, never values) in `.git/skill-migrate/`; `--apply` also writes `plan.json`, pre-images and a progress log there; `--apply --local-only` moves the recorded files after another machine pulls a migrated companion; `--finish` deletes the workspace.

## [0.4.0] - 2026-12-04

### Changed
- The companion is one tree, `layout.json` (schema 2), designed from what the skill does: owner
  settings under `config/` (campaigns now in `config/campaigns/`), credential bindings in
  `secrets/providers.env` and the machine-local reader login in `secrets/reddit.env`, and every
  runtime record under `data/`: `compliance/` (consent, suppression), `runs/`, `events/` and
  `previews/` (one lane per machine), `bandit.json`, `throttle.json` and `schedules/`. The owner's
  runbooks live in `notes/`. `storage.contract.json` is gone.
- Code reaches companion files by address through `fleet_guards.runtime.layout`; secrets use
  `node:` references.
- Run IDs are lowercase letters, digits, `-` and `_`.
- The vendored config loader and CLI follow skill-smith v4.

### Upgrade
- Run `config_cli.py migrate`, then `migrate --apply`, regenerate the companion README and commit.
  Migration 2 only renames files (values and bytes unchanged) and deletes setup leftovers
  (`secrets/README.md`, credential templates, folder markers, the consent template and the copied
  CHANGELOG and PHILOSOPHY).

## [0.3.2] - 2026-12-02

- README has a full Simplified Chinese copy, README_CN.md, and both carry a language switcher at the top.
- The install command and documentation list in both READMEs are generated blocks.

## [0.3.1] - 2026-12-02

### Changed
- The storage contract describes the companion README, ignore rules, folder markers, secrets notes,
  credential templates and runbooks by what they hold, and drops the `scripts/apply.README.md` row
  that no initializer writes any more.

## [0.3.0] - 2026-12-02

### Changed
- Configuration is defined in advance by `config.schema.json` (schema 1): documents `product`,
  `providers`, `channels` (one file per channel, registration plus `throttle` policy), `audiences`
  and `campaigns` under `config/` in the companion, the optional `brief` asset, and declared secrets
  bound in `runtime.env`. CONFIG.md is generated from the schema; the hand-written field tables are gone.
- The generated loader `skill_config.py` validates the companion, fills defaults and freezes the
  view; `config_cli.py` (`where`, `init`, `set`, `unset`, `show`, `doctor`, `migrate`) replaces
  `init_config.py`. The engine CLI accepts `--config-dir` as an alias of `--config`.
- Non-secret provider values (email helper path, Discord embeds, Mastodon instance, Bluesky handle)
  move from `runtime.env` to `providers`; `runtime.env` keeps only credential references.
- Product `product` is renamed `display_name`; the participation query inputs move under
  `product /participation`. A channel policy no longer overrides `banned_claims` or `physical_address`.
- `live_authorize_token` is a reference (`env:` or `artifact:`) instead of a literal value.
- YAML copy and audience files are no longer read; use JSON.
- `profile.json` is renamed `.skill-profile.json`, and `config.contract.json` is removed.

### Migration
- `config_cli.py migrate` converts a legacy companion (dry run first, then `--apply
  --previous-release <installed release>`). Keys no code reads move unchanged to `config/brief.json`;
  unknown warmup stages become `browse`, which is how they were already treated.

## [0.2.1] - 2026-12-02

### Added
- PHILOSOPHY.md states what the skill optimizes for, what it will not trade away and each principle with the alternative it rejects; SKILL.md links to it beside the hard rules.
- ROADMAP.md lists open public work: live acceptance of the Mastodon and Bluesky adapters.

### Changed
- Configuration instructions (discovery, fields, setup, switching, credentials) are in CONFIG.md at the repository root, and companion storage, retention and recovery are in DATA.md; the skill loads them for its configuration layer instead of `reference/config.md`.

## [0.2.0] - 2026-12-01

Changes since `68adcd9`; earlier history is in git.

### Added
- Owned-account Mastodon and Bluesky adapters. Each checks the authenticated identity against the reviewed run before posting and needs a matching provider receipt to count as sent.
- Durable reviewed runs: `run --run-id ID` freezes every destination's payload, `--resume` replays that frozen set, and uncertain provider replies are never resent without proof that nothing was applied.
- Email dispatch through a helper implementing the `reviewed-email-v1` request and receipt contract.
- A human-in-the-loop `participate` copilot for communities that shadowban newcomers (discover, draft, status, record), with no egress path.
- `--channel` scoping for `run` and `prep`.

### Changed
- The companion is selected by `--config`, `PROMOTION_ASSISTANT_CONFIG` or the sibling `promotion-assistant-config/` through the `fleet_guards` runtime resolver, which must be installed. There is no home-directory fallback.
- Provider credentials come from the selected companion's `runtime.env`, where credential values are `cv://` references resolved from the credential vault at dispatch. `apply` validates them locally and runs no companion code.
- Runtime writes are checked by path only: the companion must be a separate Git worktree outside the source tree, with no `.git` traversal or hardlinks.
- Events and dry-run previews are written to one lane per machine (`CLAUDE_MACHINE_ID`) and merged on read.
- Throttle admission reserves capacity per frozen payload in shared state; `day_cap` is a hard ceiling including retries.
- Observation credit is recorded with the bandit posterior, so a resume never credits the same observation twice.
- Operating documentation now lives in `SKILL.md` and `reference/` (`config.md`, `runs.md`); the root CONFIG, DATA, PHILOSOPHY, CONTRIBUTING, ROADMAP and README_CN files are gone.

### Removed
- The built-in email helper default under the home directory; an unset `PROMO_SEND_GMAIL` is a setup failure.
- Never-wired library modules (contextual bandit, off-policy evaluation, deliverability, segmentation, sequential testing, delayed reward, fingerprinting).
- The root `scripts/` delegators; use `skills/promotion-assistant/scripts/init_config.py` and `verify_config.py`.
- The test suite and acceptance gate.

## [0.1.3] - 2026-07-18
### Added
- **Discord own-server live transport (was a deferred-gap).** `DiscordOwnServerProvider.publish`
  now, in live mode, posts one announce message to a configured own-server channel via the Discord
  REST API (stdlib urllib, no new dependency). Credentials come from the channel secret in the
  environment (`PROMO_DISCORD_BOT_TOKEN` + `PROMO_DISCORD_ANNOUNCE_CHANNEL_ID`), never the repo, and
  from a dedicated promo bot separate from the alert relay. A real 200 maps to `sent` (with the
  message id), a 429 to `throttled` so the caller's AIMD reacts to a real rate-limit, other HTTP
  codes to `error`. The two-switch fail-closed gate is unchanged: reaching this path already means
  `send_mode=live` AND `PROMO_LIVE_AUTHORIZED_DISCORD_OWN` both passed. `tests/test_discord_live.py`
  (7 cases, network mocked) covers not-live, missing/invalid creds, success, empty body, 429, 403.

## [0.1.2] - 2026-07-06
### Security
- **Compliance-matcher evasion hardening.** Banned-claim/body matching now NFKC-normalizes, strips
  zero-width/format chars, and folds common Cyrillic/Greek homoglyphs; suppression matching folds
  `+tag` aliases + case/unicode; CAN-SPAM checks fire when a payload is *email-like* (recipient is an
  email or channel says so), not only when `transport=="smtp"`, so a mislabeled transport can no
  longer skip CAN-SPAM. An adversarial review had bypassed all four; guarded by
  `tests/test_compliance_hardening.py` (7 cases). `check()` API unchanged.
### Fixed
- CLI: every subcommand now surfaces a friendly "no usable config" message instead of an uncaught
  `ConfigError` traceback when `$PROMO_CONFIG_DIR` is unset.
### Added
- `CONTRIBUTING.md` (Skill Repo Spec completeness, was the sole missing required file).
- ROADMAP now separates "built + tested, pending wire-in" (contextual bandit / OPE / deliverability /
  segmentation / sequential-A-B / delayed-reward, implemented libraries not yet in the live `run`
  loop) from externally-blocked "planned" (live OAuth providers), so the shelf-ware status is explicit.

## [0.1.1] - 2026-06-27
### Changed
- **Discord egress unified through Agent Center relay**: pushes now prefer schedule-reminder's
  `relay.py send --stream promotion` (per-stream identity in the Agent Center server) when the base
  is installed, and **fall back to the Big Brother relay (send.py) when it is not**, fully
  pluggable, no behaviour change when the base is absent. Existing env/arg overrides still win.

## [0.1.0] - 2026-06-25
### Added
- Initial release. Product-agnostic multi-channel promotion skill (six layers, two repos).
- Engine: config locator, append-only event store, compliance gate (CAN-SPAM/GDPR/suppression),
  token-bucket+AIMD throttle with warmup state machine, discounted Thompson-Sampling bandit,
  six-layer funnel + attribution + reward, single fail-closed dry-run dispatch exit, anti-fingerprint
  (spintax + similarity), schedule-reminder bridge, Discord-relay alerts, CLI, and the E1-E12
  acceptance gate (`selftest.py`, all passing).
- Channels: email (send-gmail.ps1) + own-server Discord as live transports; Mastodon/Bluesky/Reddit/
  X/Product Hunt/Hacker News registered as explicit deferred-gaps.
