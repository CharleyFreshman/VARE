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


def embed(obj) -> str:
    """JSON 嵌入 <script>：转义 </ 防止字面 </script> 提前闭合标签。"""
    return json.dumps(obj, ensure_ascii=False).replace("</", "<\\/")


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
    edits = []
    for idx in order:
        for call in steps[idx]["calls"]:
            args = call.get("args") or {}
            if call.get("name") in ("edit_file", "write_file") and (args.get("old_string") or args.get("new_string")):
                edits.append(
                    {
                        "step": idx,
                        "path": args.get("path") or args.get("file") or "",
                        "old": args.get("old_string") or "",
                        "new": args.get("new_string") or "",
                    }
                )
    return {
        "goal": start.get("goal"),
        "model": start.get("model"),
        "max_steps": start.get("max_steps"),
        "system_prompt": start.get("system_prompt"),
        "steps": [steps[i] for i in order],
        "edits": edits,
    }


def collect_runs(limit: int, must: set[str] | None = None) -> list[dict]:
    runs = []
    must = must or set()
    if not LOGS_DIR.exists():
        return runs
    dirs = sorted((p for p in LOGS_DIR.iterdir() if p.is_dir()), key=lambda p: p.stat().st_mtime, reverse=True)
    for d in dirs:
        picked = len(runs) < limit or d.name in must
        if not picked:
            continue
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
    runs.sort(key=lambda r: (r["result"].get("task_id") or "", r["run_id"]))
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
  const table = el('table');
  table.appendChild(el('caption', null, `w3 31 题 × ${DATA.strategy.length} 种策略 · 同模型同预算，一次矩阵实验`));
  const head = el('tr');
  for (const h of ['策略', '成功率', '平均 Token/题', '平均步数', '无效调用率']) head.appendChild(el('th', null, h));
  table.appendChild(head);
  for (const r of DATA.strategy) {
    const tr = el('tr');
    tr.appendChild(el('td', null, r.strategy));
    const rate = el('td');
    const cell = el('div', 'rate-cell');
    const track = el('div', 'rate-track');
    const fill = el('div', 'rate-fill');
    fill.style.width = ((r.success_rate || 0) * 100).toFixed(1) + '%';
    track.appendChild(fill);
    cell.appendChild(track);
    cell.appendChild(el('span', 'rate-num', ((r.success_rate || 0) * 100).toFixed(1) + '%'));
    rate.appendChild(cell);
    tr.appendChild(rate);
    tr.appendChild(el('td', null, Math.round(r.avg_tokens || 0)));
    tr.appendChild(el('td', null, (r.avg_steps || 0).toFixed(1)));
    tr.appendChild(el('td', null, ((r.invalid_call_rate || 0) * 100).toFixed(1) + '%'));
    table.appendChild(tr);
  }
  host.appendChild(card('执行策略对比', null, table,
    '验证反馈类策略（verifier/recovery）稳定优于 direct 与 retry，详见 REPORT-W2'));
}

