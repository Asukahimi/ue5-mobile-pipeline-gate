"""UE5 Editor startup hook — registers 'Mobile Pipeline Gate' dropdown in Main Menu.

Self-contained: resolves rules & device profiles from `<Plugin>/Config/` first so the
plugin folder can be copied standalone into any UE5 project's `Plugins/` directory.
"""

from __future__ import annotations

import sys
from pathlib import Path

import unreal  # type: ignore

PLUGIN_PY_DIR = Path(__file__).resolve().parent
if str(PLUGIN_PY_DIR) not in sys.path:
    sys.path.insert(0, str(PLUGIN_PY_DIR))

PLUGIN_ROOT = PLUGIN_PY_DIR.parents[1]  # .../MobilePipelineGate
_LOCAL_CFG = PLUGIN_ROOT / "Config"
_REPO_CFG = PLUGIN_PY_DIR.parents[3] / "config" if len(PLUGIN_PY_DIR.parents) > 3 else _LOCAL_CFG
CFG_DIR = _LOCAL_CFG if (_LOCAL_CFG / "mobile_asset_rules.json").exists() else _REPO_CFG

RULES_PATH = CFG_DIR / "mobile_asset_rules.json"
PROFILES_PATH = CFG_DIR / "mobile_device_profiles.json"
DEFAULT_OUT = Path(unreal.Paths.project_saved_dir()) / "MobilePipelineGate"


def _add_menu_entry(menu: any, name: str, label: str, tooltip: str, py_cmd: str) -> None:
    entry = unreal.ToolMenuEntry(
        name=name,
        type=unreal.MultiBlockType.MENU_ENTRY,
    )
    entry.set_label(label)
    entry.set_tool_tip(tooltip)
    entry.set_string_command(
        unreal.ToolMenuStringCommandType.PYTHON,
        "",
        py_cmd,
    )
    menu.add_menu_entry("MainSection", entry)


def register_menus() -> None:
    menus = unreal.ToolMenus.get()
    main_menu = menus.find_menu("LevelEditor.MainMenu")
    if not main_menu:
        return

    sub_menu = main_menu.add_sub_menu(
        owner=main_menu.get_name(),
        section_name="Window",
        name="MobilePipelineGateMenu",
        label="Mobile Pipeline Gate",
        tool_tip="UE5 Mobile Asset Compliance Gate, Auto-Fix, DeviceProfile Tiers & Perf Tour",
    )
    sub_menu.add_section("MainSection", "Mobile Pipeline Gate")

    r_str = RULES_PATH.as_posix()
    p_str = PROFILES_PATH.as_posix()
    o_str = DEFAULT_OUT.as_posix()

    _add_menu_entry(
        sub_menu,
        "RunAudit",
        "1. Run Mobile Asset Audit (Read-Only + Open Dashboard)",
        "Scan /Game assets against mobile_asset_rules.json and open interactive HTML dashboard",
        (
            f"import webbrowser; from pathlib import Path; from ue_asset_validator import run_ue_audit; "
            f"run_ue_audit(Path('{r_str}'), Path('{o_str}'), '/Game', auto_fix=False); "
            f"webbrowser.open((Path('{o_str}') / 'audit_dashboard.html').as_uri())"
        ),
    )
    _add_menu_entry(
        sub_menu,
        "RunAutoFix",
        "2. Auto-Fix Safe Mobile Violations (LOD / Mipmap / Streaming)",
        "Automatically fix safe Texture/Mesh/Audio mobile flags, save dirty assets, and open dashboard",
        (
            f"import webbrowser; from pathlib import Path; from ue_asset_validator import run_ue_audit; "
            f"run_ue_audit(Path('{r_str}'), Path('{o_str}'), '/Game', auto_fix=True); "
            f"webbrowser.open((Path('{o_str}') / 'audit_dashboard.html').as_uri())"
        ),
    )

    for tier in ("PC_High", "Mobile_High", "Mobile_Mid", "Mobile_Low"):
        _add_menu_entry(
            sub_menu,
            f"Tier_{tier}",
            f"Switch Tier -> {tier}",
            f"Apply CVars and mobile budget for {tier}",
            f"from pathlib import Path; from ue_profile_switcher import apply_profile_in_ue; apply_profile_in_ue(Path('{p_str}'), '{tier}')",
        )

    _add_menu_entry(
        sub_menu,
        "ExportINI",
        "Export DefaultDeviceProfiles.ini",
        "Compile mobile_device_profiles.json into standard UE5 DefaultDeviceProfiles.ini",
        f"from pathlib import Path; from ue_profile_switcher import generate_device_profiles_ini; generate_device_profiles_ini(Path('{p_str}'), Path('{o_str}/DefaultDeviceProfiles.ini'))",
    )
    _add_menu_entry(
        sub_menu,
        "PerfTour",
        "Run Automated Camera Perf Tour",
        "Iterate level checkpoints across Mobile tiers and check scene budgets",
        f"from pathlib import Path; from ue_perf_tour import run_camera_perf_tour; run_camera_perf_tour(Path('{p_str}'), Path('{o_str}'))",
    )

    menus.refresh_all_widgets()
    unreal.log(f"[MobilePipelineGate] Registered main menu (config={CFG_DIR}).")


register_menus()
