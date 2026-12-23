# 专题 01 索引持久化与 TF-IDF 检索

[总路线](../README.md) · [知识点](knowledge-notes.md)
· [面试题与参考答案](interview-questions.md)

## 专题目标

复用现有 PDF 处理和向量化代码，先落盘索引，再用一个独立的命令行进程查询。

## 交付物

[构建脚本](../indexing/build_index.py) 负责构建，
[检索模块](../retrieval/retrieval.py) 负责加载和查询。

## 开发任务

1. 核对建索引脚本已将 `vectorizer`、`index_matrix` 和 `chunks` 写到 `rag_demo/data/index.pkl`。
   使用 `with path.open("wb")`。只读取自己构建的产物，并记录构建环境版本。
2. 在 `retrieval.py` 增加加载入口。用保存的向量化器对 `[query]` 调用 `transform()`。
   空白问题或零向量返回空列表。
3. 导入 `sklearn.metrics.pairwise.cosine_similarity`，传入查询向量和索引矩阵，
   得到形状为 `(1, 块数)` 的分数。取第一行，过滤分数为零的块，
   按分数降序、行号升序取 Top-K，返回 `chunk_id`、`page`、正文和分数。
4. 实现 CLI 查询入口。打印页码、得分和正文预览，再打开 PDF 核对一条 `async` 或 `LINQ`
   查询。

## 验收清单

- [x] 在独立查询进程从磁盘加载索引。
  矩阵行数和块数相等，查询向量列数一致。
- [x] 用 `async await` 和 `LINQ 查询` 做两块合成语料，查询 `async`，第一名为前一块。
  再用数字或符号构造没有词表命中的查询，确认返回空列表。
- [x] 核对第 4 页块仍是 `p0004_01` 和 `p0004_02`。真实查询能按页码回到 PDF 原文。

## 运行与实测结果

在仓库根目录运行。如果本机已有自己构建的索引，可以从第二条命令开始。

```bash
python -m rag_demo.indexing.build_index
python -m rag_demo.retrieval "LINQ"
python -m rag_demo.retrieval "C# 中 async 和 await 如何使用？"
python -m rag_demo.retrieval --help
```

本机索引矩阵为 `(3448, 459090)`。以下两个查询各返回 5 条结果。

| 查询 | 首条块 ID | PDF 页码 | 余弦相似度 |
| --- | --- | ---: | ---: |
| `LINQ` | `p0375_01` | 375 | 0.30760 |
| C# 中 async 和 await 如何使用？ | `p0575_03` | 575 | 0.29554 |

用 PyCharm 的 Debug 入口时，在运行配置的 **Parameters** 中填 `LINQ`。
查询含空格时用双引号把整句作为一个参数传入。省略 `query` 会触发参数校验。

## 内网练习

缺 PyMuPDF 时，用两到三条带手写页码的合成块完成保存和检索。缺 scikit-learn 时先用手算
向量校核余弦排序，待依赖补齐再跑真实索引。

## 复盘记录

用 [周复盘模板](../../docs/weekly-review-template.md) 记录命令、实际结果和一个失败用例。
提交前确认文档中的完成状态和自己跑出的结果一致。
