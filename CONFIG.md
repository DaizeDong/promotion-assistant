# Configuration

Everything promotion-assistant reads from its private companion. The schema is
[config.schema.json](config.schema.json); the blocks below are generated from it,
[layout.json](layout.json) and the migrations, and the prose around them covers workflows. What the companion stores
besides configuration, and how long it is kept, is in [DATA.md](DATA.md).

The engine is product-agnostic: one companion holds one product, its channels, audiences and
campaigns, and the references to its credentials. Nothing product-specific lives in this public
repository, and the engine never invents a default product or falls back to files here.

## First Setup

Create an empty PRIVATE repository, clone it, then initialize it and fill the required values. Run
the commands from the repository root.

<!-- generated:config-setup -->
Discovery: `--config-dir`, then `PROMOTION_ASSISTANT_CONFIG`, then `PROMOTION_ASSISTANT_DATA_DIR` when it ends in `data`, then a proven sibling `promotion-assistant-config`.

```bash
python skills/promotion-assistant/scripts/config_cli.py init --config-dir <private-clone>
python skills/promotion-assistant/scripts/config_cli.py set product /name <value>
python skills/promotion-assistant/scripts/config_cli.py doctor
```

Optional groups:

- `providers /email` is off while absent; turn it on with `set providers /email/helper <value>`.
- `providers /mastodon` is off while absent; turn it on with `set providers /mastodon/instance <value>`.
- `providers /bluesky` is off while absent; turn it on with `set providers /bluesky/handle <value>`.
<!-- /generated:config-setup -->

Then add one file per channel under `config/channels/` (its name is the slug), one file per
campaign under `config/campaigns/`, and the recipient segments in `config/audiences.json` when you send
addressed email. Commit the companion. `config_cli.py doctor` checks the configuration;
`python skills/promotion-assistant/scripts/cli.py doctor` adds the per-channel resource checks.
READY covers configuration and local resources, never live delivery.

## Selecting a Companion

