"""Qwen2.5-Coder LoRA SFT：torch/transformers/peft 全部懒加载，--dry-run 无依赖可跑。

本地只做数据校验与冒烟，真实训练在集群 GPU 上执行（scripts/train_sft.pbs）。
"""

from __future__ import annotations

import argparse
import json
import math
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any

from vare.chatml import openai_to_hf
from vare.train.dataset import encode_sample, read_dataset

HF_MODEL = "Qwen/Qwen2.5-Coder-1.5B-Instruct"
DEFAULT_OUT = "adapters/qwen25-coder-1.5b-sft"
TARGET_MODULES = ["q_proj", "k_proj", "v_proj", "o_proj", "gate_proj", "up_proj", "down_proj"]
CHARS_PER_TOKEN = 3.0


@dataclass
class TrainConfig:
    data: str = "data/train.jsonl"
    out: str = DEFAULT_OUT
    model: str = HF_MODEL
    quality: tuple[str, ...] = ("success",)
    max_len: int = 8192
    epochs: float = 3.0
    lr: float = 1e-4
    batch_size: int = 2
    grad_accum: int = 8
    lora_r: int = 16
    lora_alpha: int = 32
    lora_dropout: float = 0.05
    limit: int = 0
    seed: int = 0
    dry_run: bool = False


def plan(cfg: TrainConfig, rows: list[dict[str, Any]]) -> dict[str, Any]:
    """不加载 tokenizer 的粗估：样本数、消息数、字符数、约算 Token。"""
    msgs = sum(len(r.get("messages") or []) for r in rows)
    chars = sum(len(json.dumps(r.get("messages") or [], ensure_ascii=False)) for r in rows)
    return {
        "samples": len(rows),
        "messages": msgs,
        "chars": chars,
        "est_tokens": int(chars / CHARS_PER_TOKEN),
        "model": cfg.model,
        "max_len": cfg.max_len,
        "epochs": cfg.epochs,
        "effective_batch": cfg.batch_size * cfg.grad_accum,
        "data": cfg.data,
    }


def run(cfg: TrainConfig) -> dict[str, Any]:
    rows = read_dataset(cfg.data, cfg.quality)
    if cfg.limit > 0:
        rows = rows[: cfg.limit]
    if not rows:
        raise ValueError(f"没有可用样本: {cfg.data} quality={cfg.quality or 'all'}")
    summary = plan(cfg, rows)
    if cfg.dry_run:
        summary["dry_run"] = True
        return summary
    summary.update(_train(cfg, rows))
    return summary


def check_adapter(
    adapter_dir: str, model_name: str, data: str, max_new_tokens: int = 256
) -> dict[str, Any]:
    """加载 adapter 做一次贪心生成，验收「Adapter 可加载推理」。"""
    import torch
    from peft import PeftModel
    from transformers import AutoModelForCausalLM, AutoTokenizer

    rows = read_dataset(data, ())
    if not rows:
        raise ValueError(f"没有可用样本: {data}")
    tok = AutoTokenizer.from_pretrained(adapter_dir)
    base = AutoModelForCausalLM.from_pretrained(
        model_name, torch_dtype=torch.bfloat16 if torch.cuda.is_available() else torch.float32
    )
    model = PeftModel.from_pretrained(base, adapter_dir).eval()
    prompt = [m for m in rows[0]["messages"] if m.get("role") in ("system", "user")]
    text = tok.apply_chat_template(prompt, tokenize=False, add_generation_prompt=True)
    inputs = tok(text, return_tensors="pt").to(model.device)
    with torch.no_grad():
        out = model.generate(**inputs, max_new_tokens=max_new_tokens, do_sample=False)
    reply = tok.decode(out[0][inputs["input_ids"].shape[1] :], skip_special_tokens=False)
    return {"adapter": adapter_dir, "sample": rows[0].get("sample_id"), "reply": reply}


