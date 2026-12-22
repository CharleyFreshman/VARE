"""GRPO：单步代码修复 + 可验证奖励（公开测试通过率）。

训练形态：给定任务描述与缺陷实现文件全文，模型输出修复后的完整文件；
奖励 = 公开测试通过比例（全过加满），失败/无法解析代码块计 0。
这样不需要「成功轨迹」就能拿到梯度信号，适合小模型成功样本稀疏的场景。
"""

from __future__ import annotations

import json
import re
import subprocess
import sys
import tempfile
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

CODE_RE = re.compile(r"```(?:python)?\s*\n(.*?)```", re.S)
COUNT_RE = re.compile(r"(\d+) (passed|failed|errors?)")
PROMPT = (
    "你是代码修复助手。下面给出一个 Python 实现文件与它的 bug 现象，"
    "请输出修复后的完整文件内容，放在一个 ```python 代码块里，不要解释。\n\n"
    "任务：{description}\n\n文件 {name}：\n```python\n{code}\n```"
)


@dataclass
class StepTask:
    task_id: str
    description: str
    impl_name: str
    files: dict[str, str]
    tests: list[str] = field(default_factory=list)


def extract_code(text: str) -> str | None:
    match = CODE_RE.search(text or "")
    if match:
        return match.group(1)
    stripped = (text or "").strip()
    return stripped if stripped.startswith(("def ", "class ", "import ", "from ")) else None


def load_step_tasks(benchmark_dir: Path, task_ids: list[str] | None = None) -> list[StepTask]:
    tasks: list[StepTask] = []
    base = Path(benchmark_dir) / "tasks"
    for task_dir in sorted(p for p in base.iterdir() if p.is_dir()):
        if task_ids and task_dir.name not in task_ids:
            continue
        meta = json.loads((task_dir / "task.json").read_text(encoding="utf-8"))
        repo = task_dir / "repo"
        files = {
            p.name: p.read_text(encoding="utf-8")
            for p in sorted(repo.iterdir())
            if p.is_file() and p.suffix == ".py"
        }
        impls = [name for name in files if not name.startswith("test_")]
        tests = [name for name in files if name.startswith("test_")]
        if len(impls) != 1 or not tests:
            continue
        tasks.append(
            StepTask(
                task_id=task_dir.name,
                description=meta.get("description", ""),
                impl_name=impls[0],
                files=files,
                tests=tests,
            )
        )
    return tasks


def _parse_counts(output: str) -> tuple[int, int]:
    passed = failed = 0
    for num, kind in COUNT_RE.findall(output):
        if kind == "passed":
            passed += int(num)
        else:
            failed += int(num)
    return passed, failed


def ensure_pytest() -> None:
    """奖励依赖当前解释器能跑 pytest；缺失时直接报错，不静默退化成常数奖励。"""
    probe = subprocess.run(
        [sys.executable, "-m", "pytest", "--version"], capture_output=True, text=True
    )
    if probe.returncode != 0:
        raise RuntimeError(
            f"解释器 {sys.executable} 无法运行 pytest，奖励不可计算：{(probe.stderr or '')[-200:]}"
        )


