# UE5 Mobile Pipeline Gate 验收报告 — CRPG

- **扫描路径**：`/Game`
- **目标平台**：Mobile (Android / iOS - Open World RPG)
- **CI 门禁结论**：`FAIL`
- **统计总览**：扫描资产 `41` ｜ 违规总计 `43` ｜ **ERROR** `2` ｜ **WARN** `41` ｜ 支持一键自动修复 `0`

## 资产类型分布

| 资产类型 | 扫描数量 |
| :--- | :---: |
| `Texture2D` | 26 |
| `SkeletalMesh` | 15 |

## 违规规则 TOP 统计

| 规则 ID | 触发次数 |
| :--- | :---: |
| `NAMING_PREFIX` | 41 |
| `SKM_LOD` | 2 |

## 违规明细（前 100 条，完整清单见 JSON / HTML 仪表盘）

| 严重度 | 规则 ID | 资产类型 | 资产路径 | 问题描述 | 可自动修复 |
| :---: | :--- | :--- | :--- | :--- | :---: |
| **ERROR** | `SKM_LOD` | `SkeletalMesh` | `/Game/TDWorkbench/Characters/AnimeHero_VRM1/SkeletalMeshes/Body` | SkeletalMesh 仅有 1 级 LOD（移动端同屏多角色要求 ≥ 3 级） | 人工处理 |
| **ERROR** | `SKM_LOD` | `SkeletalMesh` | `/Game/TDWorkbench/Characters/AnimeHero_VRM1/SkeletalMeshes/Hair` | SkeletalMesh 仅有 1 级 LOD（移动端同屏多角色要求 ≥ 3 级） | 人工处理 |
| **WARN** | `NAMING_PREFIX` | `SkeletalMesh` | `/Game/TDWorkbench/Characters/AnimeGuard_Alicia/SkeletalMeshes/body_top` | 资产命名未遵循规范前缀 ['SK_', 'SKM_']（当前: body_top） | 人工处理 |
| **WARN** | `NAMING_PREFIX` | `SkeletalMesh` | `/Game/TDWorkbench/Characters/AnimeGuard_Alicia/SkeletalMeshes/body_under` | 资产命名未遵循规范前缀 ['SK_', 'SKM_']（当前: body_under） | 人工处理 |
| **WARN** | `NAMING_PREFIX` | `SkeletalMesh` | `/Game/TDWorkbench/Characters/AnimeGuard_Alicia/SkeletalMeshes/cloth` | 资产命名未遵循规范前缀 ['SK_', 'SKM_']（当前: cloth） | 人工处理 |
| **WARN** | `NAMING_PREFIX` | `SkeletalMesh` | `/Game/TDWorkbench/Characters/AnimeGuard_Alicia/SkeletalMeshes/cloth1` | 资产命名未遵循规范前缀 ['SK_', 'SKM_']（当前: cloth1） | 人工处理 |
| **WARN** | `NAMING_PREFIX` | `SkeletalMesh` | `/Game/TDWorkbench/Characters/AnimeGuard_Alicia/SkeletalMeshes/cloth2` | 资产命名未遵循规范前缀 ['SK_', 'SKM_']（当前: cloth2） | 人工处理 |
| **WARN** | `NAMING_PREFIX` | `SkeletalMesh` | `/Game/TDWorkbench/Characters/AnimeGuard_Alicia/SkeletalMeshes/cloth_ribbon` | 资产命名未遵循规范前缀 ['SK_', 'SKM_']（当前: cloth_ribbon） | 人工处理 |
| **WARN** | `NAMING_PREFIX` | `SkeletalMesh` | `/Game/TDWorkbench/Characters/AnimeGuard_Alicia/SkeletalMeshes/eye` | 资产命名未遵循规范前缀 ['SK_', 'SKM_']（当前: eye） | 人工处理 |
| **WARN** | `NAMING_PREFIX` | `SkeletalMesh` | `/Game/TDWorkbench/Characters/AnimeGuard_Alicia/SkeletalMeshes/face` | 资产命名未遵循规范前缀 ['SK_', 'SKM_']（当前: face） | 人工处理 |
| **WARN** | `NAMING_PREFIX` | `SkeletalMesh` | `/Game/TDWorkbench/Characters/AnimeGuard_Alicia/SkeletalMeshes/flonthair` | 资产命名未遵循规范前缀 ['SK_', 'SKM_']（当前: flonthair） | 人工处理 |
| **WARN** | `NAMING_PREFIX` | `SkeletalMesh` | `/Game/TDWorkbench/Characters/AnimeGuard_Alicia/SkeletalMeshes/neck` | 资产命名未遵循规范前缀 ['SK_', 'SKM_']（当前: neck） | 人工处理 |
| **WARN** | `NAMING_PREFIX` | `SkeletalMesh` | `/Game/TDWorkbench/Characters/AnimeGuard_Alicia/SkeletalMeshes/other` | 资产命名未遵循规范前缀 ['SK_', 'SKM_']（当前: other） | 人工处理 |
| **WARN** | `NAMING_PREFIX` | `SkeletalMesh` | `/Game/TDWorkbench/Characters/AnimeGuard_Alicia/SkeletalMeshes/other02` | 资产命名未遵循规范前缀 ['SK_', 'SKM_']（当前: other02） | 人工处理 |
| **WARN** | `NAMING_PREFIX` | `Texture2D` | `/Game/TDWorkbench/Characters/AnimeGuard_Alicia/Textures/Alicia` | 资产命名未遵循规范前缀 ['T_']（当前: Alicia） | 人工处理 |
| **WARN** | `NAMING_PREFIX` | `Texture2D` | `/Game/TDWorkbench/Characters/AnimeGuard_Alicia/Textures/Alicia_body` | 资产命名未遵循规范前缀 ['T_']（当前: Alicia_body） | 人工处理 |
| **WARN** | `NAMING_PREFIX` | `Texture2D` | `/Game/TDWorkbench/Characters/AnimeGuard_Alicia/Textures/Alicia_eye` | 资产命名未遵循规范前缀 ['T_']（当前: Alicia_eye） | 人工处理 |
| **WARN** | `NAMING_PREFIX` | `Texture2D` | `/Game/TDWorkbench/Characters/AnimeGuard_Alicia/Textures/Alicia_face` | 资产命名未遵循规范前缀 ['T_']（当前: Alicia_face） | 人工处理 |
| **WARN** | `NAMING_PREFIX` | `Texture2D` | `/Game/TDWorkbench/Characters/AnimeGuard_Alicia/Textures/Alicia_hair` | 资产命名未遵循规范前缀 ['T_']（当前: Alicia_hair） | 人工处理 |
| **WARN** | `NAMING_PREFIX` | `Texture2D` | `/Game/TDWorkbench/Characters/AnimeGuard_Alicia/Textures/Alicia_other` | 资产命名未遵循规范前缀 ['T_']（当前: Alicia_other） | 人工处理 |
| **WARN** | `NAMING_PREFIX` | `Texture2D` | `/Game/TDWorkbench/Characters/AnimeGuard_Alicia/Textures/Alicia_wear` | 资产命名未遵循规范前缀 ['T_']（当前: Alicia_wear） | 人工处理 |
| **WARN** | `NAMING_PREFIX` | `Texture2D` | `/Game/TDWorkbench/Characters/AnimeGuard_Alicia/Textures/Sphere` | 资产命名未遵循规范前缀 ['T_']（当前: Sphere） | 人工处理 |
| **WARN** | `NAMING_PREFIX` | `SkeletalMesh` | `/Game/TDWorkbench/Characters/AnimeHero_VRM1/SkeletalMeshes/Body` | 资产命名未遵循规范前缀 ['SK_', 'SKM_']（当前: Body） | 人工处理 |
| **WARN** | `NAMING_PREFIX` | `SkeletalMesh` | `/Game/TDWorkbench/Characters/AnimeHero_VRM1/SkeletalMeshes/Face` | 资产命名未遵循规范前缀 ['SK_', 'SKM_']（当前: Face） | 人工处理 |
| **WARN** | `NAMING_PREFIX` | `SkeletalMesh` | `/Game/TDWorkbench/Characters/AnimeHero_VRM1/SkeletalMeshes/Hair` | 资产命名未遵循规范前缀 ['SK_', 'SKM_']（当前: Hair） | 人工处理 |
| **WARN** | `NAMING_PREFIX` | `Texture2D` | `/Game/TDWorkbench/Characters/AnimeHero_VRM1/Textures/Body_00` | 资产命名未遵循规范前缀 ['T_']（当前: Body_00） | 人工处理 |
| **WARN** | `NAMING_PREFIX` | `Texture2D` | `/Game/TDWorkbench/Characters/AnimeHero_VRM1/Textures/Body_00_nml` | 资产命名未遵循规范前缀 ['T_']（当前: Body_00_nml） | 人工处理 |
| **WARN** | `NAMING_PREFIX` | `Texture2D` | `/Game/TDWorkbench/Characters/AnimeHero_VRM1/Textures/Bottoms_01` | 资产命名未遵循规范前缀 ['T_']（当前: Bottoms_01） | 人工处理 |
| **WARN** | `NAMING_PREFIX` | `Texture2D` | `/Game/TDWorkbench/Characters/AnimeHero_VRM1/Textures/EyeHighlight_00` | 资产命名未遵循规范前缀 ['T_']（当前: EyeHighlight_00） | 人工处理 |
| **WARN** | `NAMING_PREFIX` | `Texture2D` | `/Game/TDWorkbench/Characters/AnimeHero_VRM1/Textures/EyeIris_00` | 资产命名未遵循规范前缀 ['T_']（当前: EyeIris_00） | 人工处理 |
| **WARN** | `NAMING_PREFIX` | `Texture2D` | `/Game/TDWorkbench/Characters/AnimeHero_VRM1/Textures/EyeWhite_00` | 资产命名未遵循规范前缀 ['T_']（当前: EyeWhite_00） | 人工处理 |
| **WARN** | `NAMING_PREFIX` | `Texture2D` | `/Game/TDWorkbench/Characters/AnimeHero_VRM1/Textures/FaceBrow_00` | 资产命名未遵循规范前缀 ['T_']（当前: FaceBrow_00） | 人工处理 |
| **WARN** | `NAMING_PREFIX` | `Texture2D` | `/Game/TDWorkbench/Characters/AnimeHero_VRM1/Textures/FaceEyeline_00` | 资产命名未遵循规范前缀 ['T_']（当前: FaceEyeline_00） | 人工处理 |
| **WARN** | `NAMING_PREFIX` | `Texture2D` | `/Game/TDWorkbench/Characters/AnimeHero_VRM1/Textures/FaceMouth_00` | 资产命名未遵循规范前缀 ['T_']（当前: FaceMouth_00） | 人工处理 |
| **WARN** | `NAMING_PREFIX` | `Texture2D` | `/Game/TDWorkbench/Characters/AnimeHero_VRM1/Textures/Face_00` | 资产命名未遵循规范前缀 ['T_']（当前: Face_00） | 人工处理 |
| **WARN** | `NAMING_PREFIX` | `Texture2D` | `/Game/TDWorkbench/Characters/AnimeHero_VRM1/Textures/Face_00_outline` | 资产命名未遵循规范前缀 ['T_']（当前: Face_00_outline） | 人工处理 |
| **WARN** | `NAMING_PREFIX` | `Texture2D` | `/Game/TDWorkbench/Characters/AnimeHero_VRM1/Textures/HairBack_00` | 资产命名未遵循规范前缀 ['T_']（当前: HairBack_00） | 人工处理 |
| **WARN** | `NAMING_PREFIX` | `Texture2D` | `/Game/TDWorkbench/Characters/AnimeHero_VRM1/Textures/HairBack_00_nml` | 资产命名未遵循规范前缀 ['T_']（当前: HairBack_00_nml） | 人工处理 |
| **WARN** | `NAMING_PREFIX` | `Texture2D` | `/Game/TDWorkbench/Characters/AnimeHero_VRM1/Textures/Hair_00` | 资产命名未遵循规范前缀 ['T_']（当前: Hair_00） | 人工处理 |
| **WARN** | `NAMING_PREFIX` | `Texture2D` | `/Game/TDWorkbench/Characters/AnimeHero_VRM1/Textures/Hair_00_nml` | 资产命名未遵循规范前缀 ['T_']（当前: Hair_00_nml） | 人工处理 |
| **WARN** | `NAMING_PREFIX` | `Texture2D` | `/Game/TDWorkbench/Characters/AnimeHero_VRM1/Textures/Hair_00_spe` | 资产命名未遵循规范前缀 ['T_']（当前: Hair_00_spe） | 人工处理 |
| **WARN** | `NAMING_PREFIX` | `Texture2D` | `/Game/TDWorkbench/Characters/AnimeHero_VRM1/Textures/Shoes_01` | 资产命名未遵循规范前缀 ['T_']（当前: Shoes_01） | 人工处理 |
| **WARN** | `NAMING_PREFIX` | `Texture2D` | `/Game/TDWorkbench/Characters/AnimeHero_VRM1/Textures/Tops_01` | 资产命名未遵循规范前缀 ['T_']（当前: Tops_01） | 人工处理 |
