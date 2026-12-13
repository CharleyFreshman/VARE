"""TRL DPO：在 SFT adapter 基础上做偏好优化，torch/trl 全部懒加载，--dry-run 无依赖可跑。

数据来自 vare/data/preference.py 的 pair（prompt / chosen / rejected 三段消息），
这里用 tokenizer 的 chat template 渲染成字符串：chosen/rejected 只保留 prompt 之后的部分，
TRL 会自动拼回 prompt + completion 并只在 completion 上算 logprob。
"""

from __future__ import annotations

import argparse
import json
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any

from vare.chatml import openai_to_hf

HF_MODEL = "Qwen/Qwen2.5-Coder-1.5B-Instruct"
DEFAULT_OUT = "adapters/qwen25-coder-1.5b-dpo"
TARGET_MODULES = ["q_proj", "k_proj", "v_proj", "o_proj", "gate_proj", "up_proj", "down_proj"]
CHARS_PER_TOKEN = 3.0


@dataclass
class DPOConfig:
    data: str = "data/dpo/train.jsonl"
    out: str = DEFAULT_OUT
    model: str = HF_MODEL
    adapter: str = ""
    beta: float = 0.1
    lr: float = 5e-5
    epochs: float = 1.0
    batch_size: int = 1
    grad_accum: int = 8
    max_len: int = 4096
    lora_r: int = 16
    lora_alpha: int = 32
    lora_dropout: float = 0.05
    limit: int = 0
    seed: int = 0
    dry_run: bool = False


def read_pairs(path: str | Path) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line:
            rows.append(json.loads(line))
    return rows


def pair_texts(pair: dict[str, Any], tokenizer: Any) -> dict[str, str]:
    """渲染成 TRL 的字符串三元组；chosen/rejected 去掉与 prompt 重合的前缀。"""
    prompt = openai_to_hf(pair["prompt"])
    prompt_text = tokenizer.apply_chat_template(prompt, tokenize=False, add_generation_prompt=True)

    def body(completion: list[dict[str, Any]]) -> str:
        full = tokenizer.apply_chat_template(prompt + openai_to_hf(completion), tokenize=False)
        if not full.startswith(prompt_text):
            raise ValueError("chat template 渲染不单调，completion 无法与 prompt 对齐")
        return full[len(prompt_text) :]

    return {
        "prompt": prompt_text,
        "chosen": body(pair["chosen"]),
        "rejected": body(pair["rejected"]),
    }


def plan(cfg: DPOConfig, pairs: list[dict[str, Any]]) -> dict[str, Any]:
    chars = sum(
        len(json.dumps(p["chosen"], ensure_ascii=False)) + len(json.dumps(p["rejected"], ensure_ascii=False))
        for p in pairs
    )
    return {
        "pairs": len(pairs),
        "tasks": len({p["task_id"] for p in pairs}),
        "chars": chars,
        "est_tokens": int(chars / CHARS_PER_TOKEN),
        "model": cfg.model,
        "adapter": cfg.adapter or "无（从基座开始）",
        "beta": cfg.beta,
        "max_len": cfg.max_len,
        "epochs": cfg.epochs,
        "effective_batch": cfg.batch_size * cfg.grad_accum,
        "data": cfg.data,
    }


def run(cfg: DPOConfig) -> dict[str, Any]:
    pairs = read_pairs(cfg.data)
    if cfg.limit > 0:
        pairs = pairs[: cfg.limit]
    if not pairs:
        raise ValueError(f"没有可用偏好对: {cfg.data}")
    summary = plan(cfg, pairs)
    if cfg.dry_run:
        summary["dry_run"] = True
        return summary
    summary.update(_train(cfg, pairs))
    return summary


