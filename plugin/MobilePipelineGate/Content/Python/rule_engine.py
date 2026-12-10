"""Pure Python rule evaluation engine for UE5 Mobile Pipeline Gate.

Decoupled from `unreal` module so rules can be unit-tested offline, versioned via JSON
by designers/TAs without code changes, and executed identically inside UE5 Editor or CI.
"""

from __future__ import annotations

import json
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any


@dataclass
class AssetSnapshot:
    asset_path: str
    asset_name: str
    asset_class: str  # Texture2D | StaticMesh | SkeletalMesh | SoundWave | Material | ...
    asset_group: str = "Default"  # Character | Environment | FX | UI | Default
    # Texture2D fields
    width: int = 0
    height: int = 0
    has_mipmaps: bool = True
    streaming_enabled: bool = True
    lod_bias: int = 0
    compression: str = ""
    # Mesh fields (StaticMesh / SkeletalMesh)
    triangles: int = 0
    lod_count: int = 0
    material_slots: int = 0
    bone_count: int = 0
    # Audio fields (SoundWave)
    sample_rate: int = 0
    num_channels: int = 0
    duration_sec: float = 0.0
    is_streaming_audio: bool = False
    has_concurrency_or_class: bool = True
    # Packaging fields
    chunk_id: int = -1


@dataclass
class Violation:
    asset_path: str
    asset_name: str
    asset_class: str
    rule_id: str
    severity: str  # ERROR | WARN
    message: str
    auto_fixable: bool = False
    fix_action: str = ""
    fix_params: dict[str, Any] = field(default_factory=dict)


def infer_asset_group(asset_path: str, asset_name: str) -> str:
    combined = f"{asset_path}/{asset_name}".lower()
    if any(k in combined for k in ("/ui/", "/hud/", "widget", "icon", "_ui_")):
        return "UI"
    if any(k in combined for k in ("/fx/", "/vfx/", "/niagara/", "particle")):
        return "FX"
    if any(k in combined for k in ("/character", "/char/", "/hero/", "/npc/", "/monster/", "sk_", "skm_")):
        return "Character"
    if any(k in combined for k in ("/env", "/environment", "/map", "/level", "/world", "/foliage", "/prop")):
        return "Environment"
    return "Default"


def _is_power_of_two(n: int) -> bool:
    return n > 0 and (n & (n - 1)) == 0


