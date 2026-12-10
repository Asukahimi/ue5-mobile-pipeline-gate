"""Install standalone MobilePipelineGate plugin into any UE5 project."""

from __future__ import annotations

import argparse
import json
import shutil
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
PLUGIN_SRC = REPO_ROOT / "plugin" / "MobilePipelineGate"
CFG_SRC = REPO_ROOT / "config"


def sync_embedded_config() -> None:
    dst_cfg = PLUGIN_SRC / "Config"
    dst_cfg.mkdir(parents=True, exist_ok=True)
    for f in CFG_SRC.glob("*.json"):
        shutil.copy2(f, dst_cfg / f.name)


def install_to_project(uproject_path: Path) -> None:
    sync_embedded_config()
    proj_dir = uproject_path.parent
    dst_plugin = proj_dir / "Plugins" / "MobilePipelineGate"
    if dst_plugin.exists():
        shutil.rmtree(dst_plugin)
    shutil.copytree(PLUGIN_SRC, dst_plugin)
    print(f"[Install] Copied standalone plugin -> {dst_plugin}")

    data = json.loads(uproject_path.read_text(encoding="utf-8"))
    plugins = data.setdefault("Plugins", [])
    existing = {p.get("Name"): p for p in plugins if isinstance(p, dict)}
    for req in ("PythonScriptPlugin", "EditorScriptingUtilities", "MobilePipelineGate"):
        if req in existing:
            existing[req]["Enabled"] = True
        else:
            plugins.append({"Name": req, "Enabled": True})

    uproject_path.write_text(json.dumps(data, ensure_ascii=False, indent="\t") + "\n", encoding="utf-8")
    print(f"[Install] Updated plugin entries in {uproject_path}")


def main() -> int:
    parser = argparse.ArgumentParser(description="Install MobilePipelineGate UE5 plugin into a .uproject")
    parser.add_argument("--uproject", type=Path, required=True, help="Target .uproject file")
    args = parser.parse_args()
    install_to_project(args.uproject.resolve())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
