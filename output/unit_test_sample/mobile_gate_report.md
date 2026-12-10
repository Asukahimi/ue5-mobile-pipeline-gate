# UE5 Mobile Pipeline Gate 验收报告 — UE5 Project

- **扫描路径**：`/Game`
- **目标平台**：Mobile (Android / iOS - Open World RPG)
- **CI 门禁结论**：`FAIL`
- **统计总览**：扫描资产 `5` ｜ 违规总计 `16` ｜ **ERROR** `9` ｜ **WARN** `7` ｜ 支持一键自动修复 `6`

## 资产类型分布

| 资产类型 | 扫描数量 |
| :--- | :---: |
| `Texture2D` | 3 |
| `SkeletalMesh` | 1 |
| `SoundWave` | 1 |

## 违规规则 TOP 统计

| 规则 ID | 触发次数 |
| :--- | :---: |
| `TEX_MAX_DIM` | 2 |
| `NAMING_PREFIX` | 1 |
| `PATH_FORBIDDEN_TOKEN` | 1 |
| `TEX_MIPMAP` | 1 |
| `TEX_STREAMING` | 1 |
| `TEX_UNCOMPRESSED` | 1 |
| `TEX_POT` | 1 |
| `SKM_TRIS` | 1 |
| `SKM_BONES` | 1 |
| `SKM_LOD` | 1 |
| `SKM_MAT_SLOTS` | 1 |
| `AUD_SAMPLE_RATE` | 1 |
| `AUD_CHANNELS` | 1 |
| `AUD_STREAMING` | 1 |
| `AUD_CONCURRENCY` | 1 |

## 违规明细（前 100 条，完整清单见 JSON / HTML 仪表盘）

| 严重度 | 规则 ID | 资产类型 | 资产路径 | 问题描述 | 可自动修复 |
| :---: | :--- | :--- | :--- | :--- | :---: |
| **ERROR** | `AUD_STREAMING` | `SoundWave` | `/Game/Audio/SFX_Explosion_Long` | 长音频 (14.5s) 未启用 Streamed/PrimeOnLoad，整段常驻内存风险 | ✅ `enable_audio_streaming` |
| **ERROR** | `SKM_BONES` | `SkeletalMesh` | `/Game/Character/Boss/SK_Boss_Heavy` | 骨骼数 280 超过移动端硬上限 260（蒙皮开销与移动端 GPU 矩阵上限风险） | 人工处理 |
| **ERROR** | `SKM_LOD` | `SkeletalMesh` | `/Game/Character/Boss/SK_Boss_Heavy` | SkeletalMesh 仅有 1 级 LOD（移动端同屏多角色要求 ≥ 3 级） | ✅ `generate_skeletal_mesh_lods` |
| **ERROR** | `SKM_MAT_SLOTS` | `SkeletalMesh` | `/Game/Character/Boss/SK_Boss_Heavy` | SkeletalMesh 材质槽数 9 超过上限 8 | 人工处理 |
| **ERROR** | `SKM_TRIS` | `SkeletalMesh` | `/Game/Character/Boss/SK_Boss_Heavy` | SkeletalMesh LOD0 面数 82,000 超过移动端硬红线 70,000 | 人工处理 |
| **ERROR** | `TEX_MAX_DIM` | `Texture2D` | `/Game/Environment/Temp/EnvRock_4K` | [Environment] 贴图尺寸 4096x4096 超出移动端红线 1024px | ✅ `set_texture_max_size_or_lodbias` |
| **ERROR** | `TEX_MIPMAP` | `Texture2D` | `/Game/Environment/Temp/EnvRock_4K` | 非 UI 贴图 (4096x4096) 关闭了 Mipmap，移动端远景会严重闪烁且浪费纹理带宽 | ✅ `enable_texture_mipmaps` |
| **ERROR** | `TEX_POT` | `Texture2D` | `/Game/FX/T_Spark_NonPOT` | 非 UI 贴图尺寸 600x600 非 2 的幂次，移动端无法生成 Mipmap 且 ASTC 压缩效率下降 | 人工处理 |
| **ERROR** | `TEX_UNCOMPRESSED` | `Texture2D` | `/Game/Environment/Temp/EnvRock_4K` | 非 UI 贴图使用了高开销压缩格式 (TC_UserInterface2D)，移动端内存开销为 ASTC 的 4~8 倍 | 人工处理 |
| **WARN** | `AUD_CHANNELS` | `SoundWave` | `/Game/Audio/SFX_Explosion_Long` | 普通 SFX 为 2 声道，移动端 3D 空间音效要求单声道 (Mono) 以减半内存与声道开销 | 人工处理 |
| **WARN** | `AUD_CONCURRENCY` | `SoundWave` | `/Game/Audio/SFX_Explosion_Long` | 音频资产未配置 SoundClass 或 Concurrency 并发组，高并发战斗/场景下易击穿移动端声道上限 | 人工处理 |
| **WARN** | `AUD_SAMPLE_RATE` | `SoundWave` | `/Game/Audio/SFX_Explosion_Long` | 音频采样率 48000Hz 超出移动端预算 24000Hz（白白增大移动端包体与解码 CPU） | 人工处理 |
| **WARN** | `NAMING_PREFIX` | `Texture2D` | `/Game/Environment/Temp/EnvRock_4K` | 资产命名未遵循规范前缀 ['T_']（当前: EnvRock_4K） | 人工处理 |
| **WARN** | `PATH_FORBIDDEN_TOKEN` | `Texture2D` | `/Game/Environment/Temp/EnvRock_4K` | 资产位于临时/测试目录 'Temp' 下，发布打包前需清理或迁出 | 人工处理 |
| **WARN** | `TEX_MAX_DIM` | `Texture2D` | `/Game/FX/T_Spark_NonPOT` | [FX] 贴图尺寸 600x600 超出移动端红线 512px | ✅ `set_texture_max_size_or_lodbias` |
| **WARN** | `TEX_STREAMING` | `Texture2D` | `/Game/Environment/Temp/EnvRock_4K` | 大尺寸贴图 (4096x4096 > 512px) 未启用 Texture Streaming，常驻显存压力高 | ✅ `enable_texture_streaming` |
