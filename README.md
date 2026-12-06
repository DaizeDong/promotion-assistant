# promotion-assistant

<!-- generated:languages -->
**English** | [简体中文](README_CN.md)
<!-- /generated:languages -->

A Claude Code skill for product teams running multi-channel promotion across email, social media and forums. Preview outreach before sending and track clicks, replies and conversions by channel.

<!-- generated:badges -->
[![Claude Code: Skill](https://img.shields.io/badge/Claude%20Code-Skill-D97757)](https://docs.claude.com/en/docs/claude-code/skills)
[![Version: v0.5.0](https://img.shields.io/badge/Version-v0.5.0-blue)](CHANGELOG.md)
[![License: MIT](https://img.shields.io/badge/License-MIT-green)](LICENSE)
[![Config Schema: v2](https://img.shields.io/badge/Config%20Schema-v2-informational)](CONFIG.md)
[![Built with: skill-smith](https://img.shields.io/badge/Built%20with-skill--smith-blueviolet)](https://github.com/DaizeDong/skill-smith)
<!-- /generated:badges -->

## How It Works

Each campaign pairs copy with a destination. The skill checks each item and saves a preview by default. Enable live delivery for an authorized channel to send email or post to an owned account. For Reddit and Hacker News, it prepares copy and a posting checklist for you. Campaign records and audience data stay in your private companion repository. [Design principles](PHILOSOPHY.md)

## Alternatives

<!-- generated:comparison -->
| Project | What You Get | How It Reaches the Audience |
|---|---|---|
| **[promotion-assistant](skills/promotion-assistant/SKILL.md)** | Outreach previews for each destination and a conversion funnel by channel | Authorized adapters send email and owned-channel posts. A person publishes prepared forum posts. |
| [marketing-skill](https://github.com/marcosmodly/marketing-skill#readme) | Content calendars, email sequences and posts tailored to community rules | After confirmation, hand content to a webhook or publish through a platform API. |
| [Postiz Agent CLI](https://github.com/gitroomhq/postiz-agent#readme) | Social posts with media attachments and analytics for individual posts | Save a draft or schedule a post for a connected social account. |
| [cold-email (marketingskills)](https://github.com/coreyhaines31/marketingskills/blob/main/skills/cold-email/SKILL.md) | B2B outreach emails and follow-ups tailored to the prospect | Provides sending and sequencing guides for Instantly, lemlist and Outreach. |

Project documentation checked on 2026-12-06.

- Claude Code 2.1.337 installed and enabled this plugin in a fresh configuration. To reproduce from a checkout, run `claude plugin install promotion-assistant --marketplace ./`. (2026-12-06, [marketplace.json](.claude-plugin/marketplace.json))
<!-- /generated:comparison -->

## Install

<!-- generated:install -->
```text
/plugin install promotion-assistant --marketplace DaizeDong/promotion-assistant
```

```bash
npx skills add DaizeDong/promotion-assistant
```
<!-- /generated:install -->

The marketplace command needs Claude Code 2.1.275 or later. The skill needs Python 3.11+, Git,
`jsonschema>=4.17` and the `fleet_guards` runtime package, which resolves the companion. Planning
needs a compatible `schedule-reminder` install
([integration](skills/promotion-assistant/reference/integration.md)).

Clone an empty private repository for the product. From the skill repository root, set `PROMOTION_ASSISTANT_CONFIG` to the private clone’s path and `PRODUCT_NAME` to the product name in your shell, then run these commands.

```bash
python skills/promotion-assistant/scripts/config_cli.py init --config-dir "$PROMOTION_ASSISTANT_CONFIG"
python skills/promotion-assistant/scripts/config_cli.py set product /name "$PRODUCT_NAME" --config-dir "$PROMOTION_ASSISTANT_CONFIG"
python skills/promotion-assistant/scripts/config_cli.py doctor --config-dir "$PROMOTION_ASSISTANT_CONFIG"
```

Every setting, its default and the credentials it references are in [CONFIG.md](CONFIG.md),
generated from [config.schema.json](config.schema.json); what the companion stores and keeps is in
[DATA.md](DATA.md). Then ask Claude to promote
your product, or run the CLI listed in [SKILL.md](skills/promotion-assistant/SKILL.md#cli).

## Limits

- Live delivery is per channel and deliberate: it needs `send_mode: "live"` in the product and
  `PROMO_LIVE_AUTHORIZED_<CHANNEL>` in the process. Without both, runs are simulated and nothing
  is sent. The funnel’s first column includes simulated sends. Use provider receipts to confirm automated delivery to the platform.
- Email, own-server Discord, Mastodon and Bluesky have automated adapters. A run marks an item as sent
  when its provider returns a matching receipt. Email also needs a helper implementing the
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
