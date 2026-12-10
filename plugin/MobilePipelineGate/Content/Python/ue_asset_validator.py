"""UE5 Asset Registry Scanner & Safe Auto-Fixer for Mobile Pipeline Gate.

Runs inside Unreal Editor (interactive menu) or Headless `UnrealEditor-Cmd.exe`.
- Default mode is READ-ONLY audit (never modifies any .uasset unless auto_fix=True).
- Collects Texture2D, StaticMesh, SkeletalMesh, and SoundWave metrics into AssetSnapshot.
- Executes MobileRuleEngine and emits HTML Dashboard + Markdown + CI JSON reports.
"""

from __future__ import annotations

import json
import os
import sys
from pathlib import Path
from typing import Any

_THIS_DIR = str(Path(__file__).resolve().parent)
if _THIS_DIR not in sys.path:
    sys.path.insert(0, _THIS_DIR)

from rule_engine import AssetSnapshot, MobileRuleEngine, infer_asset_group
from report_generator import write_all_reports

SUPPORTED_CLASSES = {"Texture2D", "StaticMesh", "SkeletalMesh", "SoundWave"}


def _get_asset_class_name(asset_data: Any) -> str:
    # UE 5.1+ uses asset_class_path.asset_name; fallback for older API
    try:
        return str(asset_data.asset_class_path.asset_name)
    except Exception:
        return str(getattr(asset_data, "asset_class", ""))


def _extract_texture_snapshot(unreal: Any, asset_obj: Any, base: AssetSnapshot) -> AssetSnapshot:
    try:
        base.width = int(asset_obj.blueprint_get_size_x())
        base.height = int(asset_obj.blueprint_get_size_y())
    except Exception:
        base.width = int(getattr(asset_obj, "imported_size", (0, 0))[0]) if hasattr(asset_obj, "imported_size") else 0
        base.height = int(getattr(asset_obj, "imported_size", (0, 0))[1]) if hasattr(asset_obj, "imported_size") else 0

    try:
        mip_gen = str(asset_obj.get_editor_property("mip_gen_settings"))
        base.has_mipmaps = "NO_MIPMAPS" not in mip_gen.upper()
    except Exception:
        base.has_mipmaps = True

    try:
        never_stream = bool(asset_obj.get_editor_property("never_stream"))
        base.streaming_enabled = not never_stream
    except Exception:
        base.streaming_enabled = True

    try:
        base.lod_bias = int(asset_obj.get_editor_property("lod_bias"))
    except Exception:
        base.lod_bias = 0

    try:
        base.compression = str(asset_obj.get_editor_property("compression_settings"))
    except Exception:
        base.compression = ""

    return base


def _extract_static_mesh_snapshot(unreal: Any, asset_obj: Any, base: AssetSnapshot) -> AssetSnapshot:
    try:
        base.lod_count = int(asset_obj.get_num_lods())
    except Exception:
        base.lod_count = 1

    try:
        sub = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
        if sub:
            base.triangles = int(sub.get_number_of_triangles(asset_obj, 0))
    except Exception:
        try:
            base.triangles = int(unreal.EditorStaticMeshLibrary.get_number_of_triangles(asset_obj, 0))
        except Exception:
            base.triangles = 0

    try:
        mats = asset_obj.get_editor_property("static_materials")
        base.material_slots = len(mats) if mats is not None else 0
    except Exception:
        base.material_slots = 0

    return base