function renderRuns() {
  const host = document.getElementById('runs');
  const PAGE = 10;
  let page = 0;
  const total = Math.max(Math.ceil(DATA.runs.length / PAGE), 1);
  const body = el('div');
  const pager = el('div', 'pager');
  const prev = el('button', null, '← 上一页');
  const next = el('button', null, '下一页 →');
  const info = el('span', 'foot', '');

  function draw() {
    body.innerHTML = '';
    const table = el('table');
    const head = el('tr');
    for (const h of ['任务', '结束原因', '步数', 'Token', '墙钟(s)', '代码改动']) head.appendChild(el('th', null, h));
    table.appendChild(head);
    const slice = DATA.runs.slice(page * PAGE, page * PAGE + PAGE);
    for (const run of slice) {
      const r = run.result;
      const tr = el('tr', 'row-link');
      tr.appendChild(el('td', null, r.task_id));
      tr.appendChild(el('td', null, r.stop_reason));
      tr.appendChild(el('td', null, r.steps));
      tr.appendChild(el('td', null, (r.usage || {}).total_tokens));
      tr.appendChild(el('td', null, (r.wall_clock_s || 0).toFixed(1)));
      tr.appendChild(el('td', null, (run.edits || 0) + ' 处'));
      tr.title = '点击查看逐步轨迹与代码 diff';
      tr.onclick = () => { location.href = 'replay/' + run.run_id + '.html'; };
      table.appendChild(tr);
    }
    body.appendChild(table);
    info.textContent = `第 ${page + 1} / ${total} 页 · 共 ${DATA.runs.length} 次运行`;
    prev.disabled = page === 0;
    next.disabled = page >= total - 1;
  }

  prev.onclick = () => { if (page > 0) { page--; draw(); } };
  next.onclick = () => { if (page < total - 1) { page++; draw(); } };
  pager.append(prev, info, next);
  draw();
  host.appendChild(card('代码修复回放', '点任意一行打开：先看改动的文件与 diff，再逐步翻工具调用', body, null));
  host.appendChild(pager);
}

function renderReports() {
  const host = document.getElementById('reports');
  const NOTE = {
    w1: '初版 10 题直跑基线（早期题集）',
    w2: '策略探索期小题集（3–9 题）',
    w3: '31 题主矩阵 — 上方「执行策略对比」的数据来源',
    memory: '记忆迁移集直跑与难度校准',
  };
  const groups = {};
  for (const r of DATA.reports) (groups[r.suite] = groups[r.suite] || []).push(r);
  const order = ['w1', 'w2', 'w3', 'memory'];
  const keys = order.filter(k => groups[k]).concat(Object.keys(groups).filter(k => !order.includes(k)));
  const wrap = el('div');
  for (const k of keys) {
    const rs = groups[k];
    const rates = rs.map(r => r.success_rate || 0);
    const min = Math.min(...rates), max = Math.max(...rates);
    const detail = el('details', 'fold');
    detail.appendChild(el('summary', null,
      `${k} — ${NOTE[k] || '其他题集'}｜${rs.length} 份报告｜成功率 ${(min * 100).toFixed(0)}–${(max * 100).toFixed(0)}%`));
    const table = el('table');
    const head = el('tr');
    for (const h of ['策略', '题数', '成功率', '平均 Token', '报告文件']) head.appendChild(el('th', null, h));
    table.appendChild(head);
    for (const r of rs) {
      const tr = el('tr');
      tr.appendChild(el('td', null, r.strategy || 'direct'));
      tr.appendChild(el('td', null, r.tasks));
      tr.appendChild(el('td', null, ((r.success_rate || 0) * 100).toFixed(1) + '%'));
      tr.appendChild(el('td', null, Math.round(r.avg_tokens || 0)));
      tr.appendChild(el('td', 'path', r.path));
      table.appendChild(tr);
    }
    detail.appendChild(table);
    wrap.appendChild(detail);
  }
  host.appendChild(card('实验报告清单（按套件分组）',
    '每行一个题集，点开看该题集下各份报告', wrap,
    '全部来自 experiments/**/report.json'));
}

