"""P2-10：用强模型生成 benchmark 任务，并逐题校验可执行性。

模型返回一个 JSON 规格（files / hidden_tests / solution），落盘成 VARE 任务目录后
交给 vare.generate.validate_task 验证：初始失败、参考解通过、变异可杀死。
校验失败把 pytest 输出回灌给模型重试；三次仍失败则移到 _rejected/ 并记录。
"""

from __future__ import annotations

import json
import re
import shutil
import time
from pathlib import Path
from typing import Any

from vare.agent.model import ModelClient, ModelError
from vare.agent.schemas import Message
from vare.config import Config
from vare.generate import duplicate_pairs, mutated_variants, validate_task
from vare.runner.task import Task
from vare.runner.verifier import Verifier

SPEC_KEYS = {"title", "description", "difficulty", "tags", "files", "hidden_tests", "solution"}
DIFFICULTIES = {"easy", "medium", "hard"}
JSON_RE = re.compile(r"\{.*\}", re.S)

SYSTEM_PROMPT = """你是 Python 编程任务的出题人。任务给一个 AI 编码 Agent：它只能看到 repo 里的文件与公开测试，看不到隐藏测试与参考解。
要求：
1. 任务必须是小而完整的 Python 项目（1 个实现文件 + 1 个公开测试文件；实现文件不超过 80 行）。
2. 初始代码有真实缺陷、公开测试至少一条失败；参考解让公开与隐藏测试全过。系统还会用参考解的单点变异版本兜底构造初始缺陷，因此公开测试必须覆盖实现的主要行为。
3. 公开测试只覆盖主要行为，隐藏测试覆盖边界，二者不重复；隐藏测试只 import 实现文件。
4. 不要泄漏答案：任务描述以「现有实现的行为不符预期」的角度写现象与验收，不写修法、不要求从零实现；公开测试不含隐藏测试的断言。
5. 只输出一个 JSON 对象，不要额外文字、不要 markdown 代码围栏里的解释。"""

USER_TEMPLATE = """生成第 {index} 个任务，主题方向：{topic}。难度：{difficulty}。
JSON 结构：
{{
  "title": "一句话标题",
  "description": "给 Agent 的任务描述，说明现象与验收，不给修法",
  "difficulty": "{difficulty}",
  "tags": ["bugfix", "..."],
  "files": {{"impl.py": "完整初始代码（含缺陷）", "test_impl.py": "公开测试"}},
  "hidden_tests": {{"test_hidden.py": "隐藏测试，import impl"}},
  "solution": {{"impl.py": "修好的完整文件，键必须在 files 里"}}
}}
已有任务标题（不要重复）：{seen}
上次失败原因（如有，据此修正）：{feedback}"""

TOPICS = [
    "字符串/文本处理的边界条件",
    "时间区间合并与重叠判断",
    "缓存淘汰策略（LRU/TTL）",
    "CSV 解析与类型推断",
    "分页与游标计算",
    "滑动窗口统计",
    "URL 查询参数编解码",
    "任务依赖拓扑排序",
    "文件路径规范化与匹配",
    "金额精度与四舍五入",
    "重试退避时间表",
    "区间树查找",
    "简单状态机",
    "限流桶",
    "二分查找边界",
]


def extract_spec(text: str) -> dict[str, Any]:
    match = JSON_RE.search(text or "")
    if not match:
        raise ValueError("回复里没有 JSON 对象")
    spec = json.loads(match.group(0))
    missing = SPEC_KEYS - set(spec)
    if missing:
        raise ValueError(f"缺少字段: {sorted(missing)}")
    if not isinstance(spec["files"], dict) or not any(k.startswith("test_") for k in spec["files"]):
        raise ValueError("files 里必须有一个 test_*.py 公开测试")
    if not isinstance(spec["hidden_tests"], dict) or not any(k.startswith("test_") for k in spec["hidden_tests"]):
        raise ValueError("hidden_tests 里必须有一个 test_*.py")
    if not set(spec["solution"]) <= set(spec["files"]):
        raise ValueError("solution 的文件必须在 files 里")
    if spec.get("difficulty") not in DIFFICULTIES:
        spec["difficulty"] = "medium"
    return spec


def inject_bug(task_dir: Path, verifier: Verifier, max_tries: int = 8) -> bool:
    """用参考解的单点变异构造初始缺陷代码，要求公开测试至少一条失败。

    模型自己写「带缺陷的初始代码」时经常写出能过公开测试的版本（initial_fail=False），
    把变异从校验项改成构造项后，初始失败由构造保证，模型只需负责正确实现与测试。
    """
    task = Task.load(task_dir)
    solution = [p for p in (task.path / "solution").iterdir() if p.is_file() and p.suffix == ".py"]
    for path in solution:
        original = path.read_text(encoding="utf-8")
        target = task.repo_dir / path.name
        for variant in mutated_variants(original, max_tries):
            target.write_text(variant, encoding="utf-8")
            if not verifier.run_public(task.repo_dir).ok:
                return True
        target.write_text(original, encoding="utf-8")
    return False


