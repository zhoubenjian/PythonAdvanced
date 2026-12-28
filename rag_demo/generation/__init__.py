"""专题 03 的本地回答、证据引用与拒答逻辑。"""

if __name__ == "__main__":
    import re

    # 直接运行本文件时练习字符串切片，导入问答模块时保持静默。
    text = 'Boston Celtics.'
    start = text.find('Celtics')
    print(start)
    end = text.find('.', start)
    print(end)
    print(text[start:end + 1])  # Celtics.

    print('=' * 66)

    # 没有捕获组时，findall 返回整个匹配，包括方括号。
    pattern1 = r"\[\d+\]"
    matches1 = re.findall(pattern1, "答案[1][2][3]")
    print(matches1)     # ['[1]', '[2]', '[3]']

    # 只有一个捕获组时，findall 只返回组内的数字字符串。
    # ask.py 中的 extract_citation_ids 会再转成整数，用于查询证据表。
    pattern2 = r"\[(\d+)\]"
    matches2 = re.findall(pattern2, "答案[1][2][3]")
    print(matches2)     # ['1', '2', '3']