def _train(cfg: TrainConfig, rows: list[dict[str, Any]]) -> dict[str, Any]:
    import torch
    from peft import LoraConfig, get_peft_model
    from transformers import AutoModelForCausalLM, AutoTokenizer, Trainer, TrainingArguments

    tokenizer = AutoTokenizer.from_pretrained(cfg.model)
    if tokenizer.pad_token_id is None:
        tokenizer.pad_token = tokenizer.eos_token

    encoded: list[dict[str, Any]] = []
    for row in rows:
        # 数据里 arguments 是字符串，必须先转 dict，否则模板会二次转义，与推理服务渲染不一致
        item = encode_sample(openai_to_hf(row["messages"]), tokenizer, cfg.max_len)
        if item["label_tokens"] > 0:
            encoded.append(item)
    if not encoded:
        raise ValueError("样本全部被截断到无 assistant 标签，检查 max_len 或数据")

    class _Dataset(torch.utils.data.Dataset):
        def __len__(self) -> int:
            return len(encoded)

        def __getitem__(self, i: int) -> dict[str, Any]:
            return {"input_ids": encoded[i]["input_ids"], "labels": encoded[i]["labels"]}

    pad_id = tokenizer.pad_token_id

    def collate(batch: list[dict[str, Any]]) -> dict[str, Any]:
        width = max(len(x["input_ids"]) for x in batch)
        input_ids = torch.full((len(batch), width), pad_id, dtype=torch.long)
        labels = torch.full((len(batch), width), -100, dtype=torch.long)
        attention = torch.zeros((len(batch), width), dtype=torch.long)
        for i, x in enumerate(batch):
            n = len(x["input_ids"])
            input_ids[i, :n] = torch.tensor(x["input_ids"], dtype=torch.long)
            labels[i, :n] = torch.tensor(x["labels"], dtype=torch.long)
            attention[i, :n] = 1
        return {"input_ids": input_ids, "labels": labels, "attention_mask": attention}

    has_cuda = torch.cuda.is_available()
    model = AutoModelForCausalLM.from_pretrained(
        cfg.model, torch_dtype=torch.bfloat16 if has_cuda else torch.float32
    )
    model.config.use_cache = False
    model.enable_input_require_grads()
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
    steps_per_epoch = max(1, math.ceil(len(encoded) / (cfg.batch_size * cfg.grad_accum)))
    total_steps = max(1, int(steps_per_epoch * cfg.epochs))
    args = TrainingArguments(
        output_dir=str(out_dir / "checkpoints"),
        num_train_epochs=cfg.epochs,
        per_device_train_batch_size=cfg.batch_size,
        gradient_accumulation_steps=cfg.grad_accum,
        learning_rate=cfg.lr,
        lr_scheduler_type="cosine",
        warmup_steps=max(1, int(total_steps * 0.03)),
        bf16=has_cuda,
        logging_steps=5,
        save_strategy="no",
        gradient_checkpointing=True,
        gradient_checkpointing_kwargs={"use_reentrant": False},
        report_to="none",
        remove_unused_columns=False,
        dataloader_num_workers=2,
        optim="adamw_torch",
        seed=cfg.seed,
    )
    trainer = Trainer(
        model=model,
        args=args,
        train_dataset=_Dataset(),
        data_collator=collate,
    )
    trainer.train()

    model.save_pretrained(str(out_dir))
    tokenizer.save_pretrained(str(out_dir))
    meta = {
        "config": asdict(cfg),
        "samples": len(encoded),
        "tokens": sum(len(x["input_ids"]) for x in encoded),
        "label_tokens": sum(x["label_tokens"] for x in encoded),
        "cuda": has_cuda,
        "device": torch.cuda.get_device_name(0) if has_cuda else "cpu",
        "log_history": trainer.state.log_history,
        "torch": torch.__version__,
    }
    (out_dir / "train_meta.json").write_text(
        json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    return {
        "trained_samples": len(encoded),
        "tokens": meta["tokens"],
        "label_tokens": meta["label_tokens"],
        "device": meta["device"],
        "out": str(out_dir),
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="vare.train.sft", description="LoRA SFT 微调")
    parser.add_argument("--data", default="data/train.jsonl")
    parser.add_argument("--out", default=DEFAULT_OUT)
    parser.add_argument("--model", default=HF_MODEL)
    parser.add_argument("--quality", default="success", help="逗号分隔的质量过滤，all 表示不过滤")
    parser.add_argument("--max-len", type=int, default=8192)
    parser.add_argument("--epochs", type=float, default=3.0)
    parser.add_argument("--lr", type=float, default=1e-4)
    parser.add_argument("--batch-size", type=int, default=2)
    parser.add_argument("--grad-accum", type=int, default=8)
    parser.add_argument("--lora-r", type=int, default=16)
    parser.add_argument("--lora-alpha", type=int, default=32)
    parser.add_argument("--limit", type=int, default=0)
    parser.add_argument("--seed", type=int, default=0)
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--check", action="store_true", help="只加载 --out 里的 adapter 生成一条回复")
    args = parser.parse_args(argv)

    if args.check:
        try:
            result = check_adapter(args.out, args.model, args.data)
        except (OSError, ValueError) as exc:
            print(f"[check] {exc}")
            return 2
        for key, value in result.items():
            print(f"{key:<20} {value}")
        return 0

    quality = (
        ()
        if args.quality.strip().lower() == "all"
        else tuple(x.strip() for x in args.quality.split(",") if x.strip())
    )
    cfg = TrainConfig(
        data=args.data,
        out=args.out,
        model=args.model,
        quality=quality,
        max_len=args.max_len,
        epochs=args.epochs,
        lr=args.lr,
        batch_size=args.batch_size,
        grad_accum=args.grad_accum,
        lora_r=args.lora_r,
        lora_alpha=args.lora_alpha,
        limit=args.limit,
        seed=args.seed,
        dry_run=args.dry_run,
    )
    try:
        summary = run(cfg)
    except (OSError, ValueError) as exc:
        print(f"[train] {exc}")
        return 2
    for key, value in summary.items():
        print(f"{key:<20} {value}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
