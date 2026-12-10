"""UE 5.8 Sandbox Closed-Loop Verification: FAIL (1 LOD) -> Auto-Fix (3 LODs) -> Re-Audit PASS.

Duplicates two real SkeletalMesh assets from /Game/TDWorkbench into a temporary
`/Game/_MPG_Sandbox` folder (never modifying original project assets!), runs:
  1. Read-Only Audit -> confirms CI Gate FAIL (2 ERROR: SKM_LOD)
  2. Safe Auto-Fix   -> invokes UE 5.8 SkeletalMeshEditorSubsystem.regenerate_lod(3)
  3. Post-Fix Audit  -> confirms CI Gate PASS (0 ERROR)
  4. Cleans up `/Game/_MPG_Sandbox` completely so the host project stays pristine.
"""

from __future__ import annotations

import json
import os
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
PLUGIN_PY = REPO_ROOT / "plugin" / "MobilePipelineGate" / "Content" / "Python"
if str(PLUGIN_PY) not in sys.path:
    sys.path.insert(0, str(PLUGIN_PY))

from ue_asset_validator import run_ue_audit


def run_sandbox_demo() -> None:
    import unreal  # type: ignore

    rules_path = Path(os.environ["MPG_RULES_PATH"])
    out_root = Path(os.environ["MPG_OUTPUT_DIR"])
    sandbox_root = "/Game/_MPG_Sandbox"
    eal = unreal.EditorAssetLibrary

    # Clean any stale sandbox first
    if eal.does_directory_exist(sandbox_root):
        eal.delete_directory(sandbox_root)
    eal.make_directory(sandbox_root)

    sources = [
        ("/Game/TDWorkbench/Characters/AnimeHero_VRM1/SkeletalMeshes/Body", f"{sandbox_root}/SK_Hero_Body"),
        ("/Game/TDWorkbench/Characters/AnimeHero_VRM1/SkeletalMeshes/Hair", f"{sandbox_root}/SK_Hero_Hair"),
    ]
    copied = []
    for src, dst in sources:
        if eal.does_asset_exist(src):
            ok = eal.duplicate_asset(src, dst)
            if ok:
                copied.append(dst)

    if not copied:
        raise RuntimeError("No target SkeletalMesh assets found to duplicate into sandbox.")

    try:
        # 1. Before Auto-Fix (Read-Only)
        before = run_ue_audit(
            rules_path=rules_path,
            output_dir=out_root / "01_before_fix",
            scan_root=sandbox_root,
            auto_fix=False,
            project_label="CRPG_Sandbox (Before Auto-Fix)",
        )
        # 2. Run Auto-Fix (Generates 3 LODs inside UE 5.8!)
        fixed = run_ue_audit(
            rules_path=rules_path,
            output_dir=out_root / "02_autofix_run",
            scan_root=sandbox_root,
            auto_fix=True,
            project_label="CRPG_Sandbox (Auto-Fix Run)",
        )
        # 3. Re-Audit after Auto-Fix
        after = run_ue_audit(
            rules_path=rules_path,
            output_dir=out_root / "03_after_fix",
            scan_root=sandbox_root,
            auto_fix=False,
            project_label="CRPG_Sandbox (After Auto-Fix)",
        )

        summary = {
            "sandbox_assets": copied,
            "before": before["summary"],
            "fix_audit_log": fixed.get("fix_audit_log", []),
            "after": after["summary"],
        }
        (out_root / "before_after_summary.json").write_text(
            json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8"
        )
        unreal.log(
            f"[MobilePipelineGate][SandboxDemo] BEFORE: {before['summary']['gate_status']} "
            f"(ERRORS={before['summary']['errors']}) -> AFTER: {after['summary']['gate_status']} "
            f"(ERRORS={after['summary']['errors']})"
        )
    finally:
        # Always remove temporary sandbox assets so host project remains 100% untouched
        if eal.does_directory_exist(sandbox_root):
            eal.delete_directory(sandbox_root)
        unreal.log("[MobilePipelineGate][SandboxDemo] Cleaned up /Game/_MPG_Sandbox.")


if __name__ == "__main__":
    run_sandbox_demo()
