# promotion-assistant Design Philosophy

promotion-assistant optimizes for promotion a person can review and defend: every outreach item
is checked before it leaves, every result is attributed to the choice that produced it, and the
optimizer learns only from observations it can identify. It accepts slower, less automated
campaigns to get that.

## What It Will Not Trade Away

- Nothing is sent unless the product is in live mode and the channel is authorized in the process.
- No dispatch skips the compliance check, and a failed check rejects the item instead of warning.
- No selfbot, stranger DM or classifier evasion is automated; a human publishes every manual-prep
  and participation post.
- No product copy, audience, runtime record or credential enters the public skill.

## Boundaries

It promotes a shipped product across channels and learns from funnel feedback. Scheduling belongs
to `schedule-reminder`, market and competitor research to `market-intel`, and a single one-off
post to the host's own workflow. It is not a way around platform rules.

## Principles

### Separate Stable Methods From Product Policy

The channel matrix, six-layer funnel, selection rule and compliance gate are reusable; caps,
audiences, copy and thresholds change with each product and platform. The public skill holds the
methods, and a PRIVATE companion selected by `--config`, `PROMOTION_ASSISTANT_CONFIG` or the
sibling companion holds the policy. Channel limits are read from each channel's `throttle` settings at
runtime, and observed rate-limit responses adjust throttling. Provider resources bind to the
selected companion on every dispatch, so switching products never inherits another product's
credentials. Rejected alternatives: platform limits hardcoded in the engine, and a copy of the
engine per product.

### Simulate by Default

Outreach reaches real people and cannot be taken back. The single `dispatch()` exit needs both
`send_mode: "live"` and `PROMO_LIVE_AUTHORIZED_<CHANNEL>`; without both it runs the whole pipeline
and writes simulated events and previews to the companion. Those records exercise orchestration;
they prove neither delivery nor conversion, which only matching provider receipts and observed
conversions do. Rejected alternative: live by default with a dry-run flag.

### Check Compliance on Every Dispatch

A reminder to add an unsubscribe link does not enforce one. Every dispatch and every resume
reloads consent and suppression and rejects an item with no physical address, no unsubscribe, a
suppressed recipient or an EU recipient without a lawful basis. Ban, spam and unsubscribe signals
are also strong negative reward, so the optimizer learns their cost, but the reward never replaces
the gate. Rejected alternatives: warn and send, and compliance left to the reward alone.

### Reconcile Uncertain Outcomes, Never Retry Blindly

A duplicate message costs more than a missed one. A run freezes each destination's payload, and
every item is marked uncertain before its provider is called. A missing or ambiguous reply stays
uncertain until reconciled; only matching proof that nothing was applied allows a retry with the
same key. Rejected alternative: automatic retry on timeout.

### Pacing Limits Density, Not Detection

A random delay changes timing, not risk. Admission uses a token bucket with AIMD backoff and a
warmup state machine that never skips a level, and jitter only spreads the actions it admits.
Throttling limits activity risk; it is not evidence that a platform approves the campaign. The
participation copilot drops anti-detection machinery entirely and paces only for courtesy.
Rejected alternatives: random delay treated as safety, and fingerprint or proxy rotation to evade
platform classifiers.

### Learning Is Bookkeeping

Content fatigues and platforms drift, so the bandit is a discounted Thompson Sampler rather than a
stationary one. Attribution prefers the product's own referral codes, which give channel-level
signups with no extra instrumentation. The bandit is only as good as event identity: posterior
updates and credited observation receipts commit together, so a resumed run never credits the
same observation twice. Rejected alternatives: a stationary bandit, and a reward built on
engagement or email opens instead of clicks, replies and conversions.

### Reuse Neighboring Engines Through Their Interfaces

Scheduling, alerts and mail delivery have their own engines. Calling their supported interfaces
keeps one copy of their state: the `schedule-reminder` CLI and never its database, the configured
Discord relay for alerts, and an email helper implementing the `reviewed-email-v1` contract.
Rejected alternatives: reimplementing scheduling or mail transport, and reading another tool's
storage directly.

### Gaps Are Explicit

A channel with no compliant automated transport is registered as a deferred gap or prepared for a
human to post, and `channels list` reports implementation and configuration separately. Rejected
alternative: silently skipping a channel the plan names.