def build_task(spec: dict[str, Any], task_dir: Path, task_id: str) -> Path:
    task_dir = Path(task_dir)
    (task_dir / "repo").mkdir(parents=True, exist_ok=True)
    (task_dir / "hidden_tests").mkdir(parents=True, exist_ok=True)
    (task_dir / "solution").mkdir(parents=True, exist_ok=True)
    for name, text in spec["files"].items():
        (task_dir / "repo" / name).write_text(text, encoding="utf-8")
    for name, text in spec["hidden_tests"].items():
        (task_dir / "hidden_tests" / name).write_text(text, encoding="utf-8")
    for name, text in spec["solution"].items():
        (task_dir / "solution" / name).write_text(text, encoding="utf-8")
    meta = {
        "id": task_id,
        "title": str(spec["title"])[:120],
        "description": str(spec["description"]),
        "difficulty": spec["difficulty"],
        "tags": [str(t) for t in spec["tags"]][:6] or ["bugfix"],
        "source": "AI 生成（P2-10），经参考解/隐藏测试/变异检测校验",
    }
    (task_dir / "task.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")
    Task.load(task_dir)
    return task_dir


def _move_to_rejected(out_dir: Path, task_dir: Path, task_id: str) -> None:
    target = out_dir / "_rejected" / task_id
    target.parent.mkdir(parents=True, exist_ok=True)
    if task_dir.exists():
        shutil.move(str(task_dir), str(target))


def generate_tasks(
    cfg: Config,
    out_dir: Path,
    count: int = 10,
    attempts: int = 3,
    model: Any = None,
    difficulty: str = "auto",
) -> dict[str, Any]:
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    # 一个任务规格包含 3 份完整代码，评测/出题场景的 1024 上限会把 JSON 截断
    cfg = cfg.model_copy(deep=True)
    cfg.model.max_tokens = max(cfg.model.max_tokens, 4096)
    cfg.model.timeout_s = max(cfg.model.timeout_s, 240.0)
    model = model or ModelClient(cfg)
    verifier = Verifier(cfg)
    accepted: list[str] = []
    rejected: list[dict[str, Any]] = []
    seen: list[str] = []
    for index in range(count):
        topic = TOPICS[index % len(TOPICS)]
        # auto 保留原混合分布；easy 供小模型 on-policy 采样（单点缺陷、少分支）
        level = difficulty if difficulty != "auto" else ("hard" if index % 3 == 2 else "medium")
        feedback = "无"
        for attempt in range(attempts):
            messages = [
                Message(role="system", content=SYSTEM_PROMPT),
                Message(
                    role="user",
                    content=USER_TEMPLATE.format(
                        index=index + 1, topic=topic, difficulty=level,
                        seen="、".join(seen[-8:]) or "无", feedback=feedback,
                    ),
                ),
            ]
            try:
                reply = model.chat(messages)
            except ModelError as exc:
                # 网络/限流抖动不该中断整批出题，记为本次尝试失败并继续
                rejected.append({"task": f"task_{index:02d}_{attempt}", "reason": f"模型调用失败: {exc}"})
                continue
            task_id = f"gen_{int(time.time()) % 100000:05d}_{index:02d}_{attempt}"
            task_dir = out_dir / "tasks" / task_id
            try:
                spec = extract_spec(reply.message.content or "")
                build_task(spec, task_dir, task_id)
            except (ValueError, json.JSONDecodeError) as exc:
                feedback = f"规格不合法: {exc}"
                continue
            # 用参考解的变异版本兜底构造初始缺陷，使初始失败由构造保证而不是碰运气
            bugs = inject_bug(task_dir, verifier)
            report = validate_task(task_dir, verifier)
            if report["ok"]:
                # 与已有任务查重，避免跨批次生成同一道题
                others = [p for p in (out_dir / "tasks").iterdir() if p.name != task_id]
                if others and any(task_id in (a, b) for a, b, _ in duplicate_pairs([task_dir, *others])):
                    rejected.append({"task": task_id, "reason": "与已有任务重复（Jaccard >= 0.8）"})
                    _move_to_rejected(out_dir, task_dir, task_id)
                    feedback = "与已有任务重复：换一个主题或换实现思路"
                    continue
                accepted.append(task_id)
                seen.append(str(spec["title"]))
                break
            feedback = f"校验失败: initial_fail={report['initial_fail']} solution_ok={report['solution_ok']} " \
                       f"killed={report.get('killed')}/{report.get('mutations_total')}；{report.get('detail', '')[-500:]}"
            if not bugs:
                feedback += "；参考解无法通过单点变异制造失败：公开测试覆盖太弱，为每个主要行为写断言"
            elif not report["initial_fail"]:
                feedback += "；初始代码没有缺陷：公开测试必须至少一条失败"
            elif not report["solution_ok"]:
                feedback += "；参考解必须让公开与隐藏测试全过"
            # 每次失败立刻搬走，避免失败的尝试残留在 tasks/ 里被后续 check-tasks 当成任务
            rejected.append({"task": task_id, "reason": feedback})
            _move_to_rejected(out_dir, task_dir, task_id)
    pairs = duplicate_pairs([out_dir / "tasks" / t for t in accepted]) if accepted else []
    return {"accepted": accepted, "rejected": rejected, "duplicates": pairs}
