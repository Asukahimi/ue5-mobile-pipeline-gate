# UE5 Mobile Pipeline Gate — UE5 移动端分档与资产合规门禁工具链

面向 **UE5 跨端/开放世界 RPG 项目** 的数据驱动移动端研发管线工具集：覆盖**资产合规门禁校验、安全一键修复、4 档机型画质/环境/音频实时切换、`DefaultDeviceProfiles.ini` 自动编译、自动化巡检点压测与 Headless CI 阻断**。

---

## 核心架构

```text
配置真源 (Single Source of Truth — 策划/TA 改 JSON，零改代码)
 ├── config/mobile_asset_rules.json      (贴图 / 静态网格 / 骨骼网格 / 音频 / 命名与打包红线)
 └── config/mobile_device_profiles.json  (PC_High / Mobile_High / Mobile_Mid / Mobile_Low CVars & 预算)
          │
          ▼
标准 UE5 插件 (plugin/MobilePipelineGate/)
 ├── init_unreal.py             → UE5 主菜单栏自动注册「Mobile Pipeline Gate」下拉菜单
 ├── rule_engine.py             → 脱离 unreal 依赖的纯 Python 规则内核（支持离线单测与 CI）
 ├── ue_asset_validator.py      → AssetRegistry 扫描 + 安全 Auto-Fix + 修改审计日志
 ├── ue_profile_switcher.py     → 编辑器 4 档实时切画质/音频并发 + 一键导出 DefaultDeviceProfiles.ini
 ├── ue_perf_tour.py            → 遍历关卡 Camera 巡检点，跨档位核验灯光/Mesh/声道预算
 └── report_generator.py        → 交互式 HTML 验收仪表盘 + Markdown 报告 + CI JSON
          │
          ▼
外部自动化入口 (scripts/)
 ├── run_ue5_audit.py           → Headless 调用 UnrealEditor-Cmd.exe 跑 CI 门禁（FAIL 返回退出码 2）
 ├── run_ue_remote_control.py   → 通过 UE5 Remote Control HTTP API (30010) 远程切分档（支持 Agent/MCP 联动）
 └── run_unit_tests.py          → 15 条核心规则全覆盖离线可执行验收测试
```

---

## 实机验收数据（UE 5.8 真实工程实测）

1. **全工程只读门禁扫描（40 秒，Headless `-NullRHI`）**：
   * 实测对象：UE 5.8 二次元角色工作台工程（26 张 `Texture2D` + 15 个 `SkeletalMesh`）
   * 拦截结果：`CI GATE: FAIL` — 精准检出 **2 个阻断级 `ERROR`**（高模角色 `Body` / `Hair` 仅有 1 级 LOD，低于移动端 ≥ 3 级红线）与 **41 条命名规范 `WARN`**，输出交互式 HTML 仪表盘与 `DefaultDeviceProfiles.ini`。
2. **沙箱闭环实测：`FAIL → Auto-Fix 自动生成 3 级 LOD → 复检 PASS`（43 秒）**：
   * **修复前**：`gate_status: FAIL`（`SK_Hero_Body` / `SK_Hero_Hair` 触发 2 条 `SKM_LOD` ERROR）
   * **自动修复**：调用 `SkeletalMeshEditorSubsystem.regenerate_lod(mesh, 3)` 实机重建 3 级 LOD 并落盘审计日志
   * **复检结果**：`gate_status: PASS`（`ERRORS: 0`, `WARNS: 0`）
3. **离线规则覆盖测试**：`scripts/run_unit_tests.py` 全量覆盖 15 条核心规则（贴图 4K/POT/Mipmap/Streaming/无压缩、网格面数/骨骼/LOD/材质槽、音频采样率/单声道/流送/并发），全部 `PASS`。

---

## 快速开始

### 1. 离线运行全规则验收测试（无需打开 UE5）
```powershell
python scripts\run_unit_tests.py
```

### 2. 对真实 UE 5.8 工程跑 Headless 只读移动端资产门禁
将任意 `.uproject` 拖到 `run_audit.bat` 上，或命令行执行：
```powershell
python scripts\run_ue5_audit.py --uproject Path\To\YourProject.uproject --out output\latest_audit
```
* 默认为 **只读审计模式（Read-Only）**，绝不改动原工程任何 `.uasset`；
* 附加 `--auto-fix` 可对安全项（Mipmap / Streaming / MaxTextureSize / Audio PrimeOnLoad）执行批量修复并输出审计日志；
* 附加 `--ci-strict` 可接入 Jenkins / Perforce 提交前门禁（出现 `ERROR` 级红线返回退出码 `2`）。

### 3. 装入任意 UE5 工程编辑器菜单
将 `plugin/MobilePipelineGate/` 复制到目标工程的 `Plugins/` 目录，启用 `PythonScriptPlugin` 与 `EditorScriptingUtilities`，重启编辑器后主菜单栏即出现 **`Mobile Pipeline Gate`** 菜单。

### 4. 配套落地文档
* [UE5 移动端适配与资产红线规范手册](docs/UE5_移动端适配与资产红线规范.md)
