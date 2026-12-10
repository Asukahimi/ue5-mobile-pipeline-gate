"""Interactive HTML Dashboard, Markdown Report, and CI JSON generator."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any


def write_all_reports(report: dict[str, Any], output_dir: Path) -> dict[str, Path]:
    output_dir.mkdir(parents=True, exist_ok=True)
    json_path = output_dir / "mobile_gate_report.json"
    md_path = output_dir / "mobile_gate_report.md"
    html_path = output_dir / "audit_dashboard.html"

    json_path.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    md_path.write_text(_build_markdown(report), encoding="utf-8")
    html_path.write_text(_build_html_dashboard(report), encoding="utf-8")

    return {"json": json_path, "md": md_path, "html": html_path}


def _build_markdown(report: dict[str, Any]) -> str:
    s = report["summary"]
    lines = [
        f"# UE5 Mobile Pipeline Gate 验收报告 — {report.get('project_label', 'UE5 Project')}",
        "",
        f"- **扫描路径**：`{report.get('scan_root', '/Game')}`",
        f"- **目标平台**：{report.get('target_platform', 'Mobile')}",
        f"- **CI 门禁结论**：`{s['gate_status']}`",
        f"- **统计总览**：扫描资产 `{s['total_assets_scanned']}` ｜ 违规总计 `{s['total_violations']}` ｜ **ERROR** `{s['errors']}` ｜ **WARN** `{s['warnings']}` ｜ 支持一键自动修复 `{s['auto_fixable']}`",
        "",
        "## 资产类型分布",
        "",
        "| 资产类型 | 扫描数量 |",
        "| :--- | :---: |",
    ]
    for cls_name, cnt in sorted(s["class_breakdown"].items(), key=lambda kv: kv[1], reverse=True):
        lines.append(f"| `{cls_name}` | {cnt} |")

    lines.extend([
        "",
        "## 违规规则 TOP 统计",
        "",
        "| 规则 ID | 触发次数 |",
        "| :--- | :---: |",
    ])
    for rid, cnt in s["rule_breakdown"].items():
        lines.append(f"| `{rid}` | {cnt} |")

    lines.extend([
        "",
        "## 违规明细（前 100 条，完整清单见 JSON / HTML 仪表盘）",
        "",
        "| 严重度 | 规则 ID | 资产类型 | 资产路径 | 问题描述 | 可自动修复 |",
        "| :---: | :--- | :--- | :--- | :--- | :---: |",
    ])
    sorted_vs = sorted(report["violations"], key=lambda v: (0 if v["severity"] == "ERROR" else 1, v["rule_id"], v["asset_path"]))
    for v in sorted_vs[:100]:
        fix_tag = f"✅ `{v['fix_action']}`" if v["auto_fixable"] else "人工处理"
        lines.append(
            f"| **{v['severity']}** | `{v['rule_id']}` | `{v['asset_class']}` | `{v['asset_path']}` | {v['message']} | {fix_tag} |"
        )

    return "\n".join(lines) + "\n"


def _build_html_dashboard(report: dict[str, Any]) -> str:
    payload_json = json.dumps(report, ensure_ascii=False)
    return f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>UE5 Mobile Pipeline Gate — 移动端资产合规门禁仪表盘</title>
<style>
  :root {{
    --bg: #0d1117;
    --panel: #161b22;
    --card: #1c222b;
    --border: #30363d;
    --text: #e6edf3;
    --muted: #8b949e;
    --accent: #58a6ff;
    --pass: #3fb950;
    --warn: #d29922;
    --err: #f85149;
  }}
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  body {{
    font-family: "Microsoft YaHei", "Segoe UI", system-ui, sans-serif;
    background: var(--bg);
    color: var(--text);
    padding: 24px 28px;
    line-height: 1.5;
  }}
  .header {{
    display: flex;
    justify-content: space-between;
    align-items: center;
    border-bottom: 1px solid var(--border);
    padding-bottom: 16px;
    margin-bottom: 20px;
  }}
  .header h1 {{ font-size: 20px; font-weight: 700; }}
  .header p {{ font-size: 13px; color: var(--muted); margin-top: 4px; }}
  .gate-pill {{
    font-size: 14px;
    font-weight: 700;
    padding: 6px 16px;
    border-radius: 99px;
    letter-spacing: 0.8px;
  }}
  .gate-pill.PASS {{ background: rgba(63,185,80,0.18); color: var(--pass); border: 1px solid var(--pass); }}
  .gate-pill.FAIL {{ background: rgba(248,81,73,0.18); color: var(--err); border: 1px solid var(--err); }}
  .kpi-grid {{
    display: grid;
    grid-template-columns: repeat(5, 1fr);
    gap: 12px;
    margin-bottom: 20px;
  }}
  .kpi {{
    background: var(--panel);
    border: 1px solid var(--border);
    border-radius: 8px;
    padding: 14px 16px;
  }}
  .kpi .val {{ font-size: 26px; font-weight: 700; }}
  .kpi .lbl {{ font-size: 12px; color: var(--muted); margin-top: 4px; }}
  .charts-row {{
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 14px;
    margin-bottom: 20px;
  }}
  .panel {{
    background: var(--panel);
    border: 1px solid var(--border);
    border-radius: 8px;
    padding: 16px;
  }}
  .panel h2 {{ font-size: 13px; color: var(--muted); text-transform: uppercase; letter-spacing: 0.6px; margin-bottom: 12px; }}
  .bar-row {{ display: flex; align-items: center; gap: 10px; margin-bottom: 8px; font-size: 12px; }}
  .bar-lbl {{ width: 155px; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }}
  .bar-track {{ flex: 1; height: 10px; background: #0d1117; border-radius: 5px; overflow: hidden; }}
  .bar-fill {{ height: 100%; background: var(--accent); border-radius: 5px; }}
  .bar-num {{ width: 42px; text-align: right; color: var(--muted); font-family: Consolas, monospace; }}
  .filters {{
    display: flex;
    gap: 10px;
    margin-bottom: 12px;
    flex-wrap: wrap;
  }}
  .filters input, .filters select {{
    background: #0d1117;
    color: var(--text);
    border: 1px solid var(--border);
    border-radius: 6px;
    padding: 6px 10px;
    font-size: 12px;
  }}
  .filters input {{ width: 280px; }}
  table {{ width: 100%; border-collapse: collapse; font-size: 12px; }}
  th, td {{ text-align: left; padding: 9px 10px; border-bottom: 1px solid var(--border); }}
  th {{ color: var(--muted); font-weight: 600; background: #12171f; position: sticky; top: 0; }}
  tr:hover td {{ background: rgba(88,166,255,0.05); }}
  code {{ font-family: Consolas, monospace; font-size: 11px; background: #0d1117; padding: 2px 5px; border-radius: 4px; }}
  .badge {{ font-size: 11px; font-weight: 700; padding: 2px 8px; border-radius: 99px; }}
  .badge.ERROR {{ background: rgba(248,81,73,0.18); color: var(--err); }}
  .badge.WARN {{ background: rgba(210,153,34,0.18); color: var(--warn); }}
  .fix-yes {{ color: var(--pass); font-weight: 600; }}
  .fix-no {{ color: var(--muted); }}
</style>
</head>
<body>
  <div class="header">
    <div>
      <h1>UE5 Mobile Pipeline Gate — 移动端资产合规门禁仪表盘</h1>
      <p id="metaLine"></p>
    </div>
    <div id="gatePill" class="gate-pill"></div>
  </div>

  <div class="kpi-grid" id="kpiGrid"></div>

  <div class="charts-row">
    <div class="panel">
      <h2>违规规则分布 (Rule Breakdown)</h2>
      <div id="ruleBars"></div>
    </div>
    <div class="panel">
      <h2>扫描资产类别分布 (Asset Classes)</h2>
      <div id="classBars"></div>
    </div>
  </div>

  <div class="panel">
    <h2>逐资产违规与自动修复清单</h2>
    <div class="filters">
      <input id="searchInput" type="text" placeholder="按资产路径、名称或规则过滤...">
      <select id="sevFilter">
        <option value="ALL">全部严重度</option>
        <option value="ERROR">仅 ERROR (阻断)</option>
        <option value="WARN">仅 WARN (预警)</option>
      </select>
      <select id="clsFilter">
        <option value="ALL">全部资产类型</option>
      </select>
      <select id="fixFilter">
        <option value="ALL">全部修复类型</option>
        <option value="YES">仅支持一键 Auto-Fix</option>
        <option value="NO">需人工处理</option>
      </select>
      <span id="countLabel" style="font-size:12px;color:var(--muted);align-self:center;margin-left:auto;"></span>
    </div>
    <div style="max-height:540px;overflow-y:auto;">
      <table>
        <thead>
          <tr>
            <th style="width:78px;">严重度</th>
            <th style="width:145px;">规则 ID</th>
            <th style="width:110px;">资产类型</th>
            <th style="width:28%;">资产路径</th>
            <th>移动端红线问题描述</th>
            <th style="width:140px;">修复策略</th>
          </tr>
        </thead>
        <tbody id="tbody"></tbody>
      </table>
    </div>
  </div>

<script>
const REPORT = {payload_json};
const s = REPORT.summary;

document.getElementById("metaLine").textContent =
  `工程：${{REPORT.project_label || 'UE5 Project'}} ｜ 扫描目录：${{REPORT.scan_root || '/Game'}} ｜ 目标平台：${{REPORT.target_platform}}`;

const pill = document.getElementById("gatePill");
pill.textContent = `CI GATE: ${{s.gate_status}}`;
pill.classList.add(s.gate_status);

document.getElementById("kpiGrid").innerHTML = `
  <div class="kpi"><div class="val">${{s.total_assets_scanned}}</div><div class="lbl">扫描 UE5 资产总数</div></div>
  <div class="kpi"><div class="val" style="color:var(--err)">${{s.errors}}</div><div class="lbl">ERROR (阻断级红线)</div></div>
  <div class="kpi"><div class="val" style="color:var(--warn)">${{s.warnings}}</div><div class="lbl">WARN (预警项)</div></div>
  <div class="kpi"><div class="val" style="color:var(--pass)">${{s.auto_fixable}}</div><div class="lbl">支持一键 Auto-Fix</div></div>
  <div class="kpi"><div class="val" style="color:var(--accent)">${{s.total_violations}}</div><div class="lbl">违规条目总计</div></div>
`;

function renderBars(containerId, obj, color) {{
  const entries = Object.entries(obj || {{}});
  const maxV = Math.max(1, ...entries.map(e => e[1]));
  document.getElementById(containerId).innerHTML = entries.length === 0
    ? '<div style="color:var(--muted);font-size:12px;">无数据</div>'
    : entries.map(([k, v]) => `
      <div class="bar-row">
        <div class="bar-lbl" title="${{k}}"><code>${{k}}</code></div>
        <div class="bar-track"><div class="bar-fill" style="width:${{(v/maxV*100).toFixed(1)}}%;background:${{color}}"></div></div>
        <div class="bar-num">${{v}}</div>
      </div>
    `).join("");
}}
renderBars("ruleBars", s.rule_breakdown, "#f85149");
renderBars("classBars", s.class_breakdown, "#58a6ff");

const clsSelect = document.getElementById("clsFilter");
Object.keys(s.class_breakdown || {{}}).forEach(c => {{
  const opt = document.createElement("option");
  opt.value = c; opt.textContent = c;
  clsSelect.appendChild(opt);
}});

const allVs = [...(REPORT.violations || [])].sort((a, b) =>
  (a.severity === "ERROR" ? 0 : 1) - (b.severity === "ERROR" ? 0 : 1) || a.rule_id.localeCompare(b.rule_id)
);

function renderTable() {{
  const q = document.getElementById("searchInput").value.trim().toLowerCase();
  const sev = document.getElementById("sevFilter").value;
  const cls = document.getElementById("clsFilter").value;
  const fix = document.getElementById("fixFilter").value;

  const filtered = allVs.filter(v => {{
    if (sev !== "ALL" && v.severity !== sev) return false;
    if (cls !== "ALL" && v.asset_class !== cls) return false;
    if (fix === "YES" && !v.auto_fixable) return false;
    if (fix === "NO" && v.auto_fixable) return false;
    if (q && !(v.asset_path.toLowerCase().includes(q) || v.rule_id.toLowerCase().includes(q) || v.message.toLowerCase().includes(q))) return false;
    return true;
  }});

  document.getElementById("countLabel").textContent = `显示 ${{filtered.length}} / ${{allVs.length}} 条`;
  document.getElementById("tbody").innerHTML = filtered.map(v => `
    <tr>
      <td><span class="badge ${{v.severity}}">${{v.severity}}</span></td>
      <td><code>${{v.rule_id}}</code></td>
      <td><code>${{v.asset_class}}</code></td>
      <td style="word-break:break-all;"><code>${{v.asset_path}}</code></td>
      <td>${{v.message}}</td>
      <td>${{v.auto_fixable ? `<span class="fix-yes">✅ ${{v.fix_action}}</span>` : '<span class="fix-no">人工精修</span>'}}</td>
    </tr>
  `).join("");
}}

["searchInput", "sevFilter", "clsFilter", "fixFilter"].forEach(id =>
  document.getElementById(id).addEventListener("input", renderTable)
);
renderTable();
</script>
</body>
</html>
"""
