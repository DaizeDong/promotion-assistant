"""Schema 0 -> 1: move a legacy companion into config.schema.json.

Legacy layout: product.json, registry.json (channels[] rows), channels/<slug>/policy.json,
audiences.json, copy/<campaign>.json (a list of arms) and runtime.env (credential references plus
four non-secret values). Declared keys move to their schema home; every key no code reads moves,
value unchanged, to config/brief.json so nothing the owner wrote is lost. runtime.env keeps only
the declared secret keys. Pure: it reads the parsed tree and returns the new tree; it never prints
or resolves a value.
"""
import copy
import re

import skill_config as sc

SECRET_KEYS = ("PROMO_DISCORD_BOT_TOKEN", "PROMO_DISCORD_ANNOUNCE_CHANNEL_ID",
               "PROMO_MASTODON_TOKEN", "PROMO_BLUESKY_APP_PASSWORD")
MOVED_KEYS = {"PROMO_SEND_GMAIL": ("email", "helper"), "PROMO_DISCORD_ALLOW_EMBED": ("discord", "allow_embed"),
              "PROMO_MASTODON_INSTANCE": ("mastodon", "instance"), "PROMO_BLUESKY_HANDLE": ("bluesky", "handle")}
PRODUCT_KEYS = ("name", "enabled", "send_mode", "aff_base", "from_addr", "value_props", "banned_claims")
PARTICIPATION_KEYS = ("pain_points", "category", "competitors")
CHANNEL_KEYS = ("platform", "transport", "account_handle", "enabled", "audience_mode", "destination",
                "email_helper_contract")
STAGES = ("browse", "like", "follow_comment", "nonpromo_post", "normal")
THROTTLE_KEYS = ("day_cap", "min_gap_sec", "max_growth_mult")
GROUP_KEYS = {"backoff": ("factor", "cooldown_h"), "rampup": ("stable_days", "factor")}
ARM_KEYS = ("id", "channel", "segment", "action", "hook", "body")
UTM_KEYS = ("source", "medium", "campaign", "content", "term")
REF = re.compile(r"^(env:[A-Z][A-Z0-9_]*|artifact:[a-z0-9]+([-_][a-z0-9]+)*(#[A-Za-z0-9_.-]+)?)$")
RETIRED = {"product.json": ("schema_version",), "registry.json": ("schema_version", "spec_version", "product")}


def conflict(message):
    raise sc.ConfigError("migration 0001: " + message)


def split(source, keys):
    """(declared, rest) of a dict by key list."""
    return ({k: copy.deepcopy(v) for k, v in source.items() if k in keys},
            {k: copy.deepcopy(v) for k, v in source.items() if k not in keys})


def env_lines(text):
    """[(line, key or None, value or None)] of a runtime.env text, parsed as the legacy reader did."""
    out = []
    for raw in text.splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            out.append((raw, None, None))
            continue
        key, sep, value = line.partition("=")
        key, value = key.strip(), value.strip()
        if not sep:
            conflict("runtime.env has a line without '='; fix it in the companion and rerun")
        if len(value) >= 2 and value[0] in "\"'" and value[-1] == value[0]:
            value = value[1:-1]
        out.append((raw, key, value))
    return out


