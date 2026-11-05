"""Narrow resolver for the official Hermes secrets.command extension.

Only the native source captures main() stdout. Never run this helper manually
through a terminal/logging tool: successful stdout contains a credential.
"""

import json
import os
from pathlib import Path
from urllib.parse import urlsplit

PROVIDER = "custom:omniroute-vps"
KEY_ENV = "HERMES_CUSTOM_OMNIROUTE_VPS_API_KEY"
PROFILE_ROLES = {
    "olympus-zeus": "governor", "olympus-hermes": "orchestrator",
    "olympus-apollo": "professional_delivery_owner", "olympus-athena": "research_learning_owner",
    "olympus-hestia": "personal_life_owner", "olympus-hephaestus": "systems_automation_owner",
    "olympus-prometheus": "experimentation_owner", "olympus-aphrodite": "creative_media_owner",
}


class ScopeError(PermissionError):
    """Refused without embedding any provider/credential values."""


def resolve_scoped_provider(home, *, root, requested_key, config_reader, secret_reader):
    home, root = Path(home), Path(root)
    if home.parent != root / "profiles" or home.name not in PROFILE_ROLES or home.is_symlink() or home.parent.is_symlink():
        raise ScopeError("Profile is outside the authorized provider scope")
    if requested_key not in ("", KEY_ENV):
        raise ScopeError("Only the authorized provider credential may be resolved")
    identity_path = home / "olympus-identity.json"
    if identity_path.is_symlink():
        raise ScopeError("Invalid native identity path")
    try:
        identity = json.loads(identity_path.read_text(encoding="utf-8"))
        if identity.get("name") != home.name or identity.get("role") != PROFILE_ROLES[home.name]:
            raise ScopeError("Native identity differs from the authorized role")
        paths = (root / "config.yaml", home / "config.yaml", root / ".env")
        if any(path.is_symlink() for path in paths):
            raise ScopeError("Indirect credential/configuration sources are refused")
        default_cfg, profile_cfg = config_reader(paths[0]), config_reader(paths[1])
        endpoints = []
        for cfg in (default_cfg, profile_cfg):
            if cfg.get("model", {}).get("provider") != PROVIDER:
                raise ScopeError("Native provider reference changed")
            entry = cfg.get("providers", {}).get("omniroute-vps", {})
            if entry.get("key_env") != KEY_ENV or any(entry.get(field) for field in ("api_key", "token", "password", "secret")):
                raise ScopeError("Only the authorized credential reference is allowed")
            endpoint = entry.get("api")
            parsed = urlsplit(endpoint) if isinstance(endpoint, str) else None
            if parsed is None or parsed.scheme != "https" or not parsed.hostname or parsed.username is not None or parsed.password is not None:
                raise ScopeError("Provider requires an unchanged HTTPS endpoint")
            endpoints.append(endpoint)
        if endpoints[0] != endpoints[1]:
            raise ScopeError("Profile/default provider endpoint differs")
        # Source of truth remains the existing default entry, not a copied file.
        value = secret_reader(paths[2]).get(KEY_ENV)
        if not isinstance(value, str) or not value or not value.isascii() or any(char in value for char in "\r\n\x00") or value != value.strip() or (len(value) >= 2 and value[0] in "\"'" and value[-1] == value[0]):
            raise ScopeError("Authorized source credential is missing or malformed")
        return {KEY_ENV: value}
    except ScopeError:
        raise
    except Exception:
        raise ScopeError("Scoped provider resolution failed") from None


def main():
    # The native CommandSource supplies this profile-local environment and captures
    # stdout, discards helper stderr, and enforces timeout/output limits.
    try:
        home = Path(os.environ.get("HERMES_HOME", ""))
        root = Path("/opt/hermes-state")
        if home.parent != root / "profiles" or home.name not in PROFILE_ROLES:
            return 1
        os.environ["HERMES_DISABLE_LAZY_INSTALLS"] = "1"
        import site
        import sys
        sys.path.insert(0, "/opt/hermes")
        site.addsitedir("/opt/hermes/.venv/lib/python3.14/site-packages")
        from hermes_cli.config import read_user_config_raw
        from agent.secret_scope import load_env_file
        result = resolve_scoped_provider(home, root=root, requested_key=os.environ.get("HERMES_SECRET_KEY", ""),
                                         config_reader=read_user_config_raw, secret_reader=load_env_file)
        # Never log this mapping. This pipe is consumed only by native secrets.command.
        sys.stdout.write(KEY_ENV + "=" + result[KEY_ENV] + "\n")
        return 0
    except Exception:
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
