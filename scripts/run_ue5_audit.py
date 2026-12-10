"""Headless UE5 CI runner — invokes UnrealEditor-Cmd.exe to audit any .uproject.

Examples:
  python scripts/run_ue5_audit.py --uproject E:/Good/CRPG/CRPG.uproject --out output/crpg_audit
  python scripts/run_ue5_audit.py --uproject E:/Good/CRPG/CRPG.uproject --ci-strict
"""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
PLUGIN_PY = REPO_ROOT / "plugin" / "MobilePipelineGate" / "Content" / "Python"
DEFAULT_UE_CMD = Path(r"E:\UE_5.8\Engine\Binaries\Win64\UnrealEditor-Cmd.exe")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Run Headless UE5 Mobile Pipeline Gate Audit")
    parser.add_argument("--uproject", type=Path, required=True, help="Path to target .uproject file")
    parser.add_argument("--ue-cmd", type=Path, default=DEFAULT_UE_CMD, help="Path to UnrealEditor-Cmd.exe")
    parser.add_argument(
        "--rules",
        type=Path,
        default=REPO_ROOT / "config" / "mobile_asset_rules.json",
        help="Path to mobile_asset_rules.json",
    )
    parser.add_argument(
        "--profiles",
        type=Path,
        default=REPO_ROOT / "config" / "mobile_device_profiles.json",
        help="Path to mobile_device_profiles.json",
    )
    parser.add_argument("--scan-root", default="/Game", help="UE Content root path to scan (default: /Game)")
    parser.add_argument("--out", type=Path, default=REPO_ROOT / "output" / "ue5_audit", help="Output report directory")
    parser.add_argument("--auto-fix", action="store_true", help="Enable safe auto-fix (default: Read-Only)")
    parser.add_argument("--ci-strict", action="store_true", help="Return exit code 2 if CI Gate status is FAIL")

    args = parser.parse_args(argv)
    if not args.ue_cmd.exists():
        print(f"[ERROR] UnrealEditor-Cmd.exe not found: {args.ue_cmd}", file=sys.stderr)
        return 1
    if not args.uproject.exists():
        print(f"[ERROR] .uproject not found: {args.uproject}", file=sys.stderr)
        return 1

    args.out.mkdir(parents=True, exist_ok=True)

    # Also export DefaultDeviceProfiles.ini into the output bundle
    sys.path.insert(0, str(PLUGIN_PY))
    from ue_profile_switcher import generate_device_profiles_ini

    ini_path = generate_device_profiles_ini(args.profiles, args.out / "DefaultDeviceProfiles.ini")
    print(f"[MobilePipelineGate] Exported UE5 DeviceProfiles INI: {ini_path}")

    env = os.environ.copy()
    env["PYTHONPATH"] = str(PLUGIN_PY) + (os.pathsep + env["PYTHONPATH"] if env.get("PYTHONPATH") else "")
    env["MPG_RULES_PATH"] = str(args.rules.resolve())
    env["MPG_OUTPUT_DIR"] = str(args.out.resolve())
    env["MPG_SCAN_ROOT"] = args.scan_root
    env["MPG_AUTO_FIX"] = "1" if args.auto_fix else "0"
    env["MPG_PROJECT_LABEL"] = args.uproject.stem

    validator_script = PLUGIN_PY / "ue_asset_validator.py"
    cmd = [
        str(args.ue_cmd),
        str(args.uproject.resolve()),
        f"-ExecutePythonScript={validator_script.resolve()}",
        "-stdout",
        "-unattended",
        "-nopause",
        "-nosplash",
        "-NullRHI",
    ]
    print(f"[MobilePipelineGate] Launching UE5 Headless Audit on {args.uproject.name} (Read-Only={not args.auto_fix})...")
    log_path = args.out / "ue5_cmd.log"
    with log_path.open("w", encoding="utf-8", errors="replace") as lf:
        proc = subprocess.run(cmd, env=env, stdout=lf, stderr=subprocess.STDOUT)

    report_json = args.out / "mobile_gate_report.json"
    if not report_json.exists():
        print(f"[ERROR] UE5 finished with code {proc.returncode}, but report was not generated. Check {log_path}", file=sys.stderr)
        return 1

    report = json.loads(report_json.read_text(encoding="utf-8"))
    s = report["summary"]
    print(
        f"[MobilePipelineGate] DONE | Assets={s['total_assets_scanned']} | Gate={s['gate_status']} | "
        f"ERRORS={s['errors']} WARNS={s['warnings']} AutoFixable={s['auto_fixable']}"
    )
    print(f"[MobilePipelineGate] Dashboard : {args.out / 'audit_dashboard.html'}")
    print(f"[MobilePipelineGate] Markdown  : {args.out / 'mobile_gate_report.md'}")

    if args.ci_strict and s["gate_status"] != "PASS":
        print("[MobilePipelineGate] CI Strict Gate FAILED (exit code 2).", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
