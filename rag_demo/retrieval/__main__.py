"""支持从仓库根目录运行 python -m rag_demo.retrieval。"""

# 前导点表示当前包，main 来自同目录的 retrieval.py。
from .retrieval import main


# 用 -m 执行包时进入这里。普通导入不会触发命令行解析或加载索引。
if __name__ == "__main__":
    main()
