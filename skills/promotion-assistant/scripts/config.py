#!/usr/bin/env python3
"""L0 configuration view (product-agnostic) over the generated loader.

config.schema.json at the repository root defines every setting; skill_config.py (generated) finds
the PRIVATE companion through fleet_guards.runtime, validates it, fills defaults and freezes it.
This module adapts that view to the engine: product, channels with their throttle policy,
audiences, campaigns, and the provider bindings a dispatch needs. Credentials are declared secrets
read from the companion's secrets/providers.env; a cv:// value is resolved through the credvault library at
the moment of use, so the file holds references, not credentials. Live authorization remains a
separate process-local gate. CONFIG.md describes every field.
"""
from __future__ import annotations

import os
import secrets as _secrets
import sys
from pathlib import Path

from . import skill_config as sc
from .private_storage import check

SKILL = "promotion-assistant"
REPO = Path(__file__).resolve().parents[3]
SECRET_ENV = {"discord_bot_token": "PROMO_DISCORD_BOT_TOKEN",
              "discord_announce_channel": "PROMO_DISCORD_ANNOUNCE_CHANNEL_ID",
              "mastodon_token": "PROMO_MASTODON_TOKEN",
              "bluesky_app_password": "PROMO_BLUESKY_APP_PASSWORD"}
REDDIT = {"reddit_client_id": "REDDIT_CLIENT_ID", "reddit_client_secret": "REDDIT_CLIENT_SECRET",
          "reddit_username": "REDDIT_USERNAME", "reddit_password": "REDDIT_PASSWORD",
          "reddit_user_agent": "REDDIT_USER_AGENT"}


class ConfigError(Exception):
    pass


def _plain(value):
    """A thawed copy with every None-valued key dropped, so engine lookups with a fallback
    (`.get(key, default)`) behave as they did when the key was simply absent."""
    if isinstance(value, dict):
        return {k: _plain(v) for k, v in value.items() if v is not None}
    if isinstance(value, list):
        return [_plain(v) for v in value]
    return value


def _resolve_ref(value: str, name: str) -> str:
    """One cv:// reference through the credvault library; failures never echo a value."""
    try:
        import credvault  # noqa: PLC0415
    except ImportError:
        raise ConfigError('secret %s is a cv:// reference but the credvault package is not importable; '
                          'install it with pip install -e <credvault>/python' % name) from None
    try:
        resolved = credvault.get(value).reveal()
    except Exception as exc:  # every vault failure becomes one value-free message
        raise ConfigError('secret %s: cannot resolve its cv:// reference (%s)' % (name, type(exc).__name__)) from None
    if not resolved:
        raise ConfigError('secret %s: its cv:// reference resolved to an empty value' % name)
    return resolved


