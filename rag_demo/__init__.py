# import numpy as np
#
# from pathlib import Path
#
#
# # 当前脚本的绝对路径
# print(f"Absolute Path: {Path(__file__).resolve()}")                 # /home/benjamin/Github/python/PythonAdvanced/rag_demo/__init__.py  Linux
#
# # 当前脚本的父目录绝对路径
# print(f"Parent Directory: {Path(__file__).resolve().parent}")       # /home/benjamin/Github/python/PythonAdvanced/rag_demo  Linux
# print(f"Parent Directoty: {Path(__file__).resolve().parents[0]}")   # /home/benjamin/Github/python/PythonAdvanced/rag_demo  Linux
#
#
# nums = np.array([-1.235, 2.236, 1.414, 1.732, -1.333, -4.123])
# '''
# 排序后的下标列表
# argsort 只支持升序，我们需要降序（-nums）
# '''
# rank_ids = (-nums).argsort(kind="stable")
# print(rank_ids)     # [1 3 2 0 4 5]
#
# top_k_ids = [i for i in rank_ids if nums[i] > 0][:5]
# print(top_k_ids)    # [1, 3, 2]
#
# print([nums[i] for i in top_k_ids])     # [2.236, 1.732, 1.414]
#
#
# set1 = {'iOS', 'C#', 'Python', 'Java', 'Swift'}
# set2 = {'Android', 'Java', 'Kotlin'}
# # 交集
# print(set1 & set2)     # {'Java'}
# # 并集
# print(set1 | set2)     # {'Python', 'Swift', 'iOS', 'Java', 'Android', 'Kotlin', 'C#'}
