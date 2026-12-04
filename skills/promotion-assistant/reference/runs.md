# Reviewed Runs, Delivery and Recovery

Load before `run`, `run --resume`, `prep` or `record-post`, and whenever an item is `uncertain`.

## Review

Addressed channels select `audiences.segments[arm.segment]`, with `recipient` and ISO country
`recipient_country` on every row. Suppression and duplicate lookup use a separate normalized key;
the selected recipient's case and tag are preserved for transport. Equivalent aliases collapse to
the first selected address; conflicting non-address metadata blocks. Owned broadcasts declare
`audience_mode: "owned_broadcast"` and an explicit `destination`; they review one destination and
need no audience segment. `--channel` scope applies to both `run` and `prep`.

The latest consent-ledger row wins. Explicit withdrawal always blocks, and EU/EEA recipients need a
current lawful basis. Every dispatch and resume reloads consent and suppression. Dry logs keep the
full payload and eligibility for blocked and eligible destinations.

## Run and Resume

`run --campaign C --run-id ID` exclusively creates a durable run (`ID` is lowercase letters,
digits, `-` and `_`; the default is `run-<hex>`); an existing ID requires `--resume`. Resume uses the frozen arm, payloads and destination set, rejects scope changes, and
never expands a changed audience file. Each item is durably marked uncertain before its provider
is called. A matching sent receipt needs a remote message ID. Missing, mismatched or ambiguous
replies stay uncertain; the default reconciler reports unknown and does not resend. Only matching
proof that an action was not applied permits retry with the same key. A stale run lock after a hard
process kill needs operator inspection before removal.

Results include `run_id`, `status`, `counts` and `items`. Uniform item status becomes the run
status; mixed results are `uncertain` if any item is uncertain, otherwise `partial`. CLI `run`
exits zero only for `complete` or `simulated`. Successful `prep` is `prepared`, which is not
delivery.

## Owned-Account Identity

Mastodon and Bluesky runs freeze `account_handle` and `destination` and pass both to the provider.

- **Mastodon**: `account_handle` is the reviewed local username or full `username@host`; the
  destination is that account's HTTPS profile URL or full `username@host`, and
  `PROMO_MASTODON_INSTANCE` is the HTTPS origin of that profile. Before posting, the adapter calls
  `accounts/verify_credentials` and compares the token owner's ID, username, account and profile
  with the reviewed intent; the post response must name the same account and instance.
- **Bluesky**: `account_handle` is the reviewed handle or DID; the destination is that handle, DID
  or `https://bsky.app/profile/` URL. `PROMO_BLUESKY_HANDLE` must match a reviewed handle before
  authentication, the session must prove that handle and repository, and the returned post URI must
  name the same repository and the post collection.

Receipts keep the observed identity. An identity preflight failure records proof that nothing was
published and can be retried in the same run once credentials are fixed. After publication is
attempted, incomplete or inconsistent response identity stays uncertain and never triggers an
automatic duplicate. These checks add no authorization path: both live switches and compliance
review still apply.

## Manual Preparation

`prep` validates the complete generated copy before recording a prepared decision.
`record-post --arm-id` records an explicit human choice without a fabricated propensity;
`--decision-id` links the actual prepared stochastic choice. Human choices are not input for
stochastic off-policy estimation.
