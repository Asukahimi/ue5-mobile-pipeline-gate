"""Remote Control HTTP client for live UE5 Editor tier switching & Agent/MCP integration.

Requires the UE5 'RemoteControl' plugin enabled (default port 30010).
Allows external Agent Harness or CLI scripts to switch Mobile tiers and run console
commands inside a live running Unreal Editor instance without restarting.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import requests

REPO_ROOT = Path(__file__).resolve().parent.parent


def ue_console(command: str, host: str = "http://127.0.0.1:30010") -> dict:
    payload = {
        "objectPath": "/Script/Engine.Default__KismetSystemLibrary",
        "functionName": "ExecuteConsoleCommand",
        "parameters": {"WorldContextObject": None, "Command": command},
    }
    resp = requests.put(f"{host}/remote/object/call", json=payload, timeout=5)
    resp.raise_for_status()
    return resp.json()


def apply_tier_remote(profile_name: str, profiles_path: Path, host: str = "http://127.0.0.1:30010") -> None:
    data = json.loads(profiles_path.read_text(encoding="utf-8"))["profiles"]
    if profile_name not in data:
        raise KeyError(f"Unknown tier '{profile_name}'. Available: {list(data.keys())}")
    cfg = data[profile_name]
    for cvar, val in cfg["cvars"].items():
        cmd = f"{cvar} {val}"
        ue_console(cmd, host=host)
        print(f"[RemoteUE] Executed: {cmd}")
    print(f"[RemoteUE] Active tier switched to {profile_name} ({cfg['label']})")


def main() -> int:
    parser = argparse.ArgumentParser(description="Switch UE5 Mobile Tier via Remote Control HTTP API")
    parser.add_argument("--tier", required=True, choices=["PC_High", "Mobile_High", "Mobile_Mid", "Mobile_Low"])
    parser.add_argument("--host", default="http://127.0.0.1:30010")
    parser.add_argument("--profiles", type=Path, default=REPO_ROOT / "config" / "mobile_device_profiles.json")
    args = parser.parse_args()
    try:
        apply_tier_remote(args.tier, args.profiles, host=args.host)
    except requests.RequestException as exc:
        print(f"[ERROR] 无法连接 UE5 Remote Control ({args.host})，请确认 UE5 编辑器已打开并启用 RemoteControl 插件: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
