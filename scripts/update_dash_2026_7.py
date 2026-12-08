"""
更新2026仪表盘(补税公告可视化.html)的DATA数组：添加7家并按金额重新排序编号
"""
import json, re

HTML = '/Users/datamine/Desktop/个人web/补税公告可视化.html'

with open(HTML, encoding='utf-8') as f:
    html = f.read()

# 提取现有DATA数组
m = re.search(r'const DATA = \[(.*?)\n\];', html, re.DOTALL)
raw = m.group(1)

records = []
for line in raw.split('\n'):
    line = line.strip().rstrip(',')
    if not line.startswith('{'):
        continue
    d = {}
    for kv in re.findall(r"(\w+):\s*'?([^,'}]+)'?", line):
        key, val = kv[0].strip(), kv[1].strip().strip("'\"")
        if key == 'amount':
            val = int(val)
        d[key] = val
    records.append(d)

print('现有:', len(records))

new_entries = [
    {'name': '四川双马', 'code': '000935', 'amount': 24470, 'month': '8月', 'date': '8月8日',
     'level': '亿元级', 'note': '子公司双马科技补所得税1.832亿+滞纳金0.615亿，上半年预亏2200-3200万'},
    {'name': '首钢股份', 'code': '000959', 'amount': 19400, 'month': '8月', 'date': '8月15日',
     'level': '亿元级', 'note': '部分子公司补税及滞纳金合计1.94亿'},
    {'name': '朗坤科技', 'code': '301305', 'amount': 2673, 'month': '8月', 'date': '8月15日',
     'level': '千万级', 'note': '子公司补税2164万+滞纳金509万'},
    {'name': '丰林集团', 'code': '601996', 'amount': 2700, 'month': '8月', 'date': '8月17日',
     'level': '千万级', 'note': '即征即退增值税缴回约2700万，与税务机关存在政策理解差异'},
    {'name': '景兴纸业', 'code': '002067', 'amount': 1618, 'month': '8月', 'date': '8月15日',
     'level': '千万级', 'note': '补增值税1128万+滞纳金490万'},
    {'name': '维宏股份', 'code': '300508', 'amount': 956, 'month': '8月', 'date': '8月10日',
     'level': '百万级', 'note': '补税638万+滞纳金318万，占净利润10.89%'},
    {'name': '巨力索具', 'code': '002342', 'amount': 702, 'month': '8月', 'date': '8月11日',
     'level': '百万级', 'note': '补税678万+滞纳金24万'},
]

existing_codes = {r['code'] for r in records}
for e in new_entries:
    if e['code'] not in existing_codes:
        records.append(e)
        print(f"新增 {e['code']} {e['name']}")

# 按金额降序重新编号
records.sort(key=lambda x: -x['amount'])
for i, r in enumerate(records, 1):
    r['rank'] = str(i)

# 生成新DATA
lines = []
for r in records:
    lines.append(
        "    { rank:%s, name:'%s', code:'%s', amount:%s, month:'%s', date:'%s', level:'%s', note:'%s' },"
        % (r['rank'], r['name'], r['code'], r['amount'], r['month'], r['date'], r['level'], r['note'])
    )
data_js = '\n'.join(lines).rstrip(',')

new_block = 'const DATA = [\n' + data_js + '\n];'
html = html[:m.start()] + new_block + html[m.end():]

# 更新汇总文案: 98家 -> 105家, 金额, 截止日期
html = html.replace('数据截止 2026年8月4日', '数据截止 2026年8月17日')
# 更新任何写死的家数/金额（谨慎处理，避免破坏）
html = html.replace('98家公司', '105家公司')
html = html.replace('98家', '105家')

with open(HTML, 'w', encoding='utf-8') as f:
    f.write(html)

print(f'✅ 2026仪表盘更新完成, 总条数: {len(records)}')
total = sum(r['amount'] for r in records)
print(f'总额: {total}万 = {total/10000:.2f}亿')
