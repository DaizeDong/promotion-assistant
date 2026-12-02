"""Cross-field checks of the effective configuration; each is a pure (view) -> [message].

Declared in config.schema.json x-config checks and run by skill_config.py after validation.
"""
import re

SLUG = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")


def check_channel_slugs(view):
    """Channel slugs are file names; each must be a safe lowercase slug."""
    return ["config/channels/*.json: each file name must be a safe lowercase slug"
            for slug in (view.get("channels") or {}) if not SLUG.fullmatch(slug)]
