# Adapter 归档清单

所有训练默认 `seed = 0`（`vare/train/*.py`），LoRA `r=16, alpha=32, dropout=0.05`，目标模块 `q/k/v/o_proj`（GRPO）或各训练脚本默认（SFT/DPO 同源）。
基座统一 `Qwen/Qwen2.5-Coder-1.5B-Instruct` 或 `Qwen/Qwen2.5-Coder-3B-Instruct`，集群路径 `~/vare2/adapters/`。

| Adapter | 基座 | 训练 | 数据 | 超参 | 本地 | 对应结论 |
| --- | --- | --- | --- | --- | --- | --- |
| `qwen25-coder-1.5b-sft` | 1.5B | SFT | 61 条 success | 3 epoch / 12 步，lr 1e-4，bs2×accum8，max_len 8192 | 否 | W3 §2（1.5B 工具格式）
| `qwen25-coder-1.5b-sft-fix` | 1.5B | SFT（渲染修复） | 61 条 success | 3 epoch / 12 步，lr 1e-4 | 否 | W3 §2
| `qwen25-coder-3b-sft-e10` | 3B | SFT | 61 条 success | 10 epoch / 30 步，lr 1e-4 | 否 | W3 §2（L1 0/24）
| `qwen25-coder-3b-sft-fix-e10` | 3B | SFT（渲染修复） | 61 条 success | 10 epoch / 30 步，lr 1e-4 | 否 | W3 §2
| `qwen25-coder-3b-dpo` | 3B（续 `sft-fix-e10`） | DPO | 45 对 / 9 任务 | 2 epoch / 12 步，beta 0.1，lr 5e-5，bs1×accum8，max_len 4096 | 否 | W3 §3（L1 1/24）
| `qwen25-coder-3b-sft-cl12` | 3B | SFT（闭环过滤） | 22 条 success | 10 epoch / 20 步，lr 1e-4 | 否 | W3 §2（L1 0/24）
| `qwen25-coder-3b-grpo-step2` | 3B | GRPO | 14 题单步训练集 | 20 步，8 采样，lr 1e-5，bs8×accum2，max_len 512，temp 0.9，beta 0.04 | **是** | W3 §5.3（训练题 0.714）/ §5.4（留出集 0.700）
| `qwen25-coder-3b-grpo-step40` | 3B | GRPO | 同 14 题 | 40 步，其余同 20 步 | **是** | W3 §5.6（训练题 0.679 / 留出集 0.686）
| `qwen25-coder-3b-grpo-step20-15t` | 3B | GRPO（dense） | 15 题（5 族 × 3 档） | 20 步，`reward_mode dense`，其余同上 | **是** | W3 §5.11（训练集 +0.013、同族 −0.040、跨族 −0.029，均在噪声内）
| `qwen25-coder-3b-grpo-step20-sparse` | 3B | GRPO（sparse） | 同 15 题 | 20 步，`reward_mode sparse`（全过才 1.0），其余同上 | **是** | W3 §5.12（本地为第 2 次训练产物，`reward_dist {0.0: 84, 1.0: 76}`；两次训练互有高低）
| `legacy-grpo-flat` | 3B | GRPO | 41 题生成题 | 40 步 / 8 采样（作业 1750816），早期直接存到 `adapters/` 根目录 | **是** | W3 §5.1（奖励恒 0.05，后证实是奖励子进程用错解释器；无复用价值，仅留档） |

## 数据划分

- Agent 轨迹：`python -m vare data` 从 `~/vare/logs` 1196 条轨迹构建 784 样本，按任务内容哈希划分 train/val/test；`--max-steps 12 --closed-loop` 过滤后剩 137 条（success 51）。
- 偏好对：`python -m vare pref --splits train --max-pairs 8` → 45 对 / 9 任务，rejected 中 `failure 43 / partial 2`。
- 单步集：`python scripts/make_step_set.py`（15 题训练，5 族 × 3 档）与 `--set holdout`（14 题跨族留出）+ `--set holdout_same`（5 题同族留出），`tests/test_step_eval.py` 守训练/留出隔离。