renderRuns();
renderStrategy();
renderMemory();
renderReports();
renderSummary();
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
    const tr = el('tr', row.link ? 'row-link' : '');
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
    if (row.link) {
      tr.title = '点击查看该任务的一次真实轨迹';
      tr.onclick = () => { location.href = 'replay/' + row.link + '.html'; };
    }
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
  for (const h of ['任务', '族', '重复', '记忆臂', '注入记忆', '注入 Token', '步数 记忆/基线', '结束原因 记忆/基线', 'Token 差']) {
    head.appendChild(el('th', null, h));
  }
  table.appendChild(head);
  let noInj = 0;
  for (const r of rows) {
    const uninjected = !r.injected;
    if (uninjected) noInj++;
    const tr = el('tr', uninjected ? 'row-muted' : null);
    tr.appendChild(el('td', null, r.task_id));
    tr.appendChild(el('td', null, r.family));
    tr.appendChild(el('td', null, 'r' + r.repeat));
    tr.appendChild(el('td', null, r.arm));
    if (uninjected) {
      const td = el('td');
      const badge = el('span', 'badge-warn', '未注入记忆');
      badge.title = '该次运行记忆未实际注入（gated_inject=false / 注入 0 Token），此行差异属噪声';
      td.appendChild(badge);
      tr.appendChild(td);
    } else {
      tr.appendChild(el('td', 'path', (r.memory_ids || []).join(', ') || '无'));
    }
    tr.appendChild(el('td', null, r.injected_tokens));
    tr.appendChild(el('td', null, `${r.steps_arm} / ${r.steps_base}`));
    tr.appendChild(el('td', null, `${r.stop_arm} / ${r.stop_base}`));
    tr.appendChild(el('td', null, (r.tokens_arm - r.tokens_base > 0 ? '+' : '') + (r.tokens_arm - r.tokens_base)));
    table.appendChild(tr);
  }
  const title = mode === 'neg' ? '负迁移明细（基线通过、记忆臂失败）' : '正迁移明细（基线失败、记忆臂通过）';
  const details = el('details', 'fold');
  const note = noInj ? `，其中 ${noInj} 条未注入记忆（灰行，差异属噪声）` : '';
  details.appendChild(el('summary', null, `${title} — 共 ${rows.length} 条${note}，点开查看`));
  details.appendChild(table);
  host.appendChild(details);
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
  if (!rows.length) return; // 无异常不占版面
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

function renderVerdict() {
  const host = document.getElementById('verdict');
  const wrap = el('div', 'verdict');
  for (const item of DATA.verdict) {
    const box = el('div', 'verdict-item');
    box.appendChild(el('div', 'verdict-k', item.k));
    box.appendChild(el('div', 'verdict-v', item.v));
    wrap.appendChild(box);
  }
  host.appendChild(card('主要观察', DATA.verdict_note, wrap, DATA.verdict_foot));
}

renderVerdict();
renderFamily();
renderGrid();
renderTransfer('neg', DATA.negative_transfer, 'neg');
renderTransfer('pos', DATA.positive_transfer, 'pos');
renderUncertainty();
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

function renderSummaryBox() {
  const host = document.getElementById('summarybox');
  const edits = DATA.timeline.edits || [];
  const final = DATA.result.final_content;
  const details = el('details', 'fold');
  const summary = el('summary', null,
    edits.length ? `代码改动（${edits.length} 处）与模型结论 — 点开查看` : '代码改动与模型结论 — 点开查看');
  details.appendChild(summary);
  if (!edits.length) {
    details.appendChild(el('p', 'foot', '本次运行没有产生 edit_file 改动'));
  }
  for (const edit of edits) {
    const item = el('div', 'edit-item');
    item.appendChild(el('div', 'tool-name', edit.path || '(未标注文件)'));
    item.appendChild(el('div', 'diff-label', '修改前'));
    item.appendChild(el('pre', 'diff-del', edit.old || '(空)'));
    item.appendChild(el('div', 'diff-label', '修改后'));
    item.appendChild(el('pre', 'diff-add', edit.new || '(空)'));
    details.appendChild(item);
  }
  details.appendChild(el('h3', null, '模型结论'));
  if (final) {
    details.appendChild(el('pre', 'args', final));
  } else {
    details.appendChild(el('pre', 'args', `（本次运行没有输出结论文本；结束原因：${DATA.result.stop_reason}）`));
  }
  host.appendChild(details);
}

