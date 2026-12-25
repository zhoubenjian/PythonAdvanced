"""专题 03 预留给回答生成、证据引用与拒答逻辑。"""
text = 'Boston Celtics.'
start = text.find('Celtics')
print(start)
end = text.find('.', start)
print(end)
# 获取完整匹配词+.
print(text[start:end + 1])      # Celtics.



