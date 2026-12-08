"""
重建组合仪表盘：2025数据 + 更新后的2026数据
"""
import json, re

# 读取2025数据
with open('/Users/datamine/Desktop/个人web/补税公告可视化_2025.html', 'r') as f:
    h2025 = f.read()
m = re.search(r'const DATA = (\[.*?\])\s*;', h2025, re.DOTALL)
data_2025 = json.loads(m.group(1)) if m else []

# 读取更新后的2026数据
with open('/tmp/data_2026_full.json', 'r') as f:
    data_2026 = json.load(f)

# 转成统一格式
all_data = []
for d in data_2025:
    all_data.append({
        'y': '2025', 'name': d['name'], 'code': d['code'], 'amount': d['amount'],
        'm': d.get('m','').replace('月',''),
        'date': d.get('date','').replace('年','.').replace('月','.').replace('日','')
    })

for d in data_2026:
    m_str = d.get('month','').replace('月','')
    date_str = d.get('date','')
    if '月' in date_str:
        parts = date_str.replace('日','').split('月')
        if len(parts)==2 and parts[0].isdigit() and parts[1].isdigit():
            date_str = parts[0]+'.'+parts[1]
    all_data.append({
        'y': '2026', 'name': d['name'], 'code': d['code'], 'amount': int(d.get('amount',0)),
        'm': m_str, 'date': date_str, 'note': d.get('note','')
    })

with open('/tmp/all_data_clean.json', 'w') as f:
    json.dump(all_data, f, ensure_ascii=False)

# 更新组合仪表盘HTML
with open('/Users/datamine/Desktop/个人web/补税公告全景_2025_2026.html', 'r') as f:
    html = f.read()

js_data = json.dumps(all_data, ensure_ascii=False)
start = html.find('let ALL_DATA = []')
end = html.find('applyFilter();', start) + len('applyFilter();')

new = f"""let ALL_DATA = [];
let filtered = [];
let charts = {{}};
let sortField = 'amount';
let sortDir = 'desc';
let currentYear = 'all';

ALL_DATA = {js_data};
ALL_DATA.forEach(d => d._amount = d.amount || 0);
applyFilter();"""

html = html[:start] + new + html[end:]

# 更新标题为1-8月
html = html.replace('2026年1-7月', '2026年1-8月')

with open('/Users/datamine/Desktop/个人web/补税公告全景_2025_2026.html', 'w') as f:
    f.write(html)

print(f'✅ 组合仪表盘更新完成')
print(f'总条目: {len(all_data)} (2025:{len(data_2025)}, 2026:{len(data_2026)})')
print(f'2026年新增3家: 三安光电、金徽酒、奥佳华(进展更新)')
