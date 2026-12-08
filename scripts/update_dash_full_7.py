"""
修复：正确更新全景仪表盘ALL_DATA数组（在const ALL_DATA数组末尾追加7条）
"""
import re

HTML = '/Users/datamine/Desktop/个人web/补税公告全景_2025_2026.html'

with open(HTML, encoding='utf-8') as f:
    html = f.read()

# 定位 const ALL_DATA = [ ... ];
start_marker = 'const ALL_DATA = ['
start = html.find(start_marker)
assert start > 0, '找不到 const ALL_DATA'
# 从 start 之后找第一个 '];' 作为数组结束（数据是单行JSON数组）
end_marker = '];'
end = html.find(end_marker, start + len(start_marker))
assert end > 0, '找不到数组结束'

array_body = html[start + len(start_marker):end]  # 不含 [ 和 ];
print('数组长度:', len(array_body))

new_entries = [
    '{"y": "2026", "name": "四川双马", "code": "000935", "amount": 24470, "m": "8", "date": "8.8", "note": "子公司双马科技补所得税1.832亿+滞纳金0.615亿"}',
    '{"y": "2026", "name": "首钢股份", "code": "000959", "amount": 19400, "m": "8", "date": "8.15", "note": "部分子公司补税及滞纳金合计1.94亿"}',
    '{"y": "2026", "name": "朗坤科技", "code": "301305", "amount": 2673, "m": "8", "date": "8.15", "note": "子公司补税2164万+滞纳金509万"}',
    '{"y": "2026", "name": "丰林集团", "code": "601996", "amount": 2700, "m": "8", "date": "8.17", "note": "即征即退增值税缴回约2700万"}',
    '{"y": "2026", "name": "景兴纸业", "code": "002067", "amount": 1618, "m": "8", "date": "8.15", "note": "补增值税1128万+滞纳金490万"}',
    '{"y": "2026", "name": "维宏股份", "code": "300508", "amount": 956, "m": "8", "date": "8.10", "note": "补税638万+滞纳金318万"}',
    '{"y": "2026", "name": "巨力索具", "code": "002342", "amount": 702, "m": "8", "date": "8.11", "note": "补税678万+滞纳金24万"}',
]

# 检查是否已有
if '000935' in array_body:
    print('⚠️ 已存在000935，跳过插入')
else:
    # 去掉末尾可能的逗号/空白，然后加 , 新条目
    body = array_body.rstrip()
    if body.endswith(','):
        body = body[:-1].rstrip()
    new_body = body + ', ' + ', '.join(new_entries)
    html = html[:start + len(start_marker)] + new_body + html[end:]
    print('✅ 已追加7家')

with open(HTML, 'w', encoding='utf-8') as f:
    f.write(html)

cnt = html.count('"y": "2026"')
print(f'2026记录数: {cnt}')
