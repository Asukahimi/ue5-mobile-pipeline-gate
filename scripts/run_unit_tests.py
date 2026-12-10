"""Offline unit test suite for MobileRuleEngine, DeviceProfiles INI export, and HTML Dashboard.

Verifies all rules, severity grading, auto-fix flags, INI compilation, and report generation
without requiring Unreal Editor to be open.
"""

from __future__ import annotations

import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
PLUGIN_PY = REPO_ROOT / "plugin" / "MobilePipelineGate" / "Content" / "Python"
sys.path.insert(0, str(PLUGIN_PY))

from report_generator import write_all_reports
from rule_engine import AssetSnapshot, MobileRuleEngine
from ue_profile_switcher import generate_device_profiles_ini


def run_tests() -> None:
    rules_path = REPO_ROOT / "config" / "mobile_asset_rules.json"
    profiles_path = REPO_ROOT / "config" / "mobile_device_profiles.json"
    engine = MobileRuleEngine(rules_path)

    samples = [
        # 1. Clean compliant character texture (0 violations)
        AssetSnapshot(
            asset_path="/Game/Character/Hero/T_Hero_Albedo",
            asset_name="T_Hero_Albedo",
            asset_class="Texture2D",
            asset_group="Character",
            width=2048,
            height=2048,
            has_mipmaps=True,
            streaming_enabled=True,
            compression="TC_Default",
        ),
        # 2. Bad environment texture: 4K, no mipmaps, no streaming, bad naming, uncompressed
        AssetSnapshot(
            asset_path="/Game/Environment/Temp/EnvRock_4K",
            asset_name="EnvRock_4K",
            asset_class="Texture2D",
            asset_group="Environment",
            width=4096,
            height=4096,
            has_mipmaps=False,
            streaming_enabled=False,
            compression="TC_UserInterface2D",
        ),
        # 3. Non-POT FX texture
        AssetSnapshot(
            asset_path="/Game/FX/T_Spark_NonPOT",
            asset_name="T_Spark_NonPOT",
            asset_class="Texture2D",
            asset_group="FX",
            width=600,
            height=600,
            has_mipmaps=True,
            streaming_enabled=True,
            compression="TC_Default",
        ),
        # 4. Over-budget SkeletalMesh: 82k tris, 280 bones, 1 LOD, 9 materials
        AssetSnapshot(
            asset_path="/Game/Character/Boss/SK_Boss_Heavy",
            asset_name="SK_Boss_Heavy",
            asset_class="SkeletalMesh",
            asset_group="Character",
            triangles=82000,
            bone_count=280,
            lod_count=1,
            material_slots=9,
        ),
        # 5. Unoptimized Stereo 48kHz long SFX without streaming or concurrency
        AssetSnapshot(
            asset_path="/Game/Audio/SFX_Explosion_Long",
            asset_name="SFX_Explosion_Long",
            asset_class="SoundWave",
            asset_group="Default",
            sample_rate=48000,
            num_channels=2,
            duration_sec=14.5,
            is_streaming_audio=False,
            has_concurrency_or_class=False,
        ),
    ]

    report = engine.evaluate_batch(samples)
    s = report["summary"]

    # Assertions
    assert s["total_assets_scanned"] == 5, f"Expected 5 assets, got {s['total_assets_scanned']}"
    assert s["gate_status"] == "FAIL", f"Expected CI Gate FAIL, got {s['gate_status']}"
    assert s["errors"] >= 8, f"Expected >=8 ERROR violations, got {s['errors']}"
    assert s["auto_fixable"] >= 4, f"Expected >=4 auto-fixable violations, got {s['auto_fixable']}"

    rule_ids = {v["rule_id"] for v in report["violations"]}
    for expected in (
        "NAMING_PREFIX",
        "PATH_FORBIDDEN_TOKEN",
        "TEX_MAX_DIM",
        "TEX_MIPMAP",
        "TEX_STREAMING",
        "TEX_UNCOMPRESSED",
        "TEX_POT",
        "SKM_TRIS",
        "SKM_BONES",
        "SKM_LOD",
        "SKM_MAT_SLOTS",
        "AUD_SAMPLE_RATE",
        "AUD_CHANNELS",
        "AUD_STREAMING",
        "AUD_CONCURRENCY",
    ):
        assert expected in rule_ids, f"Missing expected rule violation: {expected}"

    # Verify clean asset produced zero violations
    clean_vs = [v for v in report["violations"] if v["asset_name"] == "T_Hero_Albedo"]
    assert len(clean_vs) == 0, f"Compliant asset should have 0 violations, got {clean_vs}"

    # Verify INI & Reports generation
    out_dir = REPO_ROOT / "output" / "unit_test_sample"
    paths = write_all_reports(report, out_dir)
    ini_path = generate_device_profiles_ini(profiles_path, out_dir / "DefaultDeviceProfiles.ini")

    assert paths["html"].exists() and paths["html"].stat().st_size > 3000
    assert paths["md"].exists()
    assert paths["json"].exists()
    ini_text = ini_path.read_text(encoding="utf-8")
    assert "[Android_Low DeviceProfile]" in ini_text
    assert "+CVars=au.MaxChannels=20" in ini_text

    print(
        f"[UNIT TESTS PASS] Scanned={s['total_assets_scanned']} | Violations={s['total_violations']} "
        f"(ERROR={s['errors']}, WARN={s['warnings']}, AutoFixable={s['auto_fixable']}) | RulesCovered={len(rule_ids)}"
    )
    print(f"[UNIT TESTS PASS] Generated sample dashboard: {paths['html']}")
    print(f"[UNIT TESTS PASS] Generated UE5 DeviceProfiles INI: {ini_path}")


if __name__ == "__main__":
    run_tests()