class Config:
    """The effective configuration of one companion, as the engine reads it."""

    def __init__(self, loaded):
        try:
            self.root = check(loaded.root)
        except (OSError, ValueError, TypeError, RuntimeError) as exc:
            raise ConfigError(str(exc)) from exc
        self._cfg = loaded
        self._lay = None
        self.product = _plain(sc.thaw(loaded.get('product')))
        self.providers = sc.thaw(loaded.get('providers'))
        self._channels = {slug: _plain(sc.thaw(row)) for slug, row in loaded.collection('channels').items()}
        self._campaigns = {name: _plain(sc.thaw(doc)) for name, doc in loaded.collection('campaigns').items()}
        self._audiences = _plain(sc.thaw(loaded.get('audiences')))
        throttle = loaded.skill.resolve(loaded.skill.resolve(loaded.skill.schema['$defs']['channel'])['properties']['throttle'])
        self._default_throttle = {}
        loaded.skill.fill(throttle, self._default_throttle)

    def settings_errors(self):
        """Schema and cross-field checks already passed in the loader; nothing is left to report."""
        return []

    def _secret(self, name):
        """The first present source of a declared secret, or None. Never printed."""
        for source in self._cfg.skill.x['secrets'][name]['sources']:
            value = sc.read_secret_source(self._cfg.skill, self._cfg.root, source, os.environ)
            if value:
                return value
        return None

    def runtime_env(self):
        """Provider bindings for one dispatch, keyed as the adapters read them; never ambient credentials."""
        result = {}
        for name, key in SECRET_ENV.items():
            value = self._secret(name)
            if value is None:
                continue
            if value.startswith('<'):
                raise ConfigError('selected secrets/providers.env is invalid: unconfigured resource %s' % key)
            result[key] = _resolve_ref(value, name) if value.startswith('cv://') else value
        email = self.providers.get('email')
        if email:
            helper = Path(email['helper']).expanduser()
            result['PROMO_SEND_GMAIL'] = str(helper if helper.is_absolute() else self.root / helper)
        if self.providers['discord']['allow_embed']:
            result['PROMO_DISCORD_ALLOW_EMBED'] = '1'
        if self.providers.get('mastodon'):
            result['PROMO_MASTODON_INSTANCE'] = self.providers['mastodon']['instance']
        if self.providers.get('bluesky'):
            result['PROMO_BLUESKY_HANDLE'] = self.providers['bluesky']['handle']
        return result

    def reddit_credentials(self):
        """All five Reddit reader values from secrets/reddit.env, or {} when any is missing."""
        creds = {key: self._secret(name) for name, key in REDDIT.items()}
        return creds if all(creds.values()) else {}

    # --- product-level gates ---
    @property
    def send_mode(self) -> str:
        return self.product['send_mode']

    @property
    def aff_base(self) -> str:
        return self.product['aff_base']

    @property
    def banned_claims(self) -> list:
        return list(self.product['banned_claims'])

    @property
    def display_name(self) -> str:
        return self.product.get('display_name') or self.product['name']

    # --- channels ---
    def channels(self) -> list:
        return [{'slug': slug, **{k: v for k, v in row.items() if k != 'throttle'}}
                for slug, row in self._channels.items()]

    def channel(self, slug: str) -> dict | None:
        row = self._channels.get(slug)
        return None if row is None else {'slug': slug, **{k: v for k, v in row.items() if k != 'throttle'}}

    def live_authorize_token(self, slug: str) -> str | None:
        """The expected PROMO_LIVE_AUTHORIZED_<CH> value, when the channel references one.

        Unset -> None (existence-only, the documented default). A reference that resolves to nothing
        yields an unguessable value, so the gate stays closed instead of weakening."""
        ref = (self._channels.get(slug) or {}).get('live_authorize_token')
        if not ref:
            return None
        value = sc.read_secret_source(self._cfg.skill, self._cfg.root, ref, os.environ)
        return value or _secrets.token_hex(32)

    def policy(self, slug: str) -> dict:
        row = self._channels.get(slug)
        return dict(row['throttle']) if row else dict(self._default_throttle)

    def copy(self, campaign: str) -> list:
        return list((self._campaigns.get(campaign) or {}).get('arms', []))

    def audiences(self) -> dict:
        return self._audiences

    # Runtime DATA lives in the PRIVATE companion at the paths layout.json gives each address.
    def store(self, address, **params) -> Path:
        """The checked companion path of one file node, e.g. store('runs', run=ID)."""
        try:
            return self._checked(self._layout().path(address, **params))
        except (OSError, ValueError, TypeError, RuntimeError) as exc:
            raise ConfigError(str(exc)) from exc

    def lanes(self, address) -> Path:
        """The directory of a collection, such as the per-machine lanes of 'events'."""
        try:
            node = self._layout().node(address)
            return self._checked(self._layout().place_root(node.place, check=False) / node.dir)
        except (OSError, ValueError, TypeError, RuntimeError) as exc:
            raise ConfigError(str(exc)) from exc

    def events_dir(self) -> Path:
        return self.lanes('events')

    def _checked(self, path) -> Path:
        path = check(path)
        if not path.is_relative_to(self.root):
            raise ValueError('runtime path escapes selected config root')
        return path

    def _layout(self):
        if self._lay is None:
            from fleet_guards.runtime import layout
            self._lay = layout(source_root=REPO, companion=self.root)
        return self._lay


def load(explicit: str | None = None) -> Config:
    """The selected companion's configuration: --config/--config-dir, else PROMOTION_ASSISTANT_CONFIG,
    else the proven sibling promotion-assistant-config. Every failure is one ConfigError naming the fix."""
    try:
        return Config(sc.load_config(__file__, config_dir=explicit))
    except sc.ConfigProblem as exc:
        raise ConfigError(str(exc)) from exc


def find_config_dir(explicit: str | None = None) -> Path:
    return load(explicit).root


if __name__ == "__main__":
    try:
        cfg = load(sys.argv[1] if len(sys.argv) > 1 else None)
    except ConfigError as e:
        print("CONFIG ERROR:", e)
        raise SystemExit(2)
    print("config root :", cfg.root)
    print("product     :", cfg.product.get("name"))
    print("send_mode   :", cfg.send_mode)
    print("channels    :", [c.get("slug") for c in cfg.channels()])