## 复现

```bash
# 1) 只评测现成 adapter（集群，全部经 auto_free 路由）
qsub -q auto_free -v SET=benchmark/generated/step,REPEAT=5,TAG=base scripts/step_eval.pbs
qsub -q auto_free -v SET=benchmark/generated/step_holdout,REPEAT=5,TAG=holdout-base,PORT=8071 scripts/step_eval.pbs
qsub -q auto_free -v SET=benchmark/generated/step_holdout,REPEAT=5,TAG=holdout-grpo2,PORT=8072,ADAPTER=adapters/qwen25-coder-3b-grpo-step2 scripts/step_eval.pbs

# 2) 重训 GRPO（20 或 40 步）
MODEL=Qwen/Qwen2.5-Coder-3B-Instruct OUT=adapters/qwen25-coder-3b-grpo-step40 \
  MAX_STEPS=40 NUM_GEN=8 BATCH=8 qsub -q auto_free scripts/train_grpo.pbs

# 3) SFT / DPO
EPOCHS=10 MODEL=Qwen/Qwen2.5-Coder-3B-Instruct OUT=adapters/qwen25-coder-3b-sft-fix-e10 \
  qsub -q auto_free scripts/train_sft.pbs
ADAPTER=adapters/qwen25-coder-3b-sft-fix-e10 OUT=adapters/qwen25-coder-3b-dpo \
  qsub -q auto_free scripts/train_dpo.pbs
```

## 目录内容（2026-12-22 清理后）

每个 adapter 目录只保留复算必需文件：`adapter_config.json` + `adapter_model.safetensors` + `training_args.bin`（GRPO 另含 `reward_rows.jsonl`），SFT/DPO 另有 `train_meta.json`。

已删除的冗余（共 190.5 MB，目录 560.0 → 369.5 MB）：

- `qwen25-coder-3b-dpo/ref/`：TRL DPO 的参考策略副本，权重与 adapter 本体重复，评测不加载；
- `*/checkpoints/`：空目录（训练中途 checkpoint 未保留）；
- 每个目录的 `tokenizer.json`（11 MB）与 `chat_template.jinja`：与 3B base 完全一致（训练时由 `tokenizer.save_pretrained` 从基座复制）。加载方一律用基座 tokenizer（`vare/serve.py` 从 `--model` 取；`vare/train/sft.py::check_adapter` 已改为从 `model_name` 取），adapter 目录不再自带分词器；
- `legacy-grpo-flat` **保留**（39 MB）：奖励恒 0.05 那次训练的唯一产物，用作「奖励从未生效」的留档证据；要腾空间它可单独删，MANIFEST 记录已足够复述结论。

`.git` 历史中仍存有清理前的 blob（当前 `.git` 约 294 MB）；只在工作区省下 190 MB，仓库彻底瘦身需改写历史，本轮未做。

## 说明

- 本地归档 7 个 adapter（`sft-fix-e10`、`dpo`、`grpo-step2`、`grpo-step40`、`grpo-step20-15t`、`grpo-step20-sparse`、`legacy-grpo-flat`）；1.5B 系列、`3b-sft-e10`、`3b-sft-cl12` 仍在集群 `~/vare2/adapters/`，按上表名称可直接复算（结论均为负向，不影响报告数字）。
- `legacy-grpo-flat` 是唯一扁平布局的产物（早期 `--out adapters` 直接写到根目录），由 TRL `save_pretrained` 生成过一份 HF 默认 model card（全是 `[More Information Needed]` 占位），已删除，信息以本文件为准。
- 奖励分布可逐条复算：`adapters/*/reward_rows.jsonl` 每行含 `task_id / code / compiles / reward / chars`（GRPO 40 步：216×1.0 + 104×0.05，code_rate 1.0）。
- 环境：训练 `~/vare_train`（torch 2.14.1+cu126 / transformers 5.27.1 / peft 0.22.0 / trl 1.20.0 / pytest 9.2.0），评测 `~/vare_py`。
