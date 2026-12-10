# UE5 开放世界 RPG 移动端适配与资产红线规范（团队落地手册）

> 适用对象：策划、美术（角色/场景/特效/UI）、音频、技术策划（TD）与客户端程序。  
> 唯一真源（Single Source of Truth）：所有阈值均由 `config/mobile_asset_rules.json` 与 `config/mobile_device_profiles.json` 驱动，修改配置后自动同步至 UE5 编辑器门禁、`DefaultDeviceProfiles.ini` 与 CI 流水线。

---

## 一、 移动端机型分级与性能预算红线

| 档位 | 代表机型 | 目标帧率 | 最低验收帧率 | DrawCall 上限 | 纹理池上限 | 音频并发上限 | 渲染比例 |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **`PC_High`** | PC / 主机基准 | 60 FPS | 55 FPS | 2,200 | 3,000 MB | 64 Voices | 100% |
| **`Mobile_High`** | 骁龙 8 Gen 3 / A17 Pro+ | 60 FPS | 50 FPS | 950 | 1,024 MB | 40 Voices | 85% |
| **`Mobile_Mid`** | 骁龙 8+ Gen 1 / 天玑 8300 / iPhone 13 | 45 FPS | 38 FPS | 650 | 640 MB | 28 Voices | 75% |
| **`Mobile_Low`** | 骁龙 778G / 6GB RAM 保底机 | 30 FPS | 28 FPS | 420 | 384 MB | 20 Voices | 65% |

---

## 二、 分模块资产合规红线与自动修复策略

### 1. 贴图（`Texture2D`）
* **尺寸红线**：角色 `≤ 2048px`、场景环境 `≤ 1024px`、特效 `≤ 512px`、UI `≤ 2048px`；非 UI 贴图必须为 **2 的幂次（POT）**。
* **Mipmap 与流送**：所有非 UI 贴图（`≥ 256px`）必须启用 Mipmap；`> 512px` 必须开启 Texture Streaming（`never_stream = False`）。
* **压缩格式**：禁止非 UI 贴图使用 `UserInterface2D` / 无压缩格式（移动端内存暴涨 4~8 倍）。
* **支持一键 Auto-Fix**：`TEX_MIPMAP`、`TEX_STREAMING`、`TEX_MAX_DIM`（自动收敛 `max_texture_size`）。

### 2. 静态与骨骼网格（`StaticMesh` / `SkeletalMesh`）
* **静态网格**：LOD0 预警线 `15,000` 面、阻断红线 `40,000` 面；超过 `3,000` 面必须具备 `≥ 3` 级 LOD；材质槽建议 `≤ 3`（硬上限 `6`）。
* **骨骼网格**：LOD0 预警线 `35,000` 面、阻断红线 `70,000` 面；骨骼数建议 `≤ 150`（硬上限 `260`）；超过 `8,000` 面必须具备 `≥ 3` 级 LOD。

### 3. 音频（`SoundWave`）
* **采样率与声道**：普通 SFX 采样率 `≤ 24,000 Hz` 且强制**单声道（Mono）**以降低 3D 空间音效内存与解码开销；BGM / VO 上限 `44,100 Hz`。
* **流送与并发**：时长 `≥ 10s` 的音频必须启用 `PrimeOnLoad / Stream`（支持一键 Auto-Fix）；所有音频资产必须归属明确的 `SoundClass` 或 `Concurrency` 并发组，防止复杂战斗场景击穿移动端声道预算。

### 4. 命名与打包防呆
* 严格校验前缀规范（`T_` / `SM_` / `SK_` / `SW_` / `M_` / `MI_`）；
* 阻断超过 `180` 字符的过长资产路径（防止移动端 Cook/Pak 路径截断）；
* 预警位于 `Test / Temp / WIP / Sandbox` 等临时目录下的误入库资产。

---

## 三、 移动端测试与验收闭环 SOP

1. **制作期自检（UE5 编辑器内）**：美术/策划提交前，在 UE5 顶部菜单点击 `Mobile Pipeline Gate -> Run Mobile Asset Audit`，并用 `Switch Tier -> Mobile_Low` 实时切到低端机视角检查画质与阴影妥协。
2. **安全项批量修复**：对门禁标记为 `Auto-Fixable` 的贴图/音频属性，一键执行 `Auto-Fix Safe Mobile Violations`，核对审计日志后提交。
3. **每日构建 CI 门禁**：构建机执行 `python scripts/run_ue5_audit.py --uproject <Project>.uproject --ci-strict`，出现 `ERROR` 级别红线自动返回退出码 `2` 并推送 `audit_dashboard.html` 至责任人。
4. **关卡性能回归**：每次大版本合入前，运行 `Run Automated Camera Perf Tour` 检查各档位静态灯光投射数、Mesh 组件数与声道预算，输出 `perf_tour_report.json` 归档验收。
