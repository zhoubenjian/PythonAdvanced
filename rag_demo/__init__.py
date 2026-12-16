from pathlib import Path


# 当前脚本的绝对路径
print(f"Absolute Path: {Path(__file__).resolve()}")                 # /home/benjamin/Github/python/PythonAdvanced/rag_demo/__init__.py

# 当前脚本的父目录
print(f"Parent Directory: {Path(__file__).resolve().parent}")       # /home/benjamin/Github/python/PythonAdvanced/rag_demo
print(f"Parent Directoty: {Path(__file__).resolve().parents[0]}")   # /home/benjamin/Github/python/PythonAdvanced
