"""Automated Camera Perf Tour for UE5 Mobile Acceptance Loop.

Iterates over level camera checkpoints (`PerfPoint_*` or `CameraActor`), switches across
Mobile_High / Mobile_Mid / Mobile_Low tiers, inspects scene actor/primitive complexity,
and writes a structured PASS/FAIL acceptance report.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

_THIS_DIR = str(Path(__file__).resolve().parent)
if _THIS_DIR not in sys.path:
    sys.path.insert(0, _THIS_DIR)

from ue_profile_switcher import apply_profile_in_ue, load_profiles


def run_camera_perf_tour(
    profiles_path: Path,
    output_dir: Path,
    tiers: tuple[str, ...] = ("Mobile_High", "Mobile_Mid", "Mobile_Low"),
) -> dict[str, Any]:
    import unreal  # type: ignore

    editor_sub = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
    actor_sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    world = editor_sub.get_editor_world()
    level_name = world.get_name() if world else "UnknownLevel"

    all_actors = actor_sub.get_all_level_actors()
    cameras = [
        a for a in all_actors
        if isinstance(a, unreal.CameraActor) or str(a.get_actor_label()).startswith("PerfPoint_")
    ]

    # Collect static scene complexity metrics (mesh components, lights, audio components)
    mesh_components = 0
    shadow_casting_lights = 0
    audio_components = 0
    for a in all_actors:
        for comp in a.get_components_by_class(unreal.MeshComponent):
            mesh_components += 1
        for comp in a.get_components_by_class(unreal.LightComponent):
            try:
                if comp.get_editor_property("cast_shadows"):
                    shadow_casting_lights += 1
            except Exception:
                pass
        for comp in a.get_components_by_class(unreal.AudioComponent):
            audio_components += 1

    profiles_data = load_profiles(profiles_path)["profiles"]
    tour_records: list[dict[str, Any]] = []

    for tier in tiers:
        if tier not in profiles_data:
            continue
        applied = apply_profile_in_ue(profiles_path, tier)
        budgets = applied["budgets"]

        # Move editor viewport camera through checkpoints if present
        visited_points: list[str] = []
        for cam in cameras:
            loc = cam.get_actor_location()
            rot = cam.get_actor_rotation()
            editor_sub.set_level_viewport_camera_info(loc, rot)
            visited_points.append(str(cam.get_actor_label()))

        # Evaluate static scene budget checks against mobile tier limits
        warnings: list[str] = []
        status = "PASS"
        if tier == "Mobile_Low" and shadow_casting_lights > 2:
            warnings.append(f"场景存在 {shadow_casting_lights} 盏投射阴影灯光，Mobile_Low 建议 ≤ 2 盏（主平行光+极少局部光）")
            status = "WARN"
        if mesh_components > budgets["max_draw_calls"]:
            warnings.append(f"场景 MeshComponent 总数 ({mesh_components}) 超出 {tier} DrawCall 预算 ({budgets['max_draw_calls']})")
            status = "FAIL"
        if audio_components > budgets["max_audio_voices"]:
            warnings.append(f"场景静态 AudioComponent 数 ({audio_components}) 超出 {tier} 声道预算 ({budgets['max_audio_voices']})")
            status = "WARN" if status == "PASS" else status

        tour_records.append({
            "tier": tier,
            "label": applied["label"],
            "checkpoints_visited": visited_points or ["DefaultViewport"],
            "scene_metrics": {
                "total_actors": len(all_actors),
                "mesh_components": mesh_components,
                "shadow_casting_lights": shadow_casting_lights,
                "audio_components": audio_components,
            },
            "budgets": budgets,
            "status": status,
            "warnings": warnings,
        })

    result = {
        "level": level_name,
        "tiers_tested": list(tiers),
        "records": tour_records,
    }
    output_dir.mkdir(parents=True, exist_ok=True)
    out_json = output_dir / "perf_tour_report.json"
    out_json.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    unreal.log(f"[MobilePipelineGate] Camera Perf Tour complete -> {out_json}")
    return result