`--config-dir` (or the engine CLI's `--config`) wins, then `PROMOTION_ASSISTANT_CONFIG`, then the
proven sibling `promotion-assistant-config` beside this repository. A selected path that is missing
or invalid fails without falling through to another product. The companion must be a separate Git
working tree outside this source tree; unversioned or source-tree paths and hardlinked runtime
files fail before use. Repository visibility is not checked at runtime, so keep the companion
PRIVATE. `config_cli.py where` names the selected root and how it was found.

To switch products, point `PROMOTION_ASSISTANT_CONFIG` at the other companion and rerun doctor.
Each companion carries its own credential references, so the bindings change with it; live
authorization stays process-local and must be reviewed again for the new product.

## Live Sending

Every send is simulated unless `product /send_mode` is `live` **and** the process has
`PROMO_LIVE_AUTHORIZED_<CHANNEL>` (the slug upper-cased, `-` as `_`). When a channel sets
`live_authorize_token`, that variable must equal the referenced value. The variable is never read
from the companion. `python skills/promotion-assistant/scripts/cli.py authorize --channel <slug>`
prints the exact steps.

## Documents

<!-- generated:config-documents -->
| Document | Path | Shape | Activity |
|---|---|---|---|
| `product` | `config/product.json` | single | always active |
| `providers` | `config/providers.json` | single | always active |
| `channels` | `config/channels/*.json` | collection, one file per item | always active |
| `audiences` | `config/audiences.json` | single | always active |
| `campaigns` | `config/campaigns/*.json` | collection, one file per item | always active |
<!-- /generated:config-documents -->

## Fields

<!-- generated:config-fields -->
### `product`

| Pointer | Type | Default | Scope | Override | Description |
|---|---|---|---|---|---|
| `/name` | string | required | shared |  | Product name; it keys schedule obligations and names the product in generated copy. |
| `/display_name` | string or null | `null` | shared |  | Name used in guides, cards and drafts; null uses name. |
| `/enabled` | boolean | `true` | shared |  | false blocks every dispatch and preparation for this product. |
| `/send_mode` | string: `"dry_run"`, `"live"` | `"dry_run"` | shared |  | The global send gate; live also needs PROMO_LIVE_AUTHORIZED_<CHANNEL> in the process. |
| `/aff_base` | string | `""` | shared |  | Conversion link prefix; the arm's utm content or id is appended as channel attribution. |
| `/from_addr` | string or null | `null` | shared |  | Sender address frozen into email payloads; null leaves it to the email helper. |
| `/value_props` | array of string | `[]` | shared |  | Value propositions; the first three feed guides, listings and keybot copy. |
| `/banned_claims` | array of string | `[]` | shared |  | Phrases the compliance gate blocks, added to the built-in over-claim floor. |
| `/compliance` | group | always active | | | CAN-SPAM footer facts for email. |
| `/compliance/physical_address` | string or null | `null` | shared |  | Postal address in the email footer; null blocks commercial email. |
| `/compliance/unsubscribe_url` | string or null | `null` | shared |  | Unsubscribe link in the email footer; null blocks commercial email. |
| `/participation` | group | always active | | | Inputs of the participation copilot's search queries when no Reddit credentials are present. |
| `/participation/pain_points` | array of string | `["proxy 500 errors", "rate limits", "which API to use"]` | shared |  | Problems your product solves; an empty list uses the default. |
| `/participation/category` | string | `"OpenAI-compatible gateway"` | shared |  | Product category used in search queries. |
| `/participation/competitors` | array of string | `[]` | shared |  | Competitor names added to search queries. |

- `/name`: Synthetic example: `"AcmeCorp"`.
- `/display_name`: Synthetic example: `"Acme Gateway"`.
- `/aff_base`: Synthetic example: `"https://example.com/?ref="`.
- `/from_addr`: Synthetic example: `"user1@example.com"`.
- `/value_props`: Synthetic example: `["One key for every model"]`.
- `/banned_claims`: Synthetic example: `["unlimited free"]`.
- `/compliance/physical_address`: Synthetic example: `"1 Example Plaza, New York, NY 10001"`.
- `/compliance/unsubscribe_url`: Synthetic example: `"https://example.com/unsubscribe"`.
- `/participation/competitors`: Synthetic example: `["ExampleRival"]`.

### `providers`

| Pointer | Type | Default | Scope | Override | Description |
|---|---|---|---|---|---|
| `/email` | group | off while absent | | | The email helper; off while absent, and email channels then report not configured. |
| `/email/helper` | string | required | per-machine |  | Script implementing the reviewed-email-v1 contract; absolute, or relative to the companion root. |
| `/discord` | group | always active | | | Own-server Discord posting; the bot token and channel id are secrets. |
| `/discord/allow_embed` | boolean | `false` | shared |  | true lets a post show its link preview card; false suppresses embeds. |
| `/mastodon` | group | off while absent | | | Mastodon posting; off while absent. |
| `/mastodon/instance` | string | required | shared |  | Base URL of your Mastodon instance. |
| `/bluesky` | group | off while absent | | | Bluesky posting; off while absent. |
| `/bluesky/handle` | string | required | shared |  | Bluesky handle that posts. |

- `/email/helper`: Synthetic example: `"/opt/acmecorp/send_mail.py"`.
- `/mastodon/instance`: Synthetic example: `"https://mastodon.example"`.
- `/bluesky/handle`: Synthetic example: `"acmecorp.bsky.social"`.

### `channels`

Each file `config/channels/*.json` is one item; the file name is its key.

| Pointer | Type | Default | Scope | Override | Description |
|---|---|---|---|---|---|
| `/platform` | string | required | shared |  | Provider platform: email, discord, mastodon, bluesky, reddit, x, producthunt, hackernews or janitorai-card. |
| `/transport` | string | `"post"` | shared |  | post, rest, smtp, email or manual; smtp and email select the email checks. |
| `/account_handle` | string or null | `null` | shared |  | Account that acts; keys throttle buckets and receipts. null uses default. |
| `/warmup_state` | string: `"browse"`, `"like"`, `"follow_comment"`, `"nonpromo_post"`, `"normal"` | `"normal"` | shared |  | Warmup stage of the account; each stage allows only its own actions and never skips one. |
| `/enabled` | boolean | `true` | shared |  | false blocks dispatch and preparation on this channel. |
| `/audience_mode` | string or null: `"addressed"`, `"owned_broadcast"`, `null` | `null` | shared |  | addressed sends to audience segment rows; owned_broadcast posts to destination. null means addressed for email transports and blocked otherwise. |
| `/destination` | string or null | `null` | shared |  | The account-specific destination of an owned broadcast. |
| `/email_helper_contract` | string or null: `"reviewed-email-v1"`, `null` | `null` | shared |  | Set to reviewed-email-v1 once the email helper implements that contract. |
| `/live_authorize_token` | string or null | `null` | secret |  | Reference to the expected PROMO_LIVE_AUTHORIZED_<CHANNEL> value; when set, the env value must equal it. null accepts any non-empty value. |
| `/throttle` | group | always active | | | Pacing for this channel's account. |
| `/throttle/day_cap` | number | `10` | shared |  | Actions per day before AIMD adjustment. |
| `/throttle/min_gap_sec` | number | `0` | shared |  | Smallest gap between two actions, in seconds; plan spaces items by it. |
| `/throttle/max_growth_mult` | number | `3.0` | shared |  | Ceiling of additive growth as a multiple of day_cap. |
| `/throttle/backoff` | group | always active | | | Multiplicative decrease after a rate-limit signal. |
| `/throttle/backoff/factor` | number | `0.5` | shared |  | Capacity multiplier on a 429 or warning. |
| `/throttle/backoff/cooldown_h` | number | `24` | shared |  | Hours of cooldown after a rate-limit signal. |
| `/throttle/rampup` | group | always active | | | Additive growth after a stable stretch. |
| `/throttle/rampup/stable_days` | number | `7` | shared |  | Days without a signal before capacity grows. |
| `/throttle/rampup/factor` | number | `1.2` | shared |  | Capacity multiplier per growth step. |

- `/platform`: Synthetic example: `"mastodon"`.
- `/account_handle`: Synthetic example: `"acmecorp"`.
- `/destination`: Synthetic example: `"https://mastodon.example/@acmecorp"`.

### `audiences`

| Pointer | Type | Default | Scope | Override | Description |
|---|---|---|---|---|---|
| `/segments` | object | `{}` | shared |  | Segment name to its recipient rows; an arm's segment selects one. |

- `/segments`: Each row is an object with recipient (required: an address or handle) and recipient_country (an ISO code or null). Recipients in GDPR-style countries also need a consent record. Synthetic example: `{"newsletter": [{"recipient": "user1@example.com", "recipient_country": "US"}]}`.

### `campaigns`

Each file `config/campaigns/*.json` is one item; the file name is its key.

| Pointer | Type | Default | Scope | Override | Description |
|---|---|---|---|---|---|
| `/arms` | array of object | required | shared |  | The campaign's copy variants. |
| `/arms/*/id` | string | required | shared |  | Arm id; bandit state and observations key on it. |
| `/arms/*/channel` | string | required | shared |  | Slug of the channel this arm runs on. |
| `/arms/*/segment` | string or null | `null` | shared |  | Audience segment for addressed channels. |
| `/arms/*/action` | string: `"like"`, `"follow"`, `"comment"`, `"post_nonpromo"`, `"post"`, `"dm"` | `"post"` | shared |  | Action the throttle and warmup gate admit. |
| `/arms/*/hook` | string or null | `null` | shared |  | Subject or headline. |
| `/arms/*/body` | string | `""` | shared |  | Post or message body. |
| `/arms/*/utm` | group | always active | | | UTM tags frozen into the payload; content also names the link attribution. |
| `/arms/*/utm/source` | string or null | `null` | shared |  | utm_source. |
| `/arms/*/utm/medium` | string or null | `null` | shared |  | utm_medium. |
| `/arms/*/utm/campaign` | string or null | `null` | shared |  | utm_campaign. |
| `/arms/*/utm/content` | string or null | `null` | shared |  | utm_content; appended to aff_base, else the arm id is. |
| `/arms/*/utm/term` | string or null | `null` | shared |  | utm_term. |

- `/arms/*/id`: Synthetic example: `"launch-a"`.
- `/arms/*/channel`: Synthetic example: `"mastodon-main"`.
<!-- /generated:config-fields -->

## Assets

<!-- generated:config-assets -->
| Asset | Path | Format | Required | Description |
|---|---|---|---|---|
| `brief` | `config/brief.json` | text | no | Owner notes for drafting: positioning, personas and per-channel notes. No code reads it; Claude reads it before writing copy. |
<!-- /generated:config-assets -->

## Secrets

Credential values are never versioned, here or in the companion. `secrets/providers.env` holds one
`KEY=VALUE` line per secret; a value of the form `cv://<record>/<credential>` is resolved through
the credvault package when a dispatch reads it, and the vault is the only source and recovery route.
Ambient environment variables never supply a credential. `secrets/reddit.env` is gitignored and
holds the optional Reddit reader values literally.

<!-- generated:config-secrets -->
Resolved only inside a run, first present source first; never printed.

| Secret | Sources in Order | Description |
|---|---|---|
| `discord_bot_token` | `node:provider-credentials#PROMO_DISCORD_BOT_TOKEN` | Bot token of a dedicated promotion bot on your own Discord server. |
| `discord_announce_channel` | `node:provider-credentials#PROMO_DISCORD_ANNOUNCE_CHANNEL_ID` | Numeric id of the announce channel the bot posts to. |
| `mastodon_token` | `node:provider-credentials#PROMO_MASTODON_TOKEN` | Mastodon app access token with write:statuses. |
| `bluesky_app_password` | `node:provider-credentials#PROMO_BLUESKY_APP_PASSWORD` | Bluesky app password for the handle in providers /bluesky/handle. |
| `reddit_client_id` | `node:reader-credentials#REDDIT_CLIENT_ID` | Reddit script-app client id for the read-only participation reader. |
| `reddit_client_secret` | `node:reader-credentials#REDDIT_CLIENT_SECRET` | Reddit script-app client secret. |
| `reddit_username` | `node:reader-credentials#REDDIT_USERNAME` | Reddit account the reader authenticates as. |
| `reddit_password` | `node:reader-credentials#REDDIT_PASSWORD` | Password of that Reddit account. |
| `reddit_user_agent` | `node:reader-credentials#REDDIT_USER_AGENT` | User agent Reddit requires for API reads. |
<!-- /generated:config-secrets -->

## Environment

<!-- generated:config-env -->
| Variable | Type | Description |
|---|---|---|
| `PROMO_NOTIFIER_PY` | string | Path of the Discord notifier script used for alerts; default ~/.local/notifier.py. |
| `PROMO_REMINDER_PY` | string | Path of schedule-reminder's reminder.py used by plan; default ~/.local/schedule-reminder/reminder.py. |
| `SCHEDULE_RELAY_PY` | string | Path of the schedule-reminder relay used for alerts when set. |
| `CLAUDE_MACHINE_ID` | string | This machine's fixed id; names the per-machine event and preview lanes. Required for dispatch. |
| `CLAUDE_MACHINE_ROLE` | string | primary or secondary; a secondary machine refuses scheduled work. |
<!-- /generated:config-env -->

## Versions

To upgrade a companion after a release, run
`python skills/promotion-assistant/scripts/config_cli.py migrate`, read the plan, then rerun it with
`--apply` (a companion from before schema 1 also needs `--previous-release <the installed release>`),
regenerate the companion README and commit in the companion. The plan never prints values. Migration 1 moves keys that no code
reads into `config/brief.json` unchanged; YAML copy and audience files are not read any more, so
convert them to JSON first.

<!-- generated:config-versions -->
- Schema 1 (transform): Adopt config.schema.json: product, registry rows with their channel policies, audiences, campaigns and the non-secret runtime.env values move under config/; keys no code reads move to config/brief.json.
- Schema 2 (transform): Adopt layout.json: config keeps its documents (campaigns move to config/campaigns/), credential bindings move to secrets/providers.env, runtime records move from metrics/ and compliance/ to data/, runbooks and the retired compliance policy move to notes/, and setup leftovers are deleted.
<!-- /generated:config-versions -->
