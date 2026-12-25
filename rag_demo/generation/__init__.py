"""专题 03 的本地回答、证据引用与拒答逻辑。"""

if __name__ == "__main__":
    # 直接运行本文件时练习字符串切片，导入问答模块时保持静默。
    text = 'Boston Celtics.'
    start = text.find('Celtics')
    print(start)
    end = text.find('.', start)
    print(end)
    print(text[start:end + 1])  # Celtics.
