"""对外提供检索接口，调用方无需依赖包内文件名。"""

# 将同目录 retrieval.py 中的函数暴露给包的调用方，例如 from rag_demo.retrieval import search_tfidf。
from .retrieval import extract_terms, fuse_rrf, load_index, search_keywords, search_tfidf

__all__ = ["extract_terms", "fuse_rrf", "load_index", "search_keywords", "search_tfidf"]
