# 从问题到引用：一次本地问答的完整流程

[专题 03](README.md) · [问答源码](../generation/ask.py)
· [检索源码](../retrieval/retrieval.py)

## 1. 先跑一次

在仓库根目录运行。新环境先按[开发指南](../development-guide.md)准备手册。
本地索引不随 Git 同步，已有对应索引时跳过第一条命令。

```bash
python -m rag_demo.indexing.build_index
python -m rag_demo.generation.ask
```

第二条命令运行模块中的断言，并打印固定题「什么是装箱与拆箱？」的结果。
当前使用本地抽取式回答器，无需联网或调用大模型。
模块正常退出、没有抛出断言错误，才表示后续拒答检查也通过了。

## 2. 跟着一次请求读代码

可以把 `ask(question, index)` 理解为 Java 的 Service 方法。
调用方加载一次索引并传入，`ask()` 为每个问题单独构建证据表。

```text
问题 → 检查空白 → TF-IDF 和关键词各取前 10 条
                ↓
          RRF 融合取前 5 条
                ↓
          构建证据表 → 本地抽取定义
                ↓
          提取引用编号 → 查表校验 → 回填来源
```

### 为什么取了 5 条候选，只用了 2 条证据？

两路检索使用不同的分数尺度。`fuse_rrf()` 按名次合并相同的块。
`build_evidence()` 再按顺序收录完整正文，最多 3 块、合计 1200 个字符。
空白块跳过，下一整块放不下就停止。以下是本地索引的实测结果。

| 排名 | 块 ID | 正文字数 | 处理结果 |
| --- | --- | ---: | --- |
| 1 | `p1038_01` | 500 | 分配编号 1 |
| 2 | `p1040_01` | 495 | 分配编号 2，累计 995 |
| 3 | `p1041_01` | 500 | 加入后为 1495，停止 |

第 4、5 块不再参与。这里用 Python 的 `len(chunk)` 计算字符数。
接入模型时还要按模型的分词规则核算 token 预算。

### 为什么最终只有一个引用？

`local_answer()` 去除问题首尾空白后，只支持上述固定题。
它在同一个片段中查找以「装箱是将」和「取消装箱将」开头的完整句子。
若第一块只包含一个定义，就继续找下一块。

这次第 1038 页的第一块已经包含两个定义。程序抽取的两句原文为

> 装箱是将值类型转换为 object 类型或由此值类型实现的任何接口类型的过程。
> 取消装箱将从对象中提取值类型。

回答末尾追加 `[1]`。第二块没有被用到，因此无须出现在 `citations` 中。

| 字段 | 本次取值 | 含义 |
| --- | --- | --- |
| `citation_id` | `1` | 本次证据表中的整数键，对应正文的 `[1]` |
| `chunk_id` | `p1038_01` | 索引中的块标识，保留字符串 |
| `page` | `1038` | PDF 解析时保留的原始页码 |

换一个问题后，`[1]` 可能指向完全不同的块。回填时只查询本次证据表。

## 3. 引用检查与拒答

`extract_citation_ids()` 提取方括号内的数字，转为整数并按首次出现顺序去重。
例如 `[2][1][2]` 得到 `[2, 1]`。这一步保留越界编号，交给下一步判断。

`validate_citations()` 逐个查表。遇到 `[1][99]` 时，即使 1 合法，
99 也无法追溯。仅删去引用列表中的 99 会让答案正文仍带有无来源的标记，
所以 `ask()` 丢弃整段回答并统一拒答。

| 条件 | 在哪里处理 |
| --- | --- |
| 问题为空白 | `ask()` 在检索前返回 |
| 无候选或没有片段能放入预算 | `build_evidence()` 返回空字典 |
| 不支持该问题或未找到完整定义 | `local_answer()` 返回 `None` |
| 没有数字引用或任一编号越界 | `validate_citations()` 返回 `None` |

上述情况都返回以下对象。正常回答则返回 `answered`、带编号的正文和来源列表。

```json
{
  "status": "insufficient_evidence",
  "answer": "资料不足，无法基于手册回答。",
  "citations": []
}
```

## 4. 复现一个容易忽略的反例

在仓库根目录启动 Python，整段运行下面的代码。
`patch.object` 只在对应的 `with` 代码块内临时替换函数，退出后自动恢复。
这里沿用真实索引，模拟空候选和几种回答器输出。

```python
from unittest.mock import patch
import rag_demo.generation.ask as demo

index = demo.load_index(demo.INDEX_PATH)
question = "什么是装箱与拆箱？"
refusal = {
    "status": "insufficient_evidence",
    "answer": "资料不足，无法基于手册回答。",
    "citations": [],
}

result = demo.ask(question, index)
assert result["status"] == "answered"
assert result["citations"] == [
    {"citation_id": 1, "chunk_id": "p1038_01", "page": 1038}
]
assert demo.ask("Redis 如何实现分布式锁？", index) == refusal
assert demo.ask("   ", index) == refusal

with patch.object(demo, "fuse_rrf", return_value=[]):
    assert demo.ask(question, index) == refusal

for text in ("无引用", "答案[99]", "答案[1][99]"):
    with patch.object(demo, "local_answer", return_value=text):
        assert demo.ask(question, index) == refusal

# 故意把转换方向说反，观察编号检查能发现什么。
wrong = "装箱是将引用类型转换为值类型的过程。[1]"
with patch.object(demo, "local_answer", return_value=wrong):
    print(demo.ask(question, index))
```

最后一条模拟回答仍然返回 `answered`，因为证据表里确实有编号 1。
对照第 1038 页可以发现，原文说的是从值类型转为 object 或相应接口类型。
校验器只核对了编号和来源，无法判断转换方向是否正确。

**面试复盘**　引用可追溯性回答「能找到哪段原文」。
忠实度还要回答「这段原文能否支持结论」。复核时可以把答案拆成独立陈述，
逐条对照引用片段，标记为支持、矛盾或证据不足。
