"""RAG 复习练习与测试。"""
dict_chunks = {
    "p0004_01": {
        "chunk_id": "p0004_01",
        "page": 4,
        "chunk": "LINQ（语言集成查询）是 .NET 框架的一组功能，可为 C# 提供类似 SQL 的查询能力...",
        "score": 0.4231,              # 注意：保留的是 TF-IDF 那路的原始分数
        "rrf_score": 0.016393 + 0.016393,   # = 0.032786  ★ 两路都 rank1，叠加
    },

    "p0012_01": {
        "chunk_id": "p0012_01",
        "page": 12,
        "chunk": "LINQ to SQL 将关系数据库映射为对象模型，使用表达式树翻译为 T-SQL...",
        "score": 0.2587,
        "rrf_score": 0.015873 + 0.016129,   # = 0.032002  ★ 两路都命中
    },

    "p0007_03": {
        "chunk_id": "p0007_03",
        "page": 7,
        "chunk": "通过 IEnumerable 接口，LINQ to Objects 可对内存中的集合执行延迟查询...",
        "score": 0.3102,
        "rrf_score": 0.016129,            # = 0.016129  仅 TF-IDF 通道 rank2
    },

    "p0018_01": {
        "chunk_id": "p0018_01",
        "page": 18,
        "chunk": "查询语法与方法语法可互换，编译器会将查询表达式翻译为方法链...",
        "score": 1,                       # 关键词通道的原始分数（命中次数）
        "rrf_score": 0.015873,            # = 0.015873  仅关键词通道 rank3
    },

    "p0015_02": {
        "chunk_id": "p0015_02",
        "page": 15,
        "chunk": "标准查询运算符包括 Where、Select、Join 等，它们扩展了集合操作...",
        "score": 0.1988,
        "rrf_score": 0.015625,           # = 0.015625  仅 TF-IDF 通道 rank4
    },
}


ranked = sorted(
    dict_chunks.values(),
    key=lambda x: (-x['rrf_score'], x['chunk_id'])
)
print(ranked[:3])
