# L4, Metrics: funnel, attribution, reward (event sourcing)

`scripts/events.py` is the append-only source of truth (`metrics/events.jsonl.d/<machine-id>.jsonl`, one lane per machine, merged on read); `scripts/metrics.py`
computes everything else as a re-computable VIEW, so weights stay hot-swappable.

## Six-Layer Funnel (Blast and Precision Unified)
`L1 sent → L2 delivered → L3 view/open → L4 engage(like+comment+share+reply) → L5 click →
L6 conversion`, each with absolute count + rate, tagged channel/account/campaign/arm/segment.
**Negatives are first-class**: bounce/complaint/unsub/blocked/ratelimited/shadowban.

## Attribution
Prefer the product's own ref system (`register?aff=<code>`) → channel-level signup attribution with no
extra tracking. Fall back to a UTM taxonomy (`utm_source/medium/campaign/content=arm/term=segment`).
Store only raw touch events; the attribution model (default last-non-direct-touch) is a consumer-side
view and re-computable.

## Reward (Multi-Objective, Anti-Goodhart)
`reward = Σ(metric × weight × sign)` from a hot-swappable `reward_config`. **Strong negatives**
(ban/spam/unsub/complaint) make the bandit learn to avoid compliance red-lines instead of maximizing
raw engagement. **Delayed conversions**: an arm with no conversion yet but still inside
`conversion_window` is CENSORED (not a negative) so slow-but-high-quality channels aren't
under-rewarded.

## Propensity and Shadowban
Every bandit decision stores `propensity_p` + `policy_version` (off-policy de-biasing needs them).
A `shadowban` event, recorded when the operator or an alert detects one, feeds a strong negative
reward; move the account to cooldown or engage-only until it recovers.


Observation credit and resume accounting: [bandit.md](bandit.md#observation-accounting).
