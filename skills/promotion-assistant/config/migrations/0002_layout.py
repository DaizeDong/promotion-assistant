"""Schema 1 -> 2: adopt layout.json, the companion tree designed from what the skill does.

Pure renames, values untouched: campaigns move from config/copy/ to config/campaigns/, the
credential bindings from runtime.env to secrets/providers.env, and the runtime records from
metrics/ to data/ (events and previews keep one lane per machine; runs and schedule requests keep
their file names). Fixed-name files (bandit and throttle state, compliance inputs, runbooks) move
through data_moves in migrations.json, so their bytes are moved by git, not rewritten.
"""

RENAMES = (
    ("config/copy/", "config/campaigns/"),
    ("metrics/events.jsonl.d/", "data/events/"),
    ("metrics/dry-run.jsonl.d/", "data/previews/"),
    ("metrics/runs/", "data/runs/"),
    ("metrics/schedule-requests/", "data/schedules/"),
)
FILES = {"runtime.env": "secrets/providers.env"}


def target(rel):
    if rel in FILES:
        return FILES[rel]
    for old, new in RENAMES:
        if rel.startswith(old):
            name = rel[len(old):]
            if name != name.lower():
                raise ValueError("%s: file names in data/ are lowercase; rename the run and its run_id first" % rel)
            return new + name
    return None


def migrate(tree, ctx):
    out = {}
    for rel, value in tree.items():
        dest = target(rel)
        if dest is None:
            out[rel] = value
            continue
        if dest in out or (dest != rel and dest in tree):
            raise ValueError("migration target %s already exists; nothing is merged" % dest)
        out[dest] = value
    return out