def migrate(tree, ctx):
    tree = dict(tree)
    brief = {}
    product = tree.pop("product.json", None)
    if not isinstance(product, dict):
        conflict("product.json is missing or not an object")
    registry = tree.pop("registry.json", None)
    registry = {"channels": []} if registry is None else registry
    if not isinstance(registry, dict) or not isinstance(registry.get("channels", []), list):
        conflict("registry.json must be an object with a channels list")

    # product
    kept, rest = split(product, PRODUCT_KEYS)
    for key in RETIRED["product.json"]:
        rest.pop(key, None)
    if "product" in rest:
        kept["display_name"] = rest.pop("product")
    compliance = rest.pop("compliance", {})
    if not isinstance(compliance, dict):
        conflict("product.json compliance must be an object")
    comp_kept, comp_rest = split(compliance, ("physical_address", "unsubscribe_url"))
    if comp_kept:
        kept["compliance"] = comp_kept
    if comp_rest:
        rest["compliance"] = comp_rest
    part_kept, rest = split(rest, PARTICIPATION_KEYS)
    if part_kept:
        kept["participation"] = part_kept
    tree["config/product.json"] = kept
    if rest:
        brief["product"] = rest

    # channels: registry rows joined with their policy files
    policies = {}
    for rel in [p for p in tree if re.fullmatch(r"channels/[^/]+/policy\.json", p)]:
        policies[rel.split("/")[1]] = tree.pop(rel)
    reg_rest = {k: v for k, v in registry.items() if k not in RETIRED["registry.json"] + ("channels",)}
    if reg_rest:
        brief["registry"] = reg_rest
    seen = set()
    for row in registry.get("channels", []):
        slug = row.get("slug") if isinstance(row, dict) else None
        if not isinstance(slug, str) or not slug or slug in seen or "/" in slug:
            conflict("registry.json channels need unique nonempty slugs")
        seen.add(slug)
        kept, rest = split({k: v for k, v in row.items() if k != "slug"}, CHANNEL_KEYS)
        if "warmup_state" in rest:
            label = rest.pop("warmup_state")
            kept["warmup_state"] = label if label in STAGES else "browse"
            if label not in STAGES:
                rest["warmup_label"] = label
        if "live_authorize_token" in rest:
            token = rest.pop("live_authorize_token")
            if token not in (None, "") and not (isinstance(token, str) and REF.match(token)):
                conflict("a registry row holds a literal live_authorize_token; put the value in runtime.env "
                         "under a new key, set the field to artifact:runtime_bindings#<KEY>, commit and rerun")
            if token not in (None, ""):
                kept["live_authorize_token"] = token
        policy = policies.pop(slug, None) or {}
        if not isinstance(policy, dict):
            conflict("a channel policy is not an object")
        throttle, prest = split(policy, THROTTLE_KEYS + tuple(GROUP_KEYS))
        for group, keys in GROUP_KEYS.items():
            if group in throttle:
                if not isinstance(throttle[group], dict):
                    conflict("a channel policy %s is not an object" % group)
                throttle[group], extra = split(throttle[group], keys)
                if extra:
                    prest[group] = extra
        for key in ("banned_claims", "physical_address"):
            if key in prest:
                conflict("a channel policy sets %s; per-channel values are no longer read. Move it into "
                         "product.json, delete it from the policy, commit and rerun" % key)
        kept["throttle"] = throttle
        if prest:
            rest["policy"] = prest
        tree["config/channels/%s.json" % slug] = kept
        if rest:
            brief.setdefault("channels", {})[slug] = rest
    if policies:
        conflict("channels/*/policy.json exists for a slug registry.json does not list; register it or delete it")

    # audiences
    audiences = tree.pop("audiences.json", None)
    if audiences is not None:
        if not isinstance(audiences, dict):
            conflict("audiences.json must be an object")
        kept, rest = split(audiences, ("segments",))
        if kept:
            tree["config/audiences.json"] = kept
        if rest:
            brief["audiences"] = rest

    # campaigns
    for rel in [p for p in tree if re.fullmatch(r"copy/[^/]+\.json", p)]:
        name = rel[len("copy/"):-len(".json")]
        arms = tree.pop(rel)
        if not isinstance(arms, list) or any(not isinstance(a, dict) for a in arms):
            conflict("a copy file must be a list of arms")
        out = []
        for arm in arms:
            kept, rest = split(arm, ARM_KEYS)
            utm = rest.pop("utm", {})
            if not isinstance(utm, dict):
                conflict("an arm's utm must be an object")
            kept["utm"], utm_rest = split(utm, UTM_KEYS)
            if utm_rest:
                rest["utm"] = utm_rest
            out.append(kept)
            if rest:
                brief.setdefault("campaigns", {}).setdefault(name, {})[str(arm.get("id"))] = rest
        tree["config/copy/%s.json" % name] = {"arms": out}

    # runtime.env: secret keys stay, non-secret values move to providers
    providers = {}
    text = tree.get("runtime.env")
    if isinstance(text, str):
        lines, pending = [], []
        for raw, key, value in env_lines(text):
            if key is None:
                pending.append(raw)
                continue
            if key in SECRET_KEYS:
                lines += pending + [raw]
            elif key in MOVED_KEYS:
                if value.startswith("cv://"):
                    conflict("runtime.env %s holds a vault reference; it is not a secret. Put its literal "
                             "value there, commit and rerun" % key)
                group, field = MOVED_KEYS[key]
                providers.setdefault(group, {})[field] = bool(value) if field == "allow_embed" else value
            else:
                conflict("runtime.env has the undeclared key %s; remove it, commit and rerun" % key)
            pending = []  # a moved key takes the comment block above it along
        lines += pending
        while lines and not lines[-1].strip():
            lines.pop()
        tree["runtime.env"] = "\n".join(lines) + "\n" if lines else ""
    if providers:
        tree["config/providers.json"] = providers
    if brief:
        tree["config/brief.json"] = brief
    return tree
