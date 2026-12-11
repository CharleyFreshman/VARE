# RAG 事实核查流水线（冻结快照）

从 RAG 事实核查项目（BM25 两阶段定位 + LLM/规则判定）冻结下来的多文件快照，语料换成了 4 篇小型样本，
不含任何网络依赖。

## 数据流

1. `parsing.py` 把 `corpus.csv` 的 `full_text` 还原成 `(doc_id, section, text)` 单元。
2. `bm25.py` 对章节与文献标题摘要分别打分。
3. `locate.py` 先按「段内最高分 + 0.2 × 文献分」选文献，再在文献内取段落 argmax，取前 3 段做判定上下文。
4. `judge.py` 离线走规则判定：陈述里的数字在上文中缺失，或陈述与上文的否定极性不一致，判 0，否则判 1。
5. `pipeline.py` 串起以上步骤，输出 `label` 与证据段。

## 运行

```
python -m pytest -q
python pipeline.py "Chronic sleep deprivation reduced synaptic density by 12.5% after 8 weeks."
```