def score_code(
    task_files: dict[str, str],
    tests: list[str],
    impl_name: str,
    code: str,
    timeout: float = 120.0,
    diag: dict[str, Any] | None = None,
    mode: str = "dense",
) -> float:
    """把生成的文件写进临时工作区跑公开测试，返回通过比例。

    用 `sys.executable` 跑 pytest：计算节点的 `/usr/bin/python` 没有 pytest，
    硬编码 `python` 会让测试从不执行、奖励退化成常数（实测整批 160 条恒 0.05）。
    `mode` 控制奖励形状（P2-16 方向 3 消融）：
    - `dense`（默认）：0.05 + 0.95 × 通过比例，全挂仍有 0.05，部分通过线性落在中间
    - `sparse`：只有断言全过才拿 1.0，其余 0.0（检验稠密部分奖励是否让模型只学「多过一条断言」）
    pytest 没产出计数时返回 0.0，`diag` 回填返回码与输出尾部供诊断。
    """
    try:
        compile(code, impl_name, "exec")
    except SyntaxError:
        return 0.0
    files = dict(task_files)
    files[impl_name] = code
    with tempfile.TemporaryDirectory(prefix="vare-grpo-") as tmp:
        root = Path(tmp)
        for name, text in files.items():
            (root / name).write_text(text, encoding="utf-8")
        try:
            proc = subprocess.run(
                [sys.executable, "-m", "pytest", "-q", "--no-header", "-p", "no:cacheprovider", *tests],
                cwd=root,
                capture_output=True,
                text=True,
                timeout=timeout,
            )
        except subprocess.TimeoutExpired:
            if diag is not None:
                diag.update({"timeout": True})
            return 0.0
        output = proc.stdout + proc.stderr
        passed, failed = _parse_counts(output)
        if diag is not None:
            diag.update({"rc": proc.returncode, "passed": passed, "failed": failed,
                         "tail": output[-300:]})
    total = passed + failed
    if total:
        if mode == "sparse":
            return 1.0 if passed == total else 0.0
        # 全挂仍有 0.05 的「能跑通测试」保底，全过 1.0，部分通过线性落在中间
        return round(0.05 + 0.95 * passed / total, 4)
    # 没有测试计数 = pytest 没产出结果（多为环境缺 pytest），不给保底分
    return 0.0


def build_rows(tasks: list[StepTask], system_prompt: str = "") -> list[dict[str, Any]]:
    rows = []
    for task in tasks:
        rows.append(
            {
                "prompt": [
                    {"role": "system", "content": system_prompt} if system_prompt else None,
                    {
                        "role": "user",
                        "content": PROMPT.format(
                            description=task.description,
                            name=task.impl_name,
                            code=task.files[task.impl_name],
                        ),
                    },
                ],
                "task_id": task.task_id,
                "files": json.dumps(task.files, ensure_ascii=False),
                "tests": json.dumps(task.tests),
                "impl_name": task.impl_name,
            }
        )
        rows[-1]["prompt"] = [m for m in rows[-1]["prompt"] if m]
    return rows


def make_reward(timeout: float = 120.0, mode: str = "dense"):
    """TRL 奖励函数：靠数据集列还原工作区，逐条 completion 跑公开测试。

    每条记录（是否解析出代码、是否编译、通过/失败数、奖励、长度）累积在
    `records` 上，训练结束由调用方落盘，用于检查奖励分布与梯度有效性。
    `mode` 见 `score_code`：`dense`（默认）或 `sparse`。
    """

    records: list[dict[str, Any]] = []

    def reward_public_tests(completions, files=None, tests=None, impl_name=None, task_id=None, **kwargs):
        rewards: list[float] = []
        for i, completion in enumerate(completions):
            text = completion if isinstance(completion, str) else (
                completion[-1].get("content", "") if completion else ""
            )
            code = extract_code(text)
            task_files = json.loads(files[i])
            tests_list = json.loads(tests[i])
            if code is None:
                rewards.append(0.0)
                records.append({"task_id": task_id[i] if task_id else "", "code": False,
                                "compiles": False, "reward": 0.0, "chars": len(text)})
                continue
            diag: dict[str, Any] = {}
            reward = score_code(task_files, tests_list, impl_name[i], code, timeout=timeout, diag=diag, mode=mode)
            rewards.append(reward)
            records.append({"task_id": task_id[i] if task_id else "", "code": True,
                            "compiles": reward > 0.0, "reward": reward, "chars": len(text),
                            "pytest_rc": diag.get("rc"), "passed": diag.get("passed"),
                            "failed": diag.get("failed")})
        return rewards

    reward_public_tests.records = records  # type: ignore[attr-defined]
    return reward_public_tests


