# L3, Compliance + throttle (fail-closed) and the dry-run exit

## Compliance Gate (`scripts/compliance.py`)
Returns `(ok, reasons)`; `dispatch()` rejects on any reason, there is no warn-and-send path.
- **CAN-SPAM** (email): real From/Reply-to, non-deceptive subject, real physical postal address,
  functional unsubscribe.
- **GDPR/PECR/CASL**: EU/EEA recipients must have a lawful basis in `data/compliance/consent.jsonl`.
- **Suppression** (`data/compliance/suppression.csv`): unsub + hard-bounce + complaint, checked every send,
  unsub recorded immediately and permanently.
- **Banned claims**: product `banned_claims` substrings rejected anywhere in subject/body.

## Throttle (`scripts/throttle.py`, per Account × Platform × Action)
- **token-bucket + AIMD**: friction-free → multiplicative-then-geometric growth; 429/warning/forced
  re-auth → cap ×0.5 + cooldown. Capacity = ~50-70% of the observed safe value, never a vendor number.
- **warmup state machine**: browse→like→follow_comment→nonpromo_post→normal; level-skipping forbidden;
  fresh accounts default to the full 14-day curve.
- **humanize**: lognormal inter-action jitter and `work_window`.

### Shared Admission

Production dispatch reserves capacity in the companion's shared throttle state before any provider
effect. The reservation identity binds account, platform, action and the full frozen payload;
reusing an identity with different intent fails. A safe retry can reuse its same-period
reservation, but current pacing and cooldown still apply, and an old-period reservation cannot
bypass a new daily cap. Malformed existing state stops admission. A 429 persists the account
cooldown before the next item, while the affected item stays uncertain; failure to persist the
cooldown stops the run.

The current `day_cap` is a hard admission ceiling, including retries. Lowering it keeps the current
period and its consumed quota; zero disables admission immediately; raising it adds no tokens
before the next normal refill. AIMD capacity is separate: refill uses the lower of the learned
capacity and the current policy limit. Legacy buckets without consumption metadata keep their
period and learned capacity but wait for a normal refill before admitting another request.

## The Dry-Run Exit (`scripts/dispatch.py`, the One Outbound Function)
fail-closed: real egress requires product `send_mode=="live"` **AND** env
`PROMO_LIVE_AUTHORIZED_<CHANNEL>`. Missing either → SIMULATE: run the full pipeline (compliance →
throttle), write an `event_type=simulated` row + a `data/previews/<machine-id>.jsonl` record (would-send content +
estimated recipients), and perform ZERO network egress. So the metrics stream + bandit train with no
real outreach. **Going live is per-channel and deliberate**, see the companion's
the companion's `notes/runbooks/live-authorize.md` and `cli.py authorize --channel <X>`.
