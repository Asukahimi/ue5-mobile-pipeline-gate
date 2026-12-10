# UE5 Mobile Pipeline Gate 验收报告 — CRPG_Sandbox (Before Auto-Fix)

- **扫描路径**：`/Game/_MPG_Sandbox`
- **目标平台**：Mobile (Android / iOS - Open World RPG)
- **CI 门禁结论**：`FAIL`
- **统计总览**：扫描资产 `2` ｜ 违规总计 `2` ｜ **ERROR** `2` ｜ **WARN** `0` ｜ 支持一键自动修复 `2`

## 资产类型分布

| 资产类型 | 扫描数量 |
| :--- | :---: |
| `SkeletalMesh` | 2 |

## 违规规则 TOP 统计

| 规则 ID | 触发次数 |
| :--- | :---: |
| `SKM_LOD` | 2 |

## 违规明细（前 100 条，完整清单见 JSON / HTML 仪表盘）

| 严重度 | 规则 ID | 资产类型 | 资产路径 | 问题描述 | 可自动修复 |
| :---: | :--- | :--- | :--- | :--- | :---: |
| **ERROR** | `SKM_LOD` | `SkeletalMesh` | `/Game/_MPG_Sandbox/SK_Hero_Body` | SkeletalMesh 仅有 1 级 LOD（移动端同屏多角色要求 ≥ 3 级） | ✅ `generate_skeletal_mesh_lods` |
| **ERROR** | `SKM_LOD` | `SkeletalMesh` | `/Game/_MPG_Sandbox/SK_Hero_Hair` | SkeletalMesh 仅有 1 级 LOD（移动端同屏多角色要求 ≥ 3 级） | ✅ `generate_skeletal_mesh_lods` |