def clamp_batching(n_rows: int, batch_size: int, num_generations: int) -> tuple[int, int]:
    """batch 必须能被 num_generations 整除且不超过数据量，否则 TRL 会丢掉整批、训练 0 步。"""
    gens = max(2, min(num_generations, batch_size, max(2, n_rows)))
    batch = max(gens, min(batch_size, n_rows))
    batch -= batch % gens
    return batch, gens


def run(
    data: str,
    out: str,
    model: str,
    epochs: float = 1.0,
    max_steps: int = -1,
    lr: float = 1e-5,
    num_generations: int = 8,
    reward_mode: str = "dense",
    max_completion_length: int = 768,
    batch_size: int = 8,
    grad_accum: int = 2,
    limit: int = 0,
    seed: int = 0,
    timeout: float = 120.0,
) -> dict[str, Any]:
    import torch
    from datasets import Dataset
    from peft import LoraConfig
    from transformers import AutoModelForCausalLM, AutoTokenizer
    from trl import GRPOConfig, GRPOTrainer

    ensure_pytest()

    tasks = load_step_tasks(Path(data))
    if limit:
        tasks = tasks[:limit]
    rows = build_rows(tasks)
    batch_size, num_generations = clamp_batching(len(rows), batch_size, num_generations)
    grad_accum = max(1, min(grad_accum, max(1, len(rows) // batch_size)))
    tokenizer = AutoTokenizer.from_pretrained(model, trust_remote_code=True)
    if tokenizer.pad_token is None:
        tokenizer.pad_token = tokenizer.eos_token
    net = AutoModelForCausalLM.from_pretrained(
        model,
        torch_dtype=torch.bfloat16 if torch.cuda.is_available() else torch.float32,
        device_map="auto",
    )
    cfg = GRPOConfig(
        output_dir=out,
        learning_rate=lr,
        per_device_train_batch_size=batch_size,
        gradient_accumulation_steps=grad_accum,
        num_generations=num_generations,
        max_completion_length=max_completion_length,
        num_train_epochs=epochs,
        max_steps=max_steps,
        logging_steps=1,
        save_strategy="no",
        report_to="none",
        beta=0.04,
        temperature=0.9,
        seed=seed,
    )
    reward_fn = make_reward(timeout=timeout, mode=reward_mode)
    trainer = GRPOTrainer(
        model=net,
        reward_funcs=reward_fn,
        args=cfg,
        train_dataset=Dataset.from_list(rows),
        peft_config=LoraConfig(
            r=16, lora_alpha=32, lora_dropout=0.05, task_type="CAUSAL_LM",
            target_modules=["q_proj", "k_proj", "v_proj", "o_proj"],
        ),
    )
    trainer.train()
    trainer.save_model(out)
    tokenizer.save_pretrained(out)

    records = getattr(reward_fn, "records", [])
    if records:
        Path(out, "reward_rows.jsonl").write_text(
            "\n".join(json.dumps(r, ensure_ascii=False) for r in records) + "\n",
            encoding="utf-8",
        )
    stats = summarize_rewards(records, reward_mode)
    return {"tasks": len(tasks), "steps": trainer.state.global_step, "out": out, **stats}


def summarize_rewards(records: list[dict[str, Any]], reward_mode: str = "dense") -> dict[str, Any]:
    """奖励分布：各取值占比、代码解析率、编译率、非零奖励比例（≈有效梯度覆盖率）。"""
    if not records:
        return {}
    rewards = [r["reward"] for r in records]
    dist: dict[str, int] = {}
    for value in rewards:
        dist[str(value)] = dist.get(str(value), 0) + 1
    nonzero = sum(1 for v in rewards if v > 0.05)
    return {
        "completions": len(records),
        "code_rate": round(sum(1 for r in records if r["code"]) / len(records), 4),
        "test_pass_rate": round(nonzero / len(records), 4),
        "reward_mean": round(sum(rewards) / len(rewards), 4),
        "reward_mode": reward_mode,
        "reward_dist": dict(sorted(dist.items(), key=lambda kv: -kv[1])[:6]),
    }