def _train(cfg: DPOConfig, pairs: list[dict[str, Any]]) -> dict[str, Any]:
    import torch
    from datasets import Dataset
    from peft import LoraConfig, PeftModel, get_peft_model
    from transformers import AutoModelForCausalLM, AutoTokenizer
    from trl import DPOConfig as TRLConfig
    from trl import DPOTrainer

    tokenizer = AutoTokenizer.from_pretrained(cfg.model)
    if tokenizer.pad_token_id is None:
        tokenizer.pad_token = tokenizer.eos_token

    rows = [pair_texts(pair, tokenizer) for pair in pairs]
    dataset = Dataset.from_dict({key: [row[key] for row in rows] for key in ("prompt", "chosen", "rejected")})

    has_cuda = torch.cuda.is_available()
    model = AutoModelForCausalLM.from_pretrained(
        cfg.model, torch_dtype=torch.bfloat16 if has_cuda else torch.float32
    )
    model.config.use_cache = False
    model.enable_input_require_grads()
    if cfg.adapter:
        # 在已训练好的 SFT adapter 上继续 DPO，避免从零学起
        model = PeftModel.from_pretrained(model, cfg.adapter, is_trainable=True)
    else:
        model = get_peft_model(
            model,
            LoraConfig(
                r=cfg.lora_r,
                lora_alpha=cfg.lora_alpha,
                lora_dropout=cfg.lora_dropout,
                bias="none",
                task_type="CAUSAL_LM",
                target_modules=TARGET_MODULES,
            ),
        )

    out_dir = Path(cfg.out)
    out_dir.mkdir(parents=True, exist_ok=True)
    args = TRLConfig(
        output_dir=str(out_dir / "checkpoints"),
        beta=cfg.beta,
        learning_rate=cfg.lr,
        num_train_epochs=cfg.epochs,
        per_device_train_batch_size=cfg.batch_size,
        gradient_accumulation_steps=cfg.grad_accum,
        max_length=cfg.max_len,
        warmup_steps=1,
        lr_scheduler_type="cosine",
        bf16=has_cuda,
        logging_steps=1,
        save_strategy="no",
        gradient_checkpointing=True,
        gradient_checkpointing_kwargs={"use_reentrant": False},
        report_to="none",
        remove_unused_columns=False,
        dataloader_num_workers=2,
        seed=cfg.seed,
    )
    trainer = DPOTrainer(
        model=model,
        ref_model=None,
        args=args,
        train_dataset=dataset,
        processing_class=tokenizer,
    )
    trainer.train()

    model.save_pretrained(str(out_dir))
    tokenizer.save_pretrained(str(out_dir))
    meta = {
        "config": asdict(cfg),
        "pairs": len(rows),
        "cuda": has_cuda,
        "device": torch.cuda.get_device_name(0) if has_cuda else "cpu",
        "log_history": trainer.state.log_history,
        "torch": torch.__version__,
    }
    (out_dir / "train_meta.json").write_text(
        json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    losses = [h["loss"] for h in trainer.state.log_history if "loss" in h]
    return {
        "trained_pairs": len(rows),
        "loss_first": round(losses[0], 4) if losses else None,
        "loss_last": round(losses[-1], 4) if losses else None,
        "device": meta["device"],
        "out": str(out_dir),
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="vare.train.dpo", description="LoRA DPO 偏好优化")
    parser.add_argument("--data", default="data/dpo/train.jsonl")
    parser.add_argument("--out", default=DEFAULT_OUT)
    parser.add_argument("--model", default=HF_MODEL)
    parser.add_argument("--adapter", default="", help="在已有 LoRA adapter 上继续训练")
    parser.add_argument("--beta", type=float, default=0.1)
    parser.add_argument("--lr", type=float, default=5e-5)
    parser.add_argument("--epochs", type=float, default=1.0)
    parser.add_argument("--batch-size", type=int, default=1)
    parser.add_argument("--grad-accum", type=int, default=8)
    parser.add_argument("--max-len", type=int, default=4096)
    parser.add_argument("--limit", type=int, default=0)
    parser.add_argument("--seed", type=int, default=0)
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args(argv)

    cfg = DPOConfig(
        data=args.data,
        out=args.out,
        model=args.model,
        adapter=args.adapter,
        beta=args.beta,
        lr=args.lr,
        epochs=args.epochs,
        batch_size=args.batch_size,
        grad_accum=args.grad_accum,
        max_len=args.max_len,
        limit=args.limit,
        seed=args.seed,
        dry_run=args.dry_run,
    )
    try:
        summary = run(cfg)
    except (OSError, ValueError) as exc:
        print(f"[dpo] {exc}")
        return 2
    for key, value in summary.items():
        print(f"{key:<20} {value}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
