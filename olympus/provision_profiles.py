"""Materialize restricted Olympus profiles through Hermes's native archive importer.

Run explicitly as the authorized host operator. No profile cloning, gateway
creation, credential distribution, model calls, retries or source upgrades occur.
"""

import io
import json
import os
from pathlib import Path
import site
import subprocess
import sys
import tarfile
import tempfile

from .profile_bundle import render_profile_files


def main():
    os.environ["HERMES_DISABLE_LAZY_INSTALLS"] = "1"
    native = Path("/opt/hermes")
    native_site = native / ".venv/lib" / f"python{sys.version_info.major}.{sys.version_info.minor}" / "site-packages"
    if not native_site.is_dir():
        raise RuntimeError("Run with the installed Hermes interpreter")
    sys.path.insert(0, str(native))
    site.addsitedir(str(native_site))
    from hermes_cli.config import load_config
    from hermes_cli.profile_model_seed import launch_model_seed
    from hermes_cli.platforms import PLATFORMS
    from hermes_cli.profiles import get_profile_dir
    from hermes_cli.tools_config import CONFIGURABLE_TOOLSETS, _get_platform_tools, _get_plugin_toolset_keys
    from toolsets import TOOLSETS

    root = Path(__file__).resolve().parents[1]
    declarations = json.loads((root / "config/runtime/profiles.json").read_text())
    seed = launch_model_seed(load_config())
    disabled = sorted({item[0] for item in CONFIGURABLE_TOOLSETS} | set(TOOLSETS) | _get_plugin_toolset_keys())
    companion = (root / "config/runtime/ROLE_CONTRACT.md").read_text()
    prepared = []
    # Preflight every intended profile before creating any of them.
    for profile in declarations["profiles"].values():
        destination = get_profile_dir(profile["name"])
        if destination.parent != Path("/opt/hermes-state/profiles") or destination.is_symlink():
            raise RuntimeError("Unexpected native profile destination")
        files = render_profile_files(profile, seed, list(PLATFORMS), disabled,
                                     (root / profile["source_contract"]).read_text(), companion)
        cfg = json.loads(files["config.yaml"])
        if any(_get_platform_tools(cfg, platform) for platform in PLATFORMS):
            raise RuntimeError("Effective native tools are not empty")
        if destination.exists():
            for name in ("config.yaml", "SOUL.md", "AGENTS.md", "olympus-identity.json", ".env"):
                if not (destination / name).is_file() or (destination / name).read_text() != files[name]:
                    raise RuntimeError("Existing Olympus profile differs; no overwrite permitted")
        prepared.append((profile["name"], destination, files))

    report = []
    with tempfile.TemporaryDirectory(prefix="olympus-profiles-", dir=os.environ["TMPDIR"]) as tmp:
        for name, destination, files in prepared:
            created = not destination.exists()
            if created:
                archive = Path(tmp) / (name + ".tar.gz")
                directories = {name}
                for rel in files:
                    parent = Path(name) / Path(rel).parent
                    while str(parent) != ".":
                        directories.add(parent.as_posix())
                        parent = parent.parent
                with tarfile.open(archive, "w:gz") as tar:
                    for folder in sorted(directories, key=lambda value: (value.count("/"), value)):
                        item = tarfile.TarInfo(folder)
                        item.type, item.mode = tarfile.DIRTYPE, 0o700
                        tar.addfile(item)
                    for rel, text in files.items():
                        data = text.encode()
                        item = tarfile.TarInfo(name + "/" + rel)
                        item.size, item.mode = len(data), 0o600
                        tar.addfile(item, io.BytesIO(data))
                env = dict(os.environ, HERMES_DISABLE_LAZY_INSTALLS="1")
                result = subprocess.run([str(native / "bin/hermes"), "profile", "import", str(archive), "--name", name],
                                        capture_output=True, text=True, timeout=90, env=env)
                if result.returncode:
                    raise RuntimeError("Native profile import failed; partial profiles retained for inspection")
            for rel, expected in files.items():
                if (destination / rel).read_text() != expected:
                    raise RuntimeError("Native profile readback differs")
            if (destination / "auth.json").exists() or (destination / "gateway.pid").exists():
                raise RuntimeError("Unexpected cloned credentials or dedicated gateway")
            report.append({"profile": name, "created": created, "native_tools": [],
                           "credential_copy": False, "gateway_created": False, "readback": "passed"})
    print(json.dumps({"profiles": report}, indent=2))


if __name__ == "__main__":
    main()