function renderHeader() {
  const host = document.getElementById('meta');
  const r = DATA.result;
  const modelShort = String(r.model || '').replace(/^.*\//, '');
  const items = [
    ['任务', r.task_id],
    ['模型', modelShort],
    ['结束原因', r.stop_reason],
    ['步数', r.steps],
    ['工具调用', r.tool_calls],
    ['Token', (r.usage || {}).total_tokens],
    ['墙钟', (r.wall_clock_s || 0).toFixed(1) + 's'],
  ];
  for (const [k, v] of items) {
    const cell = el('div', 'meta-cell');
    cell.appendChild(el('div', 'meta-key', k));
    const val = el('div', 'meta-value', v);
    val.title = String(v);
    cell.appendChild(val);
    host.appendChild(cell);
  }
  if (DATA.timeline.goal) {
    const goal = document.getElementById('goal');
    goal.appendChild(el('h3', null, '任务目标'));
    const box = el('div', 'goal-body');
    for (const line of String(DATA.timeline.goal).split(/\\n+/)) {
      if (line.trim()) box.appendChild(el('p', 'goal-line', line.trim()));
    }
    goal.appendChild(box);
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
renderSummaryBox();
renderHeader();
renderStep();
"""


STYLE = """
:root { --bg:#f4f5f7; --card:#fff; --ink:#111827; --muted:#4b5563; --line:#d7dbe2;
        --accent:#1f5fa8; --bar:#8fb4d9; --bar2:#c3ccd8; --ok:#1f7a4d; --bad:#b91c1c;
        --del:#fde2e2; --add:#dcf3e4; }
* { box-sizing: border-box; }
body { margin:0; background:var(--bg); color:var(--ink);
       font-family: -apple-system, "Segoe UI", "Microsoft YaHei", sans-serif; font-size:17px; line-height:1.65; }
header.top { background:#fff; border-bottom:2px solid var(--line); padding:26px 36px; }
header.top h1 { margin:0 0 8px; font-size:30px; letter-spacing:.3px; }
header.top p { margin:0; color:var(--muted); font-size:16px; }
main { max-width:1240px; margin:0 auto; padding:28px 36px 72px; }
#summary { display:grid; grid-template-columns:repeat(auto-fit, minmax(210px, 1fr)); gap:16px; margin-bottom:24px; }
.stat { background:var(--card); border:1px solid var(--line); border-radius:12px; padding:18px 20px; }
.stat-value { font-size:26px; font-weight:700; }
.stat-label { font-size:15px; color:var(--muted); margin-top:4px; }
.stat-sub { font-size:14px; color:#6b7280; margin-top:6px; }
.card { background:var(--card); border:1px solid var(--line); border-radius:12px; padding:24px 26px; margin-bottom:20px; }
.card h2 { margin:0 0 6px; font-size:22px; }
.card .sub { margin:0 0 16px; color:var(--muted); font-size:15px; }
.card .foot { margin:14px 0 0; color:#6b7280; font-size:14px; }
.bars { display:flex; flex-direction:column; gap:14px; }
.bar-row { display:grid; grid-template-columns:180px 1fr 260px; align-items:center; gap:14px; }
.bar-label { font-size:15px; color:var(--ink); font-weight:600; }
.bar-track { position:relative; background:#eef1f6; border-radius:7px; height:26px; }
.bar-fill { position:absolute; inset:0 auto 0 0; background:var(--bar); border-radius:7px; }
.bar-fill.muted { background:var(--bar2); }
.bar-value { position:absolute; right:10px; top:0; font-size:14px; line-height:26px; color:#111827; font-weight:600; }
.bar-note { font-size:14px; color:var(--muted); }
table { width:100%; border-collapse:collapse; font-size:15px; }
caption { text-align:left; color:var(--muted); font-size:14px; padding-bottom:10px; }
th, td { text-align:left; padding:11px 12px; border-bottom:1px solid var(--line); vertical-align:top; }
th { color:#374151; font-weight:700; background:#eef1f6; font-size:14px; text-transform:none; }
tbody tr:hover { background:#f0f4fa; }
tr.row-link { cursor:pointer; }
tr.row-link td:first-child { font-weight:700; color:var(--accent); }
td.path { color:#4b5563; font-family:Consolas, monospace; font-size:13px; word-break:break-all; }
a { color:var(--accent); text-decoration:none; }
a:hover { text-decoration:underline; }
.pager { display:flex; justify-content:space-between; align-items:center; gap:16px; margin:0 0 20px;
         background:var(--card); border:1px solid var(--line); border-radius:12px; padding:12px 18px; font-size:15px; }
.pager .foot { margin:0; }
.pager button { border:1px solid var(--line); background:#fff; border-radius:8px; padding:7px 16px; cursor:pointer; font-size:15px; }
.pager button:disabled { opacity:.45; cursor:default; }
.hint { font-size:14px; color:var(--muted); margin:0 0 12px; }
/* replay */
.replay main { max-width:1060px; }
#meta { display:grid; grid-template-columns:repeat(auto-fit, minmax(130px, 1fr)); gap:12px;
        background:var(--card); border:1px solid var(--line); border-radius:12px; padding:16px 18px; margin-bottom:16px; }
.meta-key { font-size:13px; color:var(--muted); }
.meta-value { font-size:17px; font-weight:700; overflow-wrap:anywhere; }
#goal, #summarybox { background:var(--card); border:1px solid var(--line); border-radius:12px; padding:16px 18px; margin-bottom:16px; }
#goal h3, #summarybox h3 { margin:0 0 10px; font-size:16px; color:#374151; }
.goal-body { display:flex; flex-direction:column; gap:10px; }
.goal-line { margin:0; font-size:16.5px; line-height:1.8; }
/* 策略表内联成功率条 */
.rate-cell { display:flex; align-items:center; gap:10px; }
.rate-track { width:120px; height:16px; background:#e6e9ef; border-radius:5px; position:relative; flex:none; }
.rate-fill { position:absolute; inset:0 auto 0 0; background:var(--accent); border-radius:5px; }
.rate-num { font-weight:700; }
.controls { display:flex; align-items:center; gap:14px; margin-bottom:12px; }
.controls button { border:1px solid var(--line); background:#fff; border-radius:8px; padding:9px 18px; cursor:pointer; font-size:16px; }
.controls button:hover { background:#eef2f8; }
#idx { font-size:16px; color:var(--muted); font-weight:600; }
.progress-track { height:6px; background:#e2e6ee; border-radius:4px; margin-bottom:18px; }
.progress-fill { height:6px; background:var(--accent); border-radius:4px; transition:width .18s ease; }
.block { background:var(--card); border:1px solid var(--line); border-radius:12px; padding:16px 18px; margin-bottom:14px; }
.block h3 { margin:0 0 10px; font-size:16px; color:#374151; }
.call-head { display:flex; align-items:center; gap:12px; margin-bottom:10px; }
.tool-name { font-family:Consolas, monospace; font-size:16px; font-weight:700; color:var(--accent); }
.badge { font-size:13px; padding:2px 10px; border-radius:12px; font-weight:600; }
.badge.ok { background:var(--add); color:var(--ok); }
.badge.bad { background:var(--del); color:var(--bad); }
pre { margin:0; white-space:pre-wrap; word-break:break-word; font-family:Consolas, "Courier New", monospace; font-size:14.5px; }
pre.args { background:#f3f5f9; border-radius:8px; padding:12px 14px; }
pre.obs { background:#fafbfd; border:1px solid var(--line); border-radius:8px; padding:12px 14px; max-height:460px; overflow:auto; }
.obs-label, .diff-label { font-size:13px; color:var(--muted); margin:12px 0 6px; font-weight:600; }
.diff { margin-top:4px; }
.diff pre { border-radius:8px; padding:10px 12px; }
pre.diff-del { background:var(--del); }
pre.diff-add { background:var(--add); }
.edit-item { border-left:4px solid var(--accent); padding-left:14px; margin-bottom:14px; }
/* w4 explorer */
.ci-band { position:absolute; top:7px; height:12px; background:rgba(143,180,217,.55); border-radius:5px; }
.ci-dot { position:absolute; top:2px; width:3px; height:22px; background:#4a7fb5; }
.verdict { display:flex; gap:26px; flex-wrap:wrap; }
.verdict-item { min-width:150px; }
.verdict-k { font-size:14px; color:var(--muted); }
.verdict-v { font-size:26px; font-weight:700; }
.dot { display:inline-block; width:11px; height:11px; border-radius:50%; margin-right:6px; border:1.5px solid currentColor; }
.dot.on { background:currentColor; }
.dot.off { background:transparent; opacity:.35; }
nav.crumbs { font-size:16px; margin-bottom:18px; }
/* 迁移明细未注入徽标与灰行 */
.badge-warn { display:inline-block; padding:2px 8px; border-radius:999px; font-size:12px; font-weight:700; color:#92400e; background:#fef3c7; }
tr.row-muted td { color:#9ca3af; }
tr.row-muted td:first-child { color:#9ca3af; }
/* W4 入口按钮 */
.btn-w4 { display:inline-block; padding:7px 16px; border-radius:8px; background:var(--accent); color:#fff; font-weight:700; text-decoration:none; }
.btn-w4:hover { filter:brightness(1.08); }
.muted-inline { color:var(--muted); font-size:15px; }
/* 回放页折叠区 */
details.fold { background:var(--card); border:1px solid var(--line); border-radius:12px; padding:14px 18px; }
details.fold > summary { cursor:pointer; font-size:16px; font-weight:700; color:var(--accent); list-style:revert; }
details.fold > summary:hover { text-decoration:underline; }
details.fold h3 { margin:16px 0 8px; font-size:15px; color:#374151; }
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

    traces = {p.name for p in LOGS_DIR.iterdir() if p.is_dir()} if LOGS_DIR.exists() else set()
    for p in gate["pairs"]:
        row = grid[p["task_id"]]
        if row.get("link"):
            continue
        for arm in (arms[-1],) + tuple(arms[:-1]):
            rid = (p.get(arm) or {}).get("run_id")
            if rid and rid in traces:
                row["link"] = rid
                break

    keep = ("task_id", "family", "repeat", "arm", "memory_ids", "injected_tokens", "steps_arm",
            "steps_base", "stop_arm", "stop_base", "tokens_arm", "tokens_base", "run_id_arm")
    have = {p.name for p in LOGS_DIR.iterdir() if p.is_dir()} if LOGS_DIR.exists() else set()
    cell_of = {(p["task_id"], p["repeat"]): p for p in gate.get("pairs") or []}

    def slim(rows: list[dict]) -> list[dict]:
        out = []
        for r in rows:
            item = {k: r.get(k) for k in keep}
            item["has_trace"] = bool(item.get("run_id_arm") and item["run_id_arm"] in have)
            cell = cell_of.get((r.get("task_id"), r.get("repeat")), {}).get(r.get("arm")) or {}
            item["injected"] = bool(cell.get("gated_inject")) or bool(item.get("injected_tokens"))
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
    blocks = gate.get("blocks", {})
    allb = blocks.get("all", {})
    gated = blocks.get("gated_fams", {})
    fg = allb.get("family_gated", {})
    verdict = [
        {"k": "配对样本", "v": f"{fg.get('n', 0)} 对（20 题 × 3 重）"},
        {"k": "整体 Δ（门控 vs 无记忆）", "v": f"{(fg.get('gain', 0) * 100):+.1f}pp"},
        {"k": "门控族 Δ", "v": f"{(gated.get('family_gated', {}).get('gain', 0) * 100):+.1f}pp"},
        {"k": "负迁移率", "v": f"{(fg.get('neg', 0) * 100):.1f}%"},
        {"k": "McNemar p", "v": f"{fg.get('p', 1.0):.2f}"},
    ]
    return {
        "arms": arms,
        "verdict": verdict,
        "verdict_note": "Family-Gated 只对 contract/state-machine 注入，整体增益接近零（−1.7pp）、负迁移 13%，门控族的正增益（+8.3pp）与对照族噪声带重叠（p≈0.73），"
        "当前样本下未观察到统计显著的记忆增益；state-machine 族两次实验方向一致，值得在更细任务族划分与更大样本下继续复核。",
        "verdict_foot": "唯一稳定信号：state-machine 族在两次独立实验中都是记忆唯一正增益族（0→3 与 0/12→3/12）。",
        "blocks": blocks,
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
<title>VARE-CM 记忆研究分析</title>
<style>{STYLE}</style>
</head>
<body>
<header class="top">
  <h1>VARE-CM 记忆研究分析</h1>
  <p>Family-Gated Memory 验证：置信区间、反事实配对、负迁移与分族收益</p>
</header>
<main>
  <nav class="crumbs"><a href="index.html">← 返回仪表盘</a></nav>
  <div id="verdict"></div>
  <div id="family"></div>
  <div id="grid"></div>
  <div id="neg"></div>
  <div id="pos"></div>
  <div id="uncertainty"></div>
  <div id="early"></div>
</main>
<script>{W4_JS.replace("__DATA__", embed(payload))}</script>
</body>
</html>
"""
    path = OUT_DIR / "w4.html"
    path.write_text(page, encoding="utf-8")
    return path


def write_dashboard(runs: list[dict], reports: list[dict], memory: list[dict], strategy: list[dict]) -> Path:
    payload = {
        "generated_at": time.strftime("%Y-%m-%d %H:%M"),
        "runs": [
            {"run_id": r["run_id"], "result": r["result"], "edits": len(r["timeline"].get("edits") or [])}
            for r in runs
        ],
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
  <p><a class="btn-w4" href="w4.html">VARE-CM 记忆研究分析 →</a> <span class="muted-inline">置信区间 / 反事实配对 / 负迁移 / 分族收益</span></p>
</header>
<main>
  <div id="runs"></div>
  <div id="strategy"></div>
  <div id="memory"></div>
  <div id="reports"></div>
  <div id="summary"></div>
</main>
<script>{DASHBOARD_JS.replace("__DATA__", embed(payload))}</script>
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
  <p>重点：任务目标 → 分步操作（方向键/按钮翻页）→ 底部可展开代码改动与结论 <span title="{html.escape(run['run_id'])}">（{html.escape(run['result'].get('task_id') or '')}）</span></p>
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
  <div id="summarybox"></div>
</main>
<script>{REPLAY_JS.replace("__DATA__", embed(payload))}</script>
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
    reports = collect_reports()
    memory = memory_panels()
    strategy = strategy_panels(reports)
    w4 = build_w4_payload()

    must: set[str] = set()
    if w4:
        must |= {row["link"] for row in w4["grid"] if row.get("link")}
        must |= {r["run_id_arm"] for r in w4["negative_transfer"] + w4["positive_transfer"] if r.get("run_id_arm")}
    gate = read_json(EXPS_DIR / "20261230-gate-merged-report.json")
    for p in (gate or {}).get("pairs") or []:
        for v in p.values():
            if isinstance(v, dict) and v.get("run_id"):
                must.add(v["run_id"])

    runs = collect_runs(args.runs, must)
    for stale in (OUT_DIR / "replay").glob("*.html") if (OUT_DIR / "replay").exists() else []:
        stale.unlink()

    index = write_dashboard(runs, reports, memory, strategy)
    for run in runs:
        write_replay(run)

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