class MobileRuleEngine:
    def __init__(self, rules_path: Path) -> None:
        self.rules_path = Path(rules_path)
        self.rules: dict[str, Any] = json.loads(self.rules_path.read_text(encoding="utf-8"))

    def evaluate_asset(self, snap: AssetSnapshot) -> list[Violation]:
        out: list[Violation] = []
        self._check_naming_and_path(snap, out)

        if snap.asset_class == "Texture2D":
            self._check_texture(snap, out)
        elif snap.asset_class == "StaticMesh":
            self._check_static_mesh(snap, out)
        elif snap.asset_class == "SkeletalMesh":
            self._check_skeletal_mesh(snap, out)
        elif snap.asset_class == "SoundWave":
            self._check_audio(snap, out)
        return out

    def evaluate_batch(self, snapshots: list[AssetSnapshot]) -> dict[str, Any]:
        all_violations: list[Violation] = []
        class_counts: dict[str, int] = {}
        rule_counts: dict[str, int] = {}

        for snap in snapshots:
            class_counts[snap.asset_class] = class_counts.get(snap.asset_class, 0) + 1
            vs = self.evaluate_asset(snap)
            all_violations.extend(vs)
            for v in vs:
                rule_counts[v.rule_id] = rule_counts.get(v.rule_id, 0) + 1

        error_count = sum(1 for v in all_violations if v.severity == "ERROR")
        warn_count = sum(1 for v in all_violations if v.severity == "WARN")
        fixable_count = sum(1 for v in all_violations if v.auto_fixable)

        policy = self.rules.get("ci_gate_policy", {})
        fail_on_error = bool(policy.get("fail_on_error", True))
        max_warns = int(policy.get("fail_on_warn_count_above", 99999))

        gate_pass = not ((fail_on_error and error_count > 0) or (warn_count > max_warns))
        return {
            "schema_version": self.rules.get("schema_version", "1.0.0"),
            "target_platform": self.rules.get("target_platform", "Mobile"),
            "summary": {
                "total_assets_scanned": len(snapshots),
                "total_violations": len(all_violations),
                "errors": error_count,
                "warnings": warn_count,
                "auto_fixable": fixable_count,
                "gate_status": "PASS" if gate_pass else "FAIL",
                "class_breakdown": class_counts,
                "rule_breakdown": dict(sorted(rule_counts.items(), key=lambda kv: kv[1], reverse=True)),
            },
            "violations": [asdict(v) for v in all_violations],
        }

    def _check_naming_and_path(self, snap: AssetSnapshot, out: list[Violation]) -> None:
        conventions = self.rules.get("naming_conventions", {})
        prefixes = conventions.get(snap.asset_class)
        if prefixes and not any(snap.asset_name.startswith(p) for p in prefixes):
            out.append(
                Violation(
                    asset_path=snap.asset_path,
                    asset_name=snap.asset_name,
                    asset_class=snap.asset_class,
                    rule_id="NAMING_PREFIX",
                    severity="WARN",
                    message=f"资产命名未遵循规范前缀 {prefixes}（当前: {snap.asset_name}）",
                    auto_fixable=False,
                )
            )

        pkg = self.rules.get("packaging_rules", {})
        max_len = int(pkg.get("max_asset_path_length", 180))
        if len(snap.asset_path) > max_len:
            out.append(
                Violation(
                    asset_path=snap.asset_path,
                    asset_name=snap.asset_name,
                    asset_class=snap.asset_class,
                    rule_id="PATH_TOO_LONG",
                    severity="ERROR",
                    message=f"资产路径长度 {len(snap.asset_path)} 超过打包安全上限 {max_len}（易触发移动端 Cook/Pak 路径截断）",
                    auto_fixable=False,
                )
            )

        path_parts = [seg.lower() for seg in snap.asset_path.split("/") if seg]
        for token in pkg.get("forbidden_path_tokens", []):
            if token.lower() in path_parts:
                out.append(
                    Violation(
                        asset_path=snap.asset_path,
                        asset_name=snap.asset_name,
                        asset_class=snap.asset_class,
                        rule_id="PATH_FORBIDDEN_TOKEN",
                        severity="WARN",
                        message=f"资产位于临时/测试目录 '{token}' 下，发布打包前需清理或迁出",
                        auto_fixable=False,
                    )
                )
                break

    def _check_texture(self, snap: AssetSnapshot, out: list[Violation]) -> None:
        tr = self.rules["texture_rules"]
        max_dim = max(snap.width, snap.height)
        is_ui = snap.asset_group == "UI"

        if tr.get("require_power_of_two", True) and not is_ui and max_dim > 0:
            if not (_is_power_of_two(snap.width) and _is_power_of_two(snap.height)):
                out.append(
                    Violation(
                        asset_path=snap.asset_path,
                        asset_name=snap.asset_name,
                        asset_class=snap.asset_class,
                        rule_id="TEX_POT",
                        severity="ERROR",
                        message=f"非 UI 贴图尺寸 {snap.width}x{snap.height} 非 2 的幂次，移动端无法生成 Mipmap 且 ASTC 压缩效率下降",
                        auto_fixable=False,
                    )
                )

        limits = tr.get("max_dimension_by_group", {})
        limit = int(limits.get(snap.asset_group, limits.get("Default", 1024)))
        if max_dim > limit:
            sev = "ERROR" if max_dim >= limit * 2 else "WARN"
            target_bias = 1 if max_dim <= limit * 2 else 2
            out.append(
                Violation(
                    asset_path=snap.asset_path,
                    asset_name=snap.asset_name,
                    asset_class=snap.asset_class,
                    rule_id="TEX_MAX_DIM",
                    severity=sev,
                    message=f"[{snap.asset_group}] 贴图尺寸 {snap.width}x{snap.height} 超出移动端红线 {limit}px",
                    auto_fixable=True,
                    fix_action="set_texture_max_size_or_lodbias",
                    fix_params={"max_texture_size": limit, "lod_bias": target_bias},
                )
            )

        if tr.get("require_mipmaps_non_ui", True) and not is_ui and not snap.has_mipmaps and max_dim >= 256:
            out.append(
                Violation(
                    asset_path=snap.asset_path,
                    asset_name=snap.asset_name,
                    asset_class=snap.asset_class,
                    rule_id="TEX_MIPMAP",
                    severity="ERROR",
                    message=f"非 UI 贴图 ({snap.width}x{snap.height}) 关闭了 Mipmap，移动端远景会严重闪烁且浪费纹理带宽",
                    auto_fixable=True,
                    fix_action="enable_texture_mipmaps",
                    fix_params={},
                )
            )

        stream_thresh = int(tr.get("require_streaming_above_px", 512))
        if not is_ui and max_dim > stream_thresh and not snap.streaming_enabled:
            out.append(
                Violation(
                    asset_path=snap.asset_path,
                    asset_name=snap.asset_name,
                    asset_class=snap.asset_class,
                    rule_id="TEX_STREAMING",
                    severity="WARN",
                    message=f"大尺寸贴图 ({snap.width}x{snap.height} > {stream_thresh}px) 未启用 Texture Streaming，常驻显存压力高",
                    auto_fixable=True,
                    fix_action="enable_texture_streaming",
                    fix_params={},
                )
            )

        if tr.get("disallow_uncompressed_non_ui", True) and not is_ui:
            comp_up = snap.compression.upper()
            if any(bad in comp_up for bad in ("USERINTERFACE2D", "VECTOR", "HDR_COMPRESSED_NONE", "UNCOMPRESSED")):
                out.append(
                    Violation(
                        asset_path=snap.asset_path,
                        asset_name=snap.asset_name,
                        asset_class=snap.asset_class,
                        rule_id="TEX_UNCOMPRESSED",
                        severity="ERROR",
                        message=f"非 UI 贴图使用了高开销压缩格式 ({snap.compression})，移动端内存开销为 ASTC 的 4~8 倍",
                        auto_fixable=False,
                    )
                )

    def _check_static_mesh(self, snap: AssetSnapshot, out: list[Violation]) -> None:
        mr = self.rules["static_mesh_rules"]
        if snap.triangles >= int(mr["error_triangles"]):
            out.append(
                Violation(
                    asset_path=snap.asset_path,
                    asset_name=snap.asset_name,
                    asset_class=snap.asset_class,
                    rule_id="SM_TRIS",
                    severity="ERROR",
                    message=f"StaticMesh LOD0 面数 {snap.triangles:,} 超过移动端硬红线 {mr['error_triangles']:,}",
                )
            )
        elif snap.triangles >= int(mr["warn_triangles"]):
            out.append(
                Violation(
                    asset_path=snap.asset_path,
                    asset_name=snap.asset_name,
                    asset_class=snap.asset_class,
                    rule_id="SM_TRIS",
                    severity="WARN",
                    message=f"StaticMesh LOD0 面数 {snap.triangles:,} 超过预警线 {mr['warn_triangles']:,}",
                )
            )

        if snap.triangles >= int(mr["require_lods_above_triangles"]) and snap.lod_count < int(mr["min_lod_count"]):
            out.append(
                Violation(
                    asset_path=snap.asset_path,
                    asset_name=snap.asset_name,
                    asset_class=snap.asset_class,
                    rule_id="SM_LOD",
                    severity="ERROR" if snap.lod_count <= 1 else "WARN",
                    message=f"面数 {snap.triangles:,} 的 StaticMesh 仅有 {snap.lod_count} 级 LOD（移动端要求 ≥ {mr['min_lod_count']} 级）",
                    auto_fixable=True,
                    fix_action="generate_static_mesh_lods",
                    fix_params={"target_lod_count": int(mr["min_lod_count"])},
                )
            )

        if snap.material_slots > int(mr["max_material_slots_error"]):
            out.append(
                Violation(
                    asset_path=snap.asset_path,
                    asset_name=snap.asset_name,
                    asset_class=snap.asset_class,
                    rule_id="SM_MAT_SLOTS",
                    severity="ERROR",
                    message=f"StaticMesh 材质槽数 {snap.material_slots} 超过上限 {mr['max_material_slots_error']}（直接导致 DrawCall 激增）",
                )
            )
        elif snap.material_slots > int(mr["max_material_slots_warn"]):
            out.append(
                Violation(
                    asset_path=snap.asset_path,
                    asset_name=snap.asset_name,
                    asset_class=snap.asset_class,
                    rule_id="SM_MAT_SLOTS",
                    severity="WARN",
                    message=f"StaticMesh 材质槽数 {snap.material_slots} 偏高（建议 ≤ {mr['max_material_slots_warn']}）",
                )
            )

    def _check_skeletal_mesh(self, snap: AssetSnapshot, out: list[Violation]) -> None:
        sr = self.rules["skeletal_mesh_rules"]
        if snap.triangles >= int(sr["error_triangles"]):
            out.append(
                Violation(
                    asset_path=snap.asset_path,
                    asset_name=snap.asset_name,
                    asset_class=snap.asset_class,
                    rule_id="SKM_TRIS",
                    severity="ERROR",
                    message=f"SkeletalMesh LOD0 面数 {snap.triangles:,} 超过移动端硬红线 {sr['error_triangles']:,}",
                )
            )
        elif snap.triangles >= int(sr["warn_triangles"]):
            out.append(
                Violation(
                    asset_path=snap.asset_path,
                    asset_name=snap.asset_name,
                    asset_class=snap.asset_class,
                    rule_id="SKM_TRIS",
                    severity="WARN",
                    message=f"SkeletalMesh LOD0 面数 {snap.triangles:,} 超过预警线 {sr['warn_triangles']:,}",
                )
            )

        if snap.bone_count > int(sr["error_bones"]):
            out.append(
                Violation(
                    asset_path=snap.asset_path,
                    asset_name=snap.asset_name,
                    asset_class=snap.asset_class,
                    rule_id="SKM_BONES",
                    severity="ERROR",
                    message=f"骨骼数 {snap.bone_count} 超过移动端硬上限 {sr['error_bones']}（蒙皮开销与移动端 GPU 矩阵上限风险）",
                )
            )
        elif snap.bone_count > int(sr["warn_bones"]):
            out.append(
                Violation(
                    asset_path=snap.asset_path,
                    asset_name=snap.asset_name,
                    asset_class=snap.asset_class,
                    rule_id="SKM_BONES",
                    severity="WARN",
                    message=f"骨骼数 {snap.bone_count} 偏高（建议 ≤ {sr['warn_bones']}）",
                )
            )

        if snap.triangles >= int(sr["require_lods_above_triangles"]) and snap.lod_count < int(sr["min_lod_count"]):
            out.append(
                Violation(
                    asset_path=snap.asset_path,
                    asset_name=snap.asset_name,
                    asset_class=snap.asset_class,
                    rule_id="SKM_LOD",
                    severity="ERROR" if snap.lod_count <= 1 else "WARN",
                    message=f"SkeletalMesh 仅有 {snap.lod_count} 级 LOD（移动端同屏多角色要求 ≥ {sr['min_lod_count']} 级）",
                    auto_fixable=True,
                    fix_action="generate_skeletal_mesh_lods",
                    fix_params={"target_lod_count": int(sr["min_lod_count"])},
                )
            )

        if snap.material_slots > int(sr["max_material_slots_error"]):
            out.append(
                Violation(
                    asset_path=snap.asset_path,
                    asset_name=snap.asset_name,
                    asset_class=snap.asset_class,
                    rule_id="SKM_MAT_SLOTS",
                    severity="ERROR",
                    message=f"SkeletalMesh 材质槽数 {snap.material_slots} 超过上限 {sr['max_material_slots_error']}",
                )
            )

    def _check_audio(self, snap: AssetSnapshot, out: list[Violation]) -> None:
        ar = self.rules["audio_rules"]
        name_up = snap.asset_name.upper()
        is_bgm_or_vo = any(k in name_up for k in ("BGM", "MUSIC", "VO_", "VOICE", "DIALOG", "AMB"))

        max_sr = int(ar["max_sample_rate_hz_bgm_vo"] if is_bgm_or_vo else ar["max_sample_rate_hz_sfx"])
        if snap.sample_rate > max_sr:
            out.append(
                Violation(
                    asset_path=snap.asset_path,
                    asset_name=snap.asset_name,
                    asset_class=snap.asset_class,
                    rule_id="AUD_SAMPLE_RATE",
                    severity="WARN",
                    message=f"音频采样率 {snap.sample_rate}Hz 超出移动端预算 {max_sr}Hz（白白增大移动端包体与解码 CPU）",
                )
            )

        if not is_bgm_or_vo and snap.num_channels > int(ar["max_channels_sfx"]):
            out.append(
                Violation(
                    asset_path=snap.asset_path,
                    asset_name=snap.asset_name,
                    asset_class=snap.asset_class,
                    rule_id="AUD_CHANNELS",
                    severity="WARN",
                    message=f"普通 SFX 为 {snap.num_channels} 声道，移动端 3D 空间音效要求单声道 (Mono) 以减半内存与声道开销",
                )
            )

        if snap.duration_sec >= float(ar["require_streaming_duration_sec"]) and not snap.is_streaming_audio:
            out.append(
                Violation(
                    asset_path=snap.asset_path,
                    asset_name=snap.asset_name,
                    asset_class=snap.asset_class,
                    rule_id="AUD_STREAMING",
                    severity="ERROR",
                    message=f"长音频 ({snap.duration_sec:.1f}s) 未启用 Streamed/PrimeOnLoad，整段常驻内存风险",
                    auto_fixable=True,
                    fix_action="enable_audio_streaming",
                    fix_params={},
                )
            )

        if ar.get("require_concurrency_or_sound_class", True) and not snap.has_concurrency_or_class:
            out.append(
                Violation(
                    asset_path=snap.asset_path,
                    asset_name=snap.asset_name,
                    asset_class=snap.asset_class,
                    rule_id="AUD_CONCURRENCY",
                    severity="WARN",
                    message="音频资产未配置 SoundClass 或 Concurrency 并发组，高并发战斗/场景下易击穿移动端声道上限",
                )
            )
