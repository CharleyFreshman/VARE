"""生成 VARE 静态可视化：实验仪表盘 + 单任务轨迹回放。

用法：
    python visualization/build.py            # 生成到 visualization/out/
    python visualization/build.py --runs 20  # 只回放最近 20 次运行
"""

from __future__ import annotations

import argparse
import html
import json
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LOGS_DIR = ROOT / "logs"
EXPS_DIR = ROOT / "experiments"
OUT_DIR = Path(__file__).resolve().parent / "out"


def read_json(path: Path):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return None


def read_events(path: Path) -> list[dict]:
    events = []
    if not path.exists():
        return events
    with path.open(encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if not line:
                continue
            try:
                events.append(json.loads(line))
            except json.JSONDecodeError:
                continue
    return events


def collapse_steps(events: list[dict], max_chars: int = 6000) -> dict:
    """把 assistant/tool 事件按 step 合并成可逐步翻页的时间线。"""
    start = next((e for e in events if e.get("type") == "run_start"), {})
    steps: dict[int, dict] = {}
    order: list[int] = []
    for ev in events:
        kind = ev.get("type")
        if kind == "assistant":
            idx = ev.get("step")
            if idx not in steps:
                steps[idx] = {"step": idx, "thought": "", "calls": []}
                order.append(idx)
            text = ev.get("content")
            if text:
                steps[idx]["thought"] = str(text)[:max_chars]
            for call in ev.get("tool_calls") or []:
                steps[idx]["calls"].append(
                    {
                        "name": call.get("name"),
                        "args": call.get("arguments"),
                        "observation": "",
                        "ok": None,
                    }
                )
        elif kind == "tool":
            idx = ev.get("step")
            if idx not in steps:
                steps[idx] = {"step": idx, "thought": "", "calls": []}
                order.append(idx)
            name = ev.get("name")
            calls = steps[idx]["calls"]
            target = next((c for c in calls if c["name"] == name and not c["observation"]), None)
            if target is None:
                target = {"name": name, "args": ev.get("arguments"), "observation": "", "ok": None}
                calls.append(target)
            target["observation"] = str(ev.get("observation") or "")[:max_chars]
            target["ok"] = ev.get("ok")
    return {
        "goal": start.get("goal"),
        "model": start.get("model"),
        "max_steps": start.get("max_steps"),
        "system_prompt": start.get("system_prompt"),
        "steps": [steps[i] for i in order],
    }


def collect_runs(limit: int) -> list[dict]:
    runs = []
    if not LOGS_DIR.exists():
        return runs
    dirs = sorted((p for p in LOGS_DIR.iterdir() if p.is_dir()), key=lambda p: p.stat().st_mtime, reverse=True)
    for d in dirs:
        result = read_json(d / "result.json")
        if not result:
            continue
        runs.append(
            {
                "run_id": result.get("run_id") or d.name,
                "result": result,
                "timeline": collapse_steps(read_events(d / "trajectory.jsonl")),
            }
        )
        if len(runs) >= limit:
            break
    return runs


def metric_block(report: dict) -> dict:
    m = report.get("metrics") or {}
    return {
        "suite": report.get("suite"),
        "strategy": report.get("strategy"),
        "model": report.get("model"),
        "tasks": m.get("task_count"),
        "success_rate": m.get("success_rate"),
        "avg_tokens": m.get("avg_tokens"),
        "avg_steps": m.get("avg_steps"),
        "invalid_call_rate": m.get("invalid_call_rate"),
        "avg_wall_clock_s": m.get("avg_wall_clock_s"),
    }


def collect_reports() -> list[dict]:
    rows = []
    for path in sorted(EXPS_DIR.rglob("report.json")):
        report = read_json(path)
        if not isinstance(report, dict) or "metrics" not in report:
            continue
        row = metric_block(report)
        row["path"] = str(path.relative_to(ROOT)).replace("\\", "/")
        rows.append(row)
    return rows


def strategy_panels(rows: list[dict]) -> list[dict]:
    """同一 suite 内多策略并排，取 w3 31 题矩阵。"""
    matrix = [r for r in rows if r["suite"] == "w3" and r["strategy"] and r["tasks"] == 31.0]
    if not matrix:
        return []
    matrix.sort(key=lambda r: r["success_rate"] or 0, reverse=True)
    return matrix


def memory_panels() -> list[dict]:
    panels = []
    gate = read_json(EXPS_DIR / "20261230-gate-merged-report.json")
    if gate and gate.get("blocks", {}).get("all"):
        blocks = gate["blocks"]["all"]
        base = blocks["no_memory"]["rate"] if "rate" in blocks.get("no_memory", {}) else blocks["evidence_guided"]["base_rate"]
        n = blocks["evidence_guided"]["n"]
        units = [{"label": "No Memory", "rate": base, "note": f"{n} 对"}]
        for key, name in (("evidence_guided", "Evidence-Guided"), ("family_gated", "Family-Gated")):
            b = blocks[key]
            rate = b.get("rate", b.get("arm_rate"))
            units.append(
                {
                    "label": name,
                    "rate": rate,
                    "note": f"Δ{b['gain']:+.3f} · {b['wins']}胜{b['losses']}负 · p={b['p']}",
                }
            )
        panels.append(
            {
                "title": "Family-Gated 验证（20 题 × 3 重 = 60 对）",
                "units": units,
                "footnote": "门控族仅 contract/state-machine 注入；对照组为 cache/permissions/numeric。"
                "来源 experiments/20261230-gate-merged-report.json",
            }
        )
    paired = read_json(EXPS_DIR / "20261228-paired4-merged-report.json")
    if paired and paired.get("arms"):
        arms = paired["arms"]
        n = len(paired.get("pairs") or []) or 1
        units = [
            {"label": name, "rate": arms[key]["ok"] / n, "note": f"{arms[key]['ok']}/{n} · {arms[key]['mean_tokens']} tok/题"}
            for key, name in (
                ("no_memory", "No Memory"),
                ("raw_episodic", "Raw Episodic"),
                ("evidence_guided", "Evidence-Guided"),
            )
            if key in arms
        ]
        panels.append(
            {
                "title": "三臂配对（20 留出题 × 1 次）",
                "units": units,
                "footnote": "来源 experiments/20261228-paired4-merged-report.json",
            }
        )
    return panels


DASHBOARD_JS = """
const DATA = __DATA__;

function el(tag, cls, text) {
  const node = document.createElement(tag);
  if (cls) node.className = cls;
  if (text !== undefined && text !== null) node.textContent = String(text);
  return node;
}

function bars(units, maxRate) {
  const wrap = el('div', 'bars');
  const peak = maxRate || Math.max(...units.map(u => u.rate || 0), 0.01);
  for (const u of units) {
    const row = el('div', 'bar-row');
    row.appendChild(el('div', 'bar-label', u.label));
    const track = el('div', 'bar-track');
    const fill = el('div', 'bar-fill');
    fill.style.width = ((u.rate || 0) / peak * 100).toFixed(1) + '%';
    fill.dataset.rate = (u.rate || 0).toFixed(3);
    if (u.tone) fill.classList.add(u.tone);
    track.appendChild(fill);
    track.appendChild(el('div', 'bar-value', ((u.rate || 0) * 100).toFixed(1) + '%'));
    row.appendChild(track);
    if (u.note) row.appendChild(el('div', 'bar-note', u.note));
    wrap.appendChild(row);
  }
  return wrap;
}

function card(title, subtitle, body, footnote) {
  const box = el('section', 'card');
  box.appendChild(el('h2', null, title));
  if (subtitle) box.appendChild(el('p', 'sub', subtitle));
  box.appendChild(body);
  if (footnote) box.appendChild(el('p', 'foot', footnote));
  return box;
}

function renderSummary() {
  const grid = document.getElementById('summary');
  const cards = [
    ['本地运行', DATA.runs.length, 'logs/ 可直接回放'],
    ['实验报告', DATA.reports.length, 'experiments/**/report.json'],
    ['可视化生成', DATA.generated_at, '离线静态页面'],
  ];
  for (const [k, v, s] of cards) {
    const node = el('div', 'stat');
    node.appendChild(el('div', 'stat-value', v));
    node.appendChild(el('div', 'stat-label', k));
    node.appendChild(el('div', 'stat-sub', s));
    grid.appendChild(node);
  }
}

function renderMemory() {
  const host = document.getElementById('memory');
  if (!DATA.memory.length) { host.appendChild(el('p', 'foot', '未找到记忆汇总报告')); return; }
  for (const panel of DATA.memory) {
    const units = panel.units.map((u, i) => ({...u, tone: i === 0 ? 'muted' : ''}));
    host.appendChild(card(panel.title, null, bars(units, 0.6), panel.footnote));
  }
}

function renderStrategy() {
  const host = document.getElementById('strategy');
  if (!DATA.strategy.length) { host.appendChild(el('p', 'foot', '未找到同套件多策略报告')); return; }
  const units = DATA.strategy.map(r => ({
    label: r.strategy,
    rate: r.success_rate,
    note: `${r.tasks} 题 · ${Math.round(r.avg_tokens)} tok/题 · ${(r.avg_steps || 0).toFixed(1)} 步`,
  }));
  const table = el('table');
  table.appendChild(el('caption', null, 'w3 31 题矩阵原始口径（同模型，未做等预算复核）'));
  const head = el('tr');
  for (const h of ['策略', '成功率', '题数', '平均 Token', '平均步数', '无效调用率']) head.appendChild(el('th', null, h));
  table.appendChild(head);
  for (const r of DATA.strategy) {
    const tr = el('tr');
    tr.appendChild(el('td', null, r.strategy));
    tr.appendChild(el('td', null, ((r.success_rate || 0) * 100).toFixed(1) + '%'));
    tr.appendChild(el('td', null, r.tasks));
    tr.appendChild(el('td', null, Math.round(r.avg_tokens || 0)));
    tr.appendChild(el('td', null, (r.avg_steps || 0).toFixed(1)));
    tr.appendChild(el('td', null, ((r.invalid_call_rate || 0) * 100).toFixed(1) + '%'));
    table.appendChild(tr);
  }
  host.appendChild(card('执行策略对比', '验证反馈是唯一稳定正收益的策略', bars(units, 0.5), null));
  host.appendChild(card('矩阵明细', null, table, null));
}

function renderRuns() {
  const host = document.getElementById('runs');
  const table = el('table');
  const head = el('tr');
  for (const h of ['任务', '结束原因', '步数', '工具调用', 'Token', '墙钟(s)', '回放']) head.appendChild(el('th', null, h));
  table.appendChild(head);
  for (const run of DATA.runs) {
    const r = run.result;
    const tr = el('tr');
    tr.appendChild(el('td', null, r.task_id));
    tr.appendChild(el('td', null, r.stop_reason));
    tr.appendChild(el('td', null, r.steps));
    tr.appendChild(el('td', null, r.tool_calls));
    tr.appendChild(el('td', null, (r.usage || {}).total_tokens));
    tr.appendChild(el('td', null, (r.wall_clock_s || 0).toFixed(1)));
    const link = el('a', null, '打开');
    link.href = 'replay/' + run.run_id + '.html';
    const td = el('td');
    td.appendChild(link);
    tr.appendChild(td);
    table.appendChild(tr);
  }
  host.appendChild(card('本地运行轨迹', '点击「打开」逐步翻看工具调用与观察结果', table, null));
}

function renderReports() {
  const host = document.getElementById('reports');
  const table = el('table');
  const head = el('tr');
  for (const h of ['套件', '策略', '题数', '成功率', '平均 Token', '路径']) head.appendChild(el('th', null, h));
  table.appendChild(head);
  for (const r of DATA.reports) {
    const tr = el('tr');
    tr.appendChild(el('td', null, r.suite));
    tr.appendChild(el('td', null, r.strategy || '-'));
    tr.appendChild(el('td', null, r.tasks));
    tr.appendChild(el('td', null, ((r.success_rate || 0) * 100).toFixed(1) + '%'));
    tr.appendChild(el('td', null, Math.round(r.avg_tokens || 0)));
    const td = el('td', 'path', r.path);
    tr.appendChild(td);
    table.appendChild(tr);
  }
  host.appendChild(card('实验报告清单', null, table, null));
}

renderSummary();
renderMemory();
renderStrategy();
renderRuns();
renderReports();
"""


W4_JS = """
const DATA = __DATA__;

function el(tag, cls, text) {
  const node = document.createElement(tag);
  if (cls) node.className = cls;
  if (text !== undefined && text !== null) node.textContent = String(text);
  return node;
}

function card(title, subtitle, body, footnote) {
  const box = el('section', 'card');
  box.appendChild(el('h2', null, title));
  if (subtitle) box.appendChild(el('p', 'sub', subtitle));
  box.appendChild(body);
  if (footnote) box.appendChild(el('p', 'foot', footnote));
  return box;
}

function ciRow(arm) {
  const ci = arm.ci95 || arm.ci || [arm.rate, arm.rate];
  const row = el('div', 'bar-row');
  row.appendChild(el('div', 'bar-label', arm.label));
  const track = el('div', 'bar-track');
  const band = el('div', 'ci-band');
  band.style.left = (ci[0] * 100).toFixed(1) + '%';
  band.style.width = Math.max((ci[1] - ci[0]) * 100, 0.6).toFixed(1) + '%';
  track.appendChild(band);
  const dot = el('div', 'ci-dot');
  dot.style.left = (arm.rate * 100).toFixed(1) + '%';
  track.appendChild(dot);
  row.appendChild(track);
  row.appendChild(el('div', 'bar-note',
    `${(arm.rate * 100).toFixed(1)}% [${(ci[0] * 100).toFixed(1)}, ${(ci[1] * 100).toFixed(1)}] · ${arm.ok}/${arm.n}`));
  return row;
}

function renderUncertainty() {
  const host = document.getElementById('uncertainty');
  const labels = {all: '全部 20 题', gated_fams: '门控族（contract + state-machine）', control_fams: '对照族（cache / permissions / numeric）'};
  for (const [key, blk] of Object.entries(DATA.blocks)) {
    const wrap = el('div', 'bars');
    for (const aname of DATA.arms) {
      wrap.appendChild(ciRow({label: aname, ...blk[aname]}));
    }
    const pairs = Object.entries(blk).filter(([k, v]) => v && v.wins !== undefined)
      .map(([k, v]) => `${k}: Δ${(v.gain * 100).toFixed(1)}pp · ${v.wins}胜${v.losses}负${v.ties}平 · McNemar p=${v.p}`).join('；');
    host.appendChild(card(labels[key] || key, `点估计与 Wilson 95% 置信区间（n=${blk.no_memory.n}）`, wrap, pairs));
  }
}

function renderGrid() {
  const host = document.getElementById('grid');
  const table = el('table');
  const head = el('tr');
  for (const h of ['任务', '族', ...DATA.arms, '胜负']) head.appendChild(el('th', null, h));
  table.appendChild(head);
  const tone = {no_memory: '#9aa1ad', evidence_guided: '#3b6ea5', family_gated: '#2f855a'};
  for (const row of DATA.grid) {
    const tr = el('tr');
    tr.appendChild(el('td', null, row.task_id));
    tr.appendChild(el('td', null, row.family));
    for (const arm of DATA.arms) {
      const cell = el('td');
      for (const flag of row.arms[arm]) {
        const dot = el('span', 'dot' + (flag ? ' on' : ' off'));
        dot.style.color = tone[arm] || '#333';
        dot.title = flag ? '成功' : '失败';
        cell.appendChild(dot);
      }
      tr.appendChild(cell);
    }
    tr.appendChild(el('td', null, row.marks.join(' ')));
    table.appendChild(tr);
  }
  host.appendChild(card('反事实网格（每题 3 次重复）', '● 绿=成功 ○ 灰=失败；末列为记忆臂相对 No Memory 的胜/负记录', table,
    '数据源 experiments/20261230-gate-merged-report.json（60 对配对）'));
}

function renderTransfer(listId, rows, mode) {
  const host = document.getElementById(listId);
  if (!rows.length) { host.appendChild(el('p', 'foot', '无记录')); return; }
  const table = el('table');
  const head = el('tr');
  for (const h of ['任务', '族', '重复', '记忆臂', '注入记忆', '注入 Token', '步数 记忆/基线', '结束原因 记忆/基线', 'Token 差', '轨迹']) {
    head.appendChild(el('th', null, h));
  }
  table.appendChild(head);
  for (const r of rows) {
    const tr = el('tr');
    tr.appendChild(el('td', null, r.task_id));
    tr.appendChild(el('td', null, r.family));
    tr.appendChild(el('td', null, 'r' + r.repeat));
    tr.appendChild(el('td', null, r.arm));
    tr.appendChild(el('td', 'path', (r.memory_ids || []).join(', ') || '无'));
    tr.appendChild(el('td', null, r.injected_tokens));
    tr.appendChild(el('td', null, `${r.steps_arm} / ${r.steps_base}`));
    tr.appendChild(el('td', null, `${r.stop_arm} / ${r.stop_base}`));
    tr.appendChild(el('td', null, (r.tokens_arm - r.tokens_base > 0 ? '+' : '') + (r.tokens_arm - r.tokens_base)));
    const td = el('td');
    if (r.has_trace) {
      const link = el('a', null, '回放');
      link.href = 'replay/' + r.run_id_arm + '.html';
      td.appendChild(link);
    } else {
      td.appendChild(el('span', 'foot', '—'));
    }
    tr.appendChild(td);
    table.appendChild(tr);
  }
  host.appendChild(card(mode === 'neg' ? '负迁移明细（基线通过、记忆臂失败）' : '正迁移明细（基线失败、记忆臂通过）',
    null, table, null));
}

function renderFamily() {
  const host = document.getElementById('family');
  const table = el('table');
  const head = el('tr');
  for (const h of ['族', 'n', 'No Memory', 'Evidence-Guided', 'Family-Gated', 'Gated Δ', 'Gated 胜/负']) head.appendChild(el('th', null, h));
  table.appendChild(head);
  for (const [f, blk] of Object.entries(DATA.by_family)) {
    const tr = el('tr');
    const g = blk.family_gated;
    tr.appendChild(el('td', null, f));
    tr.appendChild(el('td', null, blk.no_memory.n));
    tr.appendChild(el('td', null, `${(blk.no_memory.rate * 100).toFixed(0)}%`));
    tr.appendChild(el('td', null, `${(blk.evidence_guided.rate * 100).toFixed(0)}%`));
    tr.appendChild(el('td', null, `${(g.rate * 100).toFixed(0)}%`));
    tr.appendChild(el('td', null, (g.gain * 100).toFixed(1) + 'pp'));
    tr.appendChild(el('td', null, `${g.wins}/${g.losses}`));
    table.appendChild(tr);
  }
  host.appendChild(card('分族收益', 'state-machine 是唯一两次实验都为正的族；cache/permissions 注入后归零', table, null));
}

function renderEarlyStops() {
  const host = document.getElementById('early');
  const rows = DATA.early;
  if (!rows.length) { host.appendChild(card('早停检查', null, el('p', 'foot', '未发现记忆臂早停'), null)); return; }
  const table = el('table');
  const head = el('tr');
  for (const h of ['任务', '族', '记忆臂', '记忆步数', '基线步数', '记忆结束原因', '基线结束原因']) head.appendChild(el('th', null, h));
  table.appendChild(head);
  for (const r of rows) {
    const tr = el('tr');
    for (const v of [r.task_id, r.family, r.arm, r.steps_arm, r.steps_base, r.stop_arm, r.stop_base]) tr.appendChild(el('td', null, v));
    table.appendChild(tr);
  }
  host.appendChild(card('记忆臂早停', '记忆臂步数不足基线一半且未正常结束的配对', table, null));
}

renderUncertainty();
renderGrid();
renderTransfer('neg', DATA.negative_transfer, 'neg');
renderTransfer('pos', DATA.positive_transfer, 'pos');
renderFamily();
renderEarlyStops();
"""


REPLAY_JS = """
const DATA = __DATA__;

function el(tag, cls, text) {
  const node = document.createElement(tag);
  if (cls) node.className = cls;
  if (text !== undefined && text !== null) node.textContent = String(text);
  return node;
}

let cursor = 0;
const steps = DATA.timeline.steps;

function renderHeader() {
  const host = document.getElementById('meta');
  const r = DATA.result;
  const items = [
    ['任务', r.task_id],
    ['模型', r.model],
    ['结束原因', r.stop_reason],
    ['步数', r.steps],
    ['工具调用', r.tool_calls],
    ['Token', (r.usage || {}).total_tokens],
    ['墙钟', (r.wall_clock_s || 0).toFixed(1) + 's'],
  ];
  for (const [k, v] of items) {
    const cell = el('div', 'meta-cell');
    cell.appendChild(el('div', 'meta-key', k));
    cell.appendChild(el('div', 'meta-value', v));
    host.appendChild(cell);
  }
  if (DATA.timeline.goal) {
    const goal = document.getElementById('goal');
    goal.appendChild(el('h3', null, '任务目标'));
    goal.appendChild(el('pre', 'goal-text', DATA.timeline.goal));
  }
}

function prettyArgs(args) {
  try { return JSON.stringify(args, null, 2); } catch (e) { return String(args); }
}

function diffBlock(call) {
  const wrap = el('div', 'diff');
  const args = call.args || {};
  if (args.old_string !== undefined) {
    wrap.appendChild(el('div', 'diff-label', 'old_string'));
    wrap.appendChild(el('pre', 'diff-del', args.old_string));
  }
  if (args.new_string !== undefined) {
    wrap.appendChild(el('div', 'diff-label', 'new_string'));
    wrap.appendChild(el('pre', 'diff-add', args.new_string));
  }
  return wrap.children.length ? wrap : null;
}

function renderStep() {
  const host = document.getElementById('step');
  host.innerHTML = '';
  const idx = document.getElementById('idx');
  const bar = document.getElementById('progress');
  if (!steps.length) { host.appendChild(el('p', 'foot', '该轨迹没有可展示的步骤')); return; }
  const step = steps[cursor];
  idx.textContent = `第 ${cursor + 1} / ${steps.length} 步（step ${step.step}）`;
  bar.style.width = ((cursor + 1) / steps.length * 100).toFixed(1) + '%';
  if (step.thought) {
    const box = el('div', 'block');
    box.appendChild(el('h3', null, '模型说明'));
    box.appendChild(el('pre', null, step.thought));
    host.appendChild(box);
  }
  if (!step.calls.length && !step.thought) host.appendChild(el('p', 'foot', '该步没有工具调用'));
  for (const call of step.calls) {
    const box = el('div', 'block');
    const head = el('div', 'call-head');
    head.appendChild(el('span', 'tool-name', call.name));
    const flag = el('span', call.ok === false ? 'badge bad' : 'badge ok', call.ok === false ? 'ERROR' : 'ok');
    head.appendChild(flag);
    box.appendChild(head);
    const diff = diffBlock(call);
    if (diff) {
      box.appendChild(diff);
    } else {
      box.appendChild(el('pre', 'args', prettyArgs(call.args)));
    }
    if (call.observation) {
      box.appendChild(el('div', 'obs-label', '工具返回'));
      box.appendChild(el('pre', 'obs', call.observation));
    }
    host.appendChild(box);
  }
}

function go(delta) {
  const next = Math.min(Math.max(cursor + delta, 0), Math.max(steps.length - 1, 0));
  if (next === cursor) return;
  cursor = next;
  renderStep();
}

document.getElementById('prev').onclick = () => go(-1);
document.getElementById('next').onclick = () => go(1);
document.getElementById('all').onclick = () => {
  cursor = Math.max(steps.length - 1, 0);
  renderStep();
};
document.addEventListener('keydown', (e) => {
  if (e.key === 'ArrowLeft') go(-1);
  if (e.key === 'ArrowRight') go(1);
});
renderHeader();
renderStep();
"""


STYLE = """
:root { --bg:#f7f8fa; --card:#fff; --ink:#1f2430; --muted:#6b7280; --line:#e5e7eb;
        --accent:#3b6ea5; --ok:#2f855a; --bad:#c53030; --del:#fde8e8; --add:#e6f4ea; }
* { box-sizing: border-box; }
body { margin:0; background:var(--bg); color:var(--ink);
       font-family: -apple-system, "Segoe UI", "Microsoft YaHei", sans-serif; font-size:15px; line-height:1.6; }
header.top { background:#fff; border-bottom:1px solid var(--line); padding:22px 32px; }
header.top h1 { margin:0 0 6px; font-size:22px; }
header.top p { margin:0; color:var(--muted); font-size:13px; }
main { max-width:1180px; margin:0 auto; padding:24px 32px 60px; }
#summary { display:grid; grid-template-columns:repeat(auto-fit, minmax(200px, 1fr)); gap:14px; margin-bottom:22px; }
.stat { background:var(--card); border:1px solid var(--line); border-radius:10px; padding:16px 18px; }
.stat-value { font-size:22px; font-weight:600; }
.stat-label { font-size:13px; color:var(--muted); margin-top:2px; }
.stat-sub { font-size:12px; color:#9aa1ad; margin-top:6px; }
.card { background:var(--card); border:1px solid var(--line); border-radius:10px; padding:20px 22px; margin-bottom:18px; }
.card h2 { margin:0 0 4px; font-size:17px; }
.card .sub { margin:0 0 14px; color:var(--muted); font-size:13px; }
.card .foot { margin:12px 0 0; color:#9aa1ad; font-size:12px; }
.bars { display:flex; flex-direction:column; gap:10px; }
.bar-row { display:grid; grid-template-columns:150px 1fr 200px; align-items:center; gap:12px; }
.bar-label { font-size:13px; color:var(--ink); }
.bar-track { position:relative; background:#eef1f5; border-radius:6px; height:22px; }
.bar-fill { position:absolute; inset:0 auto 0 0; background:var(--accent); border-radius:6px; }
.bar-fill.muted { background:#9aa1ad; }
.bar-value { position:absolute; right:8px; top:0; font-size:12px; line-height:22px; color:#111; font-weight:600; }
.bar-note { font-size:12px; color:var(--muted); }
table { width:100%; border-collapse:collapse; font-size:13px; }
caption { text-align:left; color:var(--muted); font-size:12px; padding-bottom:8px; }
th, td { text-align:left; padding:7px 10px; border-bottom:1px solid var(--line); vertical-align:top; }
th { color:var(--muted); font-weight:600; background:#fbfcfd; }
td.path { color:#9aa1ad; font-family:Consolas, monospace; font-size:11px; word-break:break-all; }
a { color:var(--accent); text-decoration:none; }
a:hover { text-decoration:underline; }
/* replay */
.replay main { max-width:1000px; }
#meta { display:grid; grid-template-columns:repeat(auto-fit, minmax(120px, 1fr)); gap:10px;
        background:var(--card); border:1px solid var(--line); border-radius:10px; padding:14px 16px; margin-bottom:14px; }
.meta-key { font-size:11px; color:var(--muted); }
.meta-value { font-size:15px; font-weight:600; }
#goal { background:var(--card); border:1px solid var(--line); border-radius:10px; padding:14px 16px; margin-bottom:14px; }
#goal h3 { margin:0 0 8px; font-size:13px; color:var(--muted); }
.goal-text { margin:0; white-space:pre-wrap; font-size:13px; font-family:inherit; }
.controls { display:flex; align-items:center; gap:12px; margin-bottom:10px; }
.controls button { border:1px solid var(--line); background:#fff; border-radius:8px; padding:7px 16px; cursor:pointer; font-size:13px; }
.controls button:hover { background:#f0f3f7; }
#idx { font-size:13px; color:var(--muted); }
.progress-track { height:4px; background:#e6eaf0; border-radius:3px; margin-bottom:14px; }
.progress-fill { height:4px; background:var(--accent); border-radius:3px; transition:width .18s ease; }
.block { background:var(--card); border:1px solid var(--line); border-radius:10px; padding:14px 16px; margin-bottom:12px; }
.block h3 { margin:0 0 8px; font-size:13px; color:var(--muted); }
.call-head { display:flex; align-items:center; gap:10px; margin-bottom:8px; }
.tool-name { font-family:Consolas, monospace; font-size:13px; font-weight:600; color:var(--accent); }
.badge { font-size:11px; padding:1px 8px; border-radius:10px; }
.badge.ok { background:var(--add); color:var(--ok); }
.badge.bad { background:var(--del); color:var(--bad); }
pre { margin:0; white-space:pre-wrap; word-break:break-word; font-family:Consolas, "Courier New", monospace; font-size:12.5px; }
pre.args { background:#f6f8fa; border-radius:6px; padding:10px 12px; }
pre.obs { background:#f8fafc; border:1px solid var(--line); border-radius:6px; padding:10px 12px; max-height:420px; overflow:auto; }
.obs-label, .diff-label { font-size:11px; color:var(--muted); margin:10px 0 4px; }
.diff pre { border-radius:6px; padding:8px 10px; }
pre.diff-del { background:var(--del); }
pre.diff-add { background:var(--add); }
/* w4 explorer */
.ci-band { position:absolute; top:6px; height:10px; background:rgba(59,110,165,.25); border-radius:4px; }
.ci-dot { position:absolute; top:2px; width:2px; height:18px; background:var(--accent); }
.dot { display:inline-block; width:9px; height:9px; border-radius:50%; margin-right:5px; border:1px solid currentColor; }
.dot.on { background:currentColor; }
.dot.off { background:transparent; opacity:.4; }
nav.crumbs { font-size:13px; margin-bottom:14px; }
"""


def build_w4_payload() -> dict | None:
    gate = read_json(EXPS_DIR / "20261230-gate-merged-report.json")
    if not gate or not gate.get("pairs"):
        return None
    arms = gate.get("arms") or ["no_memory", "evidence_guided", "family_gated"]
    base = "no_memory"
    grid: dict[str, dict] = {}
    for p in gate["pairs"]:
        row = grid.setdefault(
            p["task_id"],
            {"task_id": p["task_id"], "family": p.get("family", "?"), "arms": {a: [] for a in arms}, "marks": []},
        )
        for arm in arms:
            row["arms"][arm].append(bool(p[arm]["success"]))
    for row in grid.values():
        marks = []
        for arm in arms[1:]:
            w = sum(1 for x, b in zip(row["arms"][arm], row["arms"][base]) if x and not b)
            l = sum(1 for x, b in zip(row["arms"][arm], row["arms"][base]) if b and not x)
            if w or l:
                marks.append(f"{arm}:+{w}/-{l}")
        row["marks"] = marks or ["—"]

    keep = ("task_id", "family", "repeat", "arm", "memory_ids", "injected_tokens", "steps_arm",
            "steps_base", "stop_arm", "stop_base", "tokens_arm", "tokens_base", "run_id_arm")
    have = {p.name for p in LOGS_DIR.iterdir() if p.is_dir()} if LOGS_DIR.exists() else set()

    def slim(rows: list[dict]) -> list[dict]:
        out = []
        for r in rows:
            item = {k: r.get(k) for k in keep}
            item["has_trace"] = bool(item.get("run_id_arm") and item["run_id_arm"] in have)
            out.append(item)
        return out

    early = []
    for p in gate["pairs"]:
        b = p[base]
        for arm in arms[1:]:
            x = p[arm]
            if (
                b.get("stop_reason") == "completed"
                and x.get("stop_reason") != "completed"
                and x["steps"] * 2 < max(b["steps"], 1)
            ):
                early.append(
                    {
                        "task_id": p["task_id"], "family": p.get("family", "?"), "arm": arm,
                        "steps_arm": x["steps"], "steps_base": b["steps"],
                        "stop_arm": x.get("stop_reason"), "stop_base": b.get("stop_reason"),
                    }
                )
    return {
        "arms": arms,
        "blocks": gate.get("blocks", {}),
        "by_family": gate.get("by_family", {}),
        "grid": [grid[t] for t in sorted(grid)],
        "negative_transfer": slim(gate.get("negative_transfer") or []),
        "positive_transfer": slim(gate.get("positive_transfer") or []),
        "early": early,
    }


def write_w4(payload: dict) -> Path:
    page = f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>W4 记忆研究分析</title>
<style>{STYLE}</style>
</head>
<body>
<header class="top">
  <h1>W4 记忆研究分析</h1>
  <p>Family-Gated Memory 验证：置信区间、反事实配对、负迁移与分族收益</p>
</header>
<main>
  <nav class="crumbs"><a href="index.html">← 返回仪表盘</a></nav>
  <div id="uncertainty"></div>
  <div id="grid"></div>
  <div id="neg"></div>
  <div id="pos"></div>
  <div id="family"></div>
  <div id="early"></div>
</main>
<script>{W4_JS.replace("__DATA__", json.dumps(payload, ensure_ascii=False))}</script>
</body>
</html>
"""
    path = OUT_DIR / "w4.html"
    path.write_text(page, encoding="utf-8")
    return path


def write_dashboard(runs: list[dict], reports: list[dict], memory: list[dict], strategy: list[dict]) -> Path:
    payload = {
        "generated_at": time.strftime("%Y-%m-%d %H:%M"),
        "runs": [{"run_id": r["run_id"], "result": r["result"]} for r in runs],
        "reports": reports,
        "memory": memory,
        "strategy": strategy,
    }
    page = f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>VARE 实验仪表盘</title>
<style>{STYLE}</style>
</head>
<body>
<header class="top">
  <h1>VARE 实验仪表盘</h1>
  <p>Verifiable Agentic Reliability &amp; Evaluation — 所有数字直接来自 logs/ 与 experiments/，可逐条回放</p>
  <p><a href="w4.html">→ W4 记忆研究分析（置信区间 / 反事实 / 负迁移）</a></p>
</header>
<main>
  <div id="summary"></div>
  <div id="memory"></div>
  <div id="strategy"></div>
  <div id="runs"></div>
  <div id="reports"></div>
</main>
<script>{DASHBOARD_JS.replace("__DATA__", json.dumps(payload, ensure_ascii=False))}</script>
</body>
</html>
"""
    path = OUT_DIR / "index.html"
    path.write_text(page, encoding="utf-8")
    return path


def write_replay(run: dict) -> Path:
    payload = {"run_id": run["run_id"], "result": run["result"], "timeline": run["timeline"]}
    title = html.escape(f"{run['result'].get('task_id')} · 轨迹回放")
    page = f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<style>{STYLE}</style>
</head>
<body class="replay">
<header class="top">
  <h1>{title}</h1>
  <p>{html.escape(run['run_id'])} — 左右方向键或按钮逐步翻看，页面完全离线</p>
</header>
<main>
  <div id="meta"></div>
  <div id="goal"></div>
  <div class="controls">
    <button id="prev">← 上一步</button>
    <span id="idx"></span>
    <button id="next">下一步 →</button>
    <button id="all">跳到结尾</button>
  </div>
  <div class="progress-track"><div class="progress-fill" id="progress"></div></div>
  <div id="step"></div>
</main>
<script>{REPLAY_JS.replace("__DATA__", json.dumps(payload, ensure_ascii=False))}</script>
</body>
</html>
"""
    out = OUT_DIR / "replay" / f"{run['run_id']}.html"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(page, encoding="utf-8")
    return out


def main() -> int:
    parser = argparse.ArgumentParser(description="生成离线可视化页面")
    parser.add_argument("--runs", type=int, default=30, help="回放最近 N 次运行")
    args = parser.parse_args()

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    runs = collect_runs(args.runs)
    for stale in (OUT_DIR / "replay").glob("*.html") if (OUT_DIR / "replay").exists() else []:
        stale.unlink()

    reports = collect_reports()
    memory = memory_panels()
    strategy = strategy_panels(reports)

    index = write_dashboard(runs, reports, memory, strategy)
    for run in runs:
        write_replay(run)

    w4 = build_w4_payload()
    w4_note = ""
    if w4:
        w4_path = write_w4(w4)
        w4_note = f"\nW4 分析页 {w4_path}（负迁移 {len(w4['negative_transfer'])} 条 / 正迁移 {len(w4['positive_transfer'])} 条）"

    print(f"仪表盘 {index}")
    print(f"回放页 {len(runs)} 个 → {OUT_DIR / 'replay'}")
    print(f"数据源：runs={len(runs)} reports={len(reports)} memory_panels={len(memory)} strategy={len(strategy)}")
    if w4_note:
        print(w4_note.strip())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
