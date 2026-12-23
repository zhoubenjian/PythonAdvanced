# 专题 02 双路检索、RRF 和检索评估

[总路线](../README.md) · [知识点](knowledge-notes.md)
· [面试题与参考答案](interview-questions.md)

## 专题目标

比较 TF-IDF、关键词匹配和 RRF，在固定标注问题上记录各自取舍。

## 交付物

继续使用[检索模块](../retrieval/retrieval.py)。
[标注题集](../evaluation/questions.jsonl)、[批量评测](../evaluation/evaluate_retrieval.py)
和[单题分析](../evaluation/analyze_retrieval.py) 放在 `rag_demo/evaluation/`。

## 开发任务

1. 实现关键词通道。合成样例至少覆盖 `C#`、`async` 和 `IAsyncEnumerable`，用明确的大小
   写及标识符规则计算匹配分数。两路各取前 10 个有效块。
2. 按 `chunk_id` 融合排名。每路名次从 1 开始，每次命中贡献 `1 / (60 + rank)`，缺席贡献
   0。同一路每个 ID 最多计一次，融合后取前 5，平分时使用固定顺序。
3. 手工标注至少 8 条可回答题和 4 条手册外问题。可回答题记 `question_id`、问题、预期页
   和简短证据。用 JSONL 保存，每行一条记录。
4. 分别跑三种检索，记录页级 Hit@5、MRR@5 和一个未命中例子。判断命中时使用任一标注页出
   现在前 5 块的条件。手册外题单独记录是否仍有候选。

## 验收清单

- [x] 用排名 `[a, b]` 和 `[b, c]` 手算，`b` 排第一，其分数是 `1/62 + 1/61`。
- [x] 给三种方法相同问题与 K，报告命中分子和问题分母。标注多页时，明确 Hit@K 统计是否
  命中任一页。
- [x] 记录至少一个词法检索的失败例。若暂时没有失败，换成同义改写或简称后重测，记录真实
  结果。

## 内网练习

关键词、RRF 和评估都可用标准库和假排名先做。只有真实 TF-IDF 对照需要 scikit-learn。

## 复盘记录

[首轮评测与失败案例](retrieval-review.md) 包含复现命令、逐题分析和下一轮对照实验。

用 [周复盘模板](../../docs/weekly-review-template.md) 记录命令、实际结果和一个失败用例。
提交前确认文档中的完成状态和自己跑出的结果一致。
