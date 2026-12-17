# Week 13 · FastAPI 模型服务与推理一致性

[总路线](../docs/java-ai-weekly-roadmap.md) · [知识点](knowledge-notes.md)
· [面试问答](interview-questions.md)

## 本周交付

把 Week 10 的工单分类 Pipeline 交付为可由 Java 调用的 HTTP 服务。
建议在 `week13/api.py` 实现，实验记录写到本周的 `review.md`。

## 实现顺序

1. 使用 Week 10 保存的基线，在 C 族比较阈值 0.35、0.40、0.45、0.50 和 0.60。
   记录自动处理覆盖率和错误数。先选误派最少的非零覆盖方案，同分选覆盖率较高的配置。
   若全部转人工，先排查原因。冻结后在 D 族测试一次，记录分母和限制。
2. 用 FastAPI 的 lifespan 加载本地训练的 Pipeline 和版本。
   提供 `GET /ready` 和 `POST /predict`。输入 `text` 去两端空白后长度为 1–500 字符。
3. 按下方样例约定字段。用模型的 `classes_` 对齐最高概率和类别。
   若向量全零或最高概率低于阈值，返回 `review` 和空标签。
   输入校验错误返回 422，模型未就绪返回 503。
4. 写三条黄金样例，固定输入、版本、预期标签、概率容差与路由。
   再用 curl 或 TestClient 对照内存预测和 HTTP 响应。
   保存有效请求与两种错误响应供下周复用。

## 示例契约

`POST /predict` 请求体为 `{"text":"申请退款"}`。以下数字仅示范响应格式。

```json
{
  "status": "auto",
  "label": "billing",
  "confidence": 0.91,
  "model_version": "ticket-v1"
}
```

`status` 只接受 `auto` 或 `review`。`confidence` 取最高概率，范围为 0 到 1。
用 `X-Request-Id` 请求头关联服务日志。写完后从仓库根目录运行以下命令。

```bash
python -m uvicorn week13.api:app --host 127.0.0.1 --port 8000
```

## 自测清单

按 Week 10 的原始模板、默认逻辑回归和字符特征，本地验证集共 30 条。
以上五档阈值下，自动处理数依次为 30、22、14、2、0。
这是对照样例。改写模板或更换模型后，重点检查阈值升高时自动处理数是否单调不增。

- [ ] 同版本、同一文本的离线与接口标签一致，原始最高概率绝对差小于 1e-6。
  按原始概率判断后再做展示格式化。
- [ ] 空白和超长输入返回 422，词表外文本进入人工复核。
  有效响应始终包含版本，且 `review` 时标签为 null。
- [ ] 模拟缺模型文件，验证就绪接口和推理均返回 503。
  恢复模型并重启后复测。对没有自动处理样本的分组，准确率记为未定义。

## 离线练习与排错

缺 FastAPI 时把 `predict_one(text)` 做成纯函数，
用本地 JSON 输入复现同样的字段和异常分类。HTTP 状态在安装依赖后补测。

复盘时写下输入、实际输出和一个需要解释的差异。

[复盘模板](../docs/weekly-review-template.md)
[上一周](../week12/README.md) · [下一周](../week14/README.md)