def _extract_skeletal_mesh_snapshot(unreal: Any, asset_obj: Any, base: AssetSnapshot) -> AssetSnapshot:
    try:
        lod_info = asset_obj.get_editor_property("lod_info")
        base.lod_count = len(lod_info) if lod_info is not None else 1
    except Exception:
        base.lod_count = 1

    try:
        mats = asset_obj.get_editor_property("materials")
        base.material_slots = len(mats) if mats is not None else 0
    except Exception:
        base.material_slots = 0

    try:
        skel = asset_obj.get_editor_property("skeleton")
        if skel:
            # UE5 skeleton reference bone count via editor subsystem or ref skeleton
            ref_skel = getattr(skel, "get_reference_pose", None)
            if callable(ref_skel):
                base.bone_count = len(ref_skel())
    except Exception:
        base.bone_count = 0

    try:
        sub = unreal.get_editor_subsystem(unreal.SkeletalMeshEditorSubsystem)
        if sub and hasattr(sub, "get_lod_count"):
            base.lod_count = int(sub.get_lod_count(asset_obj))
        if sub and hasattr(sub, "get_num_verts"):
            # Approximate triangle count if direct triangle API unavailable
            verts = int(sub.get_num_verts(asset_obj, 0))
            if base.triangles == 0 and verts > 0:
                base.triangles = int(verts * 1.45)
    except Exception:
        pass

    return base


def _extract_audio_snapshot(unreal: Any, asset_obj: Any, base: AssetSnapshot) -> AssetSnapshot:
    try:
        base.duration_sec = float(asset_obj.get_editor_property("duration"))
    except Exception:
        base.duration_sec = 0.0

    try:
        base.num_channels = int(asset_obj.get_editor_property("num_channels"))
    except Exception:
        base.num_channels = 1

    try:
        base.sample_rate = int(asset_obj.get_editor_property("sample_rate"))
    except Exception:
        base.sample_rate = 0

    try:
        loading_beh = str(asset_obj.get_editor_property("loading_behavior"))
        base.is_streaming_audio = any(k in loading_beh.upper() for k in ("PRIME", "LOAD_ON_DEMAND", "STREAM"))
    except Exception:
        base.is_streaming_audio = False

    try:
        sclass = asset_obj.get_editor_property("sound_class_object")
        conc = asset_obj.get_editor_property("concurrency_set")
        base.has_concurrency_or_class = (sclass is not None) or (conc is not None and len(conc) > 0)
    except Exception:
        base.has_concurrency_or_class = True

    return base


