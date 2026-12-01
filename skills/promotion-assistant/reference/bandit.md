# L5, Decision Layer (Thompson Sampling, Non-Stationary)

`scripts/bandit.py`, Beta-Bernoulli Thompson Sampling with discounting.

## Selection

- Each arm keeps `Beta(α,β)`; the bandit samples every arm and picks the argmax. Reward updates
  α+=r, β+=1-r. Arms start coarse (channel × a few copy variants).
- Before sampling, each round decays α/β toward the prior by `γ≈0.9-0.99`, so the policy never
  locks onto a stale optimum (content fatigue, platform change, seasonality).
- Every decision logs `propensity_p` + `policy_version`, so the decision log stays usable for
  off-policy estimation.
- Delayed conversions: an arm still inside `conversion_window` is censored, not penalized
  ([metrics.md](metrics.md)).

A reportable "this copy is truly better" causal claim needs a fixed or sequential A/B test with
always-valid p-values, never a fixed-sample A/B test with peeking. The bandit is for continuous
optimization only.

## Observation Accounting

Bandit posterior updates and credited observation receipts commit together. Only stable event IDs
linked to the saved run's decisions are considered; unchanged completed resumes do not train again.
New delayed observations update once. A legacy posterior without credit receipts baselines the
currently visible observations without changing its posterior, avoiding historical double credit.
Censored observations require a new linked event before reevaluation; time passing on a status-only
resume does not invent a negative outcome. Discounting occurs when a new decision group is credited.

## Anti-Patterns

Reward that only counts clicks and likes and never penalizes ban/spam learns to spam (the reward's
strong negatives guard this). A stationary bandit in a non-stationary world (discounting guards
this). A decision without a propensity (`events.validate_event` rejects it).
