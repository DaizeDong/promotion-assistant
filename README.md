# promotion-assistant

<!-- generated:languages -->
**English** | [简体中文](README_CN.md)
<!-- /generated:languages -->

A Claude Code skill that plans product promotion across email, posts, forum replies and DMs,
reviews every destination before dispatch, and learns from funnel feedback with a discounted
Thompson-Sampling bandit. Dispatch defaults to dry-run.

<!-- generated:badges -->
[![Claude Code: Skill](https://img.shields.io/badge/Claude%20Code-Skill-D97757)](https://docs.claude.com/en/docs/claude-code/skills)
[![Version: v0.3.2](https://img.shields.io/badge/Version-v0.3.2-blue)](CHANGELOG.md)
[![License: MIT](https://img.shields.io/badge/License-MIT-green)](LICENSE)
[![Config Schema: v1](https://img.shields.io/badge/Config%20Schema-v1-informational)](CONFIG.md)
[![Built with: skill-smith](https://img.shields.io/badge/Built%20with-skill--smith-blueviolet)](https://github.com/DaizeDong/skill-smith)
<!-- /generated:badges -->

## What It Is (and Isn't)

It is a product-agnostic engine for promoting a shipped product: a channel matrix, a fail-closed
compliance gate (CAN-SPAM, GDPR, suppression), per-account throttling with warmup, a six-layer
conversion funnel, durable reviewed runs and a human-in-the-loop participation copilot for
communities that shadowban newcomers. Product copy, audiences, runtime records and credential
references live in a separate PRIVATE companion repository that you create.

It is not a scheduler (it calls `schedule-reminder`), not a market-research tool (use
`market-intel`), and not a way around platform rules: it never automates selfbots, stranger DMs or
classifier evasion, and a human publishes every manual-prep and participation post. Why it is
built this way is in [PHILOSOPHY.md](PHILOSOPHY.md).

## Install

<!-- generated:install -->
```text
/plugin install github:DaizeDong/promotion-assistant
```
<!-- /generated:install -->

Or clone it into `~/.claude/plugins/promotion-assistant`. It needs Python 3.11+, Git,
`jsonschema>=4.17` and the `fleet_guards` runtime package, which resolves the companion. Planning
needs a compatible `schedule-reminder` install
([integration](skills/promotion-assistant/reference/integration.md)).

Create an empty PRIVATE repository, clone it, then initialize and check it:

```bash
python skills/promotion-assistant/scripts/config_cli.py init --config-dir <private clone>
python skills/promotion-assistant/scripts/config_cli.py set product /name <your product> --config-dir <private clone>
python skills/promotion-assistant/scripts/config_cli.py doctor --config-dir <private clone>
```

Every setting, its default and the credentials it references are in [CONFIG.md](CONFIG.md),
generated from [config.schema.json](config.schema.json); what the companion stores and keeps is in
[DATA.md](DATA.md). Then ask Claude to promote
your product, or run the CLI listed in [SKILL.md](skills/promotion-assistant/SKILL.md#cli).

## Limits

- Live delivery is per channel and deliberate: it needs `send_mode: "live"` in the product and
  `PROMO_LIVE_AUTHORIZED_<CHANNEL>` in the process. Without both, runs are simulated and nothing
  leaves the machine. Simulated events prove neither delivery nor conversion.
- Email, own-server Discord, Mastodon and Bluesky have automated adapters; each needs a matching
  provider receipt to count as sent. Email also needs a helper implementing the
  [reviewed-email-v1 contract](skills/promotion-assistant/reference/email-helper-contract.md).
  Reddit, Product Hunt, Hacker News and JanitorAI cards get prepared copy for a human to post.
  X is not automated.
- Throttling limits activity risk; it does not establish platform approval or a measured reduction
  in bans. Platform terms still apply.

## Documentation

<!-- generated:docs -->
- [CONFIG.md](CONFIG.md)
- [DATA.md](DATA.md)
- [PHILOSOPHY.md](PHILOSOPHY.md)
- [ROADMAP.md](ROADMAP.md)
<!-- /generated:docs -->

## Acknowledgements and Citation

Built with [skill-smith](https://github.com/DaizeDong/skill-smith) (MIT); promotion-assistant keeps its own [LICENSE](LICENSE). To cite promotion-assistant, use [CITATION.cff](CITATION.cff) ("Cite this repository" on GitHub).