def _apply_safe_autofix(unreal: Any, violations: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Apply only safe, deterministic property fixes and log every change."""
    fix_log: list[dict[str, Any]] = []
    dirty_paths: set[str] = set()

    for v in violations:
        if not v.get("auto_fixable"):
            continue
        asset_path = v["asset_path"]
        action = v.get("fix_action", "")
        params = v.get("fix_params", {})
        obj = unreal.EditorAssetLibrary.load_asset(asset_path)
        if obj is None:
            continue

        applied = False
        detail = ""
        try:
            if action == "enable_texture_mipmaps":
                obj.set_editor_property("mip_gen_settings", unreal.TextureMipGenSettings.TMGS_FROM_TEXTURE_GROUP)
                applied = True
                detail = "mip_gen_settings -> TMGS_FROM_TEXTURE_GROUP"
            elif action == "enable_texture_streaming":
                obj.set_editor_property("never_stream", False)
                applied = True
                detail = "never_stream -> False"
            elif action == "set_texture_max_size_or_lodbias":
                max_sz = int(params.get("max_texture_size", 1024))
                obj.set_editor_property("max_texture_size", max_sz)
                applied = True
                detail = f"max_texture_size -> {max_sz}"
            elif action == "enable_audio_streaming":
                obj.set_editor_property("loading_behavior", unreal.SoundWaveLoadingBehavior.PRIME_ON_LOAD)
                applied = True
                detail = "loading_behavior -> PRIME_ON_LOAD"
            elif action == "generate_skeletal_mesh_lods":
                target_lods = int(params.get("target_lod_count", 3))
                sub = unreal.get_editor_subsystem(unreal.SkeletalMeshEditorSubsystem)
                if sub and sub.regenerate_lod(obj, new_lod_count=target_lods, regenerate_even_if_imported=True, generate_base_lod=False):
                    applied = True
                    detail = f"regenerate_lod -> {target_lods} LODs"
                else:
                    detail = "regenerate_lod returned False"
            elif action == "generate_static_mesh_lods":
                target_lods = int(params.get("target_lod_count", 3))
                sub = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
                if sub:
                    opts = unreal.StaticMeshReductionOptions()
                    settings = []
                    for i, pct in enumerate((1.0, 0.5, 0.25, 0.12)[:target_lods]):
                        s_item = unreal.StaticMeshReductionSettings()
                        s_item.percent_triangles = pct
                        s_item.screen_size = max(0.05, 1.0 / (2 ** i))
                        settings.append(s_item)
                    opts.reduction_settings = settings
                    sub.set_lods(obj, opts)
                    applied = True
                    detail = f"set_lods -> {target_lods} LODs"
        except Exception as exc:
            detail = f"FAILED: {exc}"

        if applied:
            dirty_paths.add(asset_path)
        fix_log.append({
            "asset_path": asset_path,
            "rule_id": v["rule_id"],
            "action": action,
            "applied": applied,
            "detail": detail,
        })

    for path in sorted(dirty_paths):
        unreal.EditorAssetLibrary.save_asset(path, only_if_is_dirty=True)
    return fix_log


def run_ue_audit(
    rules_path: Path,
    output_dir: Path,
    scan_root: str = "/Game",
    auto_fix: bool = False,
    project_label: str = "UE5 Project",
) -> dict[str, Any]:
    import unreal  # type: ignore

    registry = unreal.AssetRegistryHelpers.get_asset_registry()
    ar_filter = unreal.ARFilter(package_paths=[scan_root], recursive_paths=True)
    assets_data = registry.get_assets(ar_filter)

    snapshots: list[AssetSnapshot] = []
    for ad in assets_data:
        cls_name = _get_asset_class_name(ad)
        if cls_name not in SUPPORTED_CLASSES:
            continue

        pkg_name = str(ad.package_name)
        asset_name = str(ad.asset_name)
        obj = ad.get_asset()
        if obj is None:
            continue

        snap = AssetSnapshot(
            asset_path=pkg_name,
            asset_name=asset_name,
            asset_class=cls_name,
            asset_group=infer_asset_group(pkg_name, asset_name),
        )
        if cls_name == "Texture2D":
            snap = _extract_texture_snapshot(unreal, obj, snap)
        elif cls_name == "StaticMesh":
            snap = _extract_static_mesh_snapshot(unreal, obj, snap)
        elif cls_name == "SkeletalMesh":
            snap = _extract_skeletal_mesh_snapshot(unreal, obj, snap)
        elif cls_name == "SoundWave":
            snap = _extract_audio_snapshot(unreal, obj, snap)
        snapshots.append(snap)

    engine = MobileRuleEngine(rules_path)
    report = engine.evaluate_batch(snapshots)
    report["project_label"] = project_label
    report["scan_root"] = scan_root
    report["auto_fix_enabled"] = auto_fix

    if auto_fix and report["violations"]:
        fix_log = _apply_safe_autofix(unreal, report["violations"])
        report["fix_audit_log"] = fix_log

    paths = write_all_reports(report, output_dir)
    s = report["summary"]
    unreal.log(
        f"[MobilePipelineGate] Scanned {s['total_assets_scanned']} assets in {scan_root} | "
        f"Gate={s['gate_status']} | ERRORS={s['errors']} WARNS={s['warnings']} AutoFixable={s['auto_fixable']}"
    )
    unreal.log(f"[MobilePipelineGate] Reports written to: {paths['html']}")
    return report


if __name__ == "__main__":
    # Headless execution entry via environment variables set by scripts/run_ue5_audit.py
    rules_file = Path(os.environ.get("MPG_RULES_PATH", ""))
    out_dir = Path(os.environ.get("MPG_OUTPUT_DIR", ""))
    scan_root = os.environ.get("MPG_SCAN_ROOT", "/Game")
    auto_fix = os.environ.get("MPG_AUTO_FIX", "0") == "1"
    label = os.environ.get("MPG_PROJECT_LABEL", "UE5 Project")

    if not rules_file.exists():
        raise FileNotFoundError(f"MPG_RULES_PATH not found: {rules_file}")

    run_ue_audit(
        rules_path=rules_file,
        output_dir=out_dir,
        scan_root=scan_root,
        auto_fix=auto_fix,
        project_label=label,
    )
