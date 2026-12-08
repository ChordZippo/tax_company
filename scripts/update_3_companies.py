"""
统一补充002614、600703、603919三家公告
"""
import json, re

# 从2026仪表盘提取现有数据
with open('/Users/datamine/Desktop/个人web/补税公告可视化.html', 'r') as f:
    html = f.read()

data_2026 = []
for mm in re.finditer(r"\{([^}]+)\}", html):
    item = mm.group(1)
    d = {}
    for kv in re.findall(r"(\w+):\s*'?([^,'}]+)'?", item):
        d[kv[0].strip()] = kv[1].strip().strip("'\"").replace(',', '')
    if 'name' in d and 'amount' in d:
        data_2026.append(d)

# 检查并移除旧的奥佳华（4月记录），用新的进展信息替换
data_2026 = [d for d in data_2026 if not (d.get('code') == '002614' and d.get('month') == '4月')]

# 新增3家
new_entries = [
    {'name': '三安光电', 'code': '600703', 'amount': 8641, 'month': '8月', 'date': '8月1日',
     'level': '千万级', 'note': '子公司泉州三安半导体补税8641万，已缴5474万'},
    {'name': '金徽酒', 'code': '603919', 'amount': 8382, 'month': '8月', 'date': '8月1日',
     'level': '千万级', 'note': '消费税+增值税+所得税6985万+滞纳金1397万，减少净利7500万'},
    {'name': '奥佳华', 'code': '002614', 'amount': 1782, 'month': '8月', 'date': '8月3日',
     'level': '千万级', 'note': '德国子公司MEDISANA补缴2019-2021税款228.84万欧元≈1782万'},
]
data_2026.extend(new_entries)

# 按金额排序并重新编号
data_2026.sort(key=lambda x: -int(x.get('amount', 0)))
for i, d in enumerate(data_2026, 1):
    d['rank'] = str(i)

# 生成新HTML的DATA部分
print(f'2026仪表盘共 {len(data_2026)} 条')

# 保存中间数据供后面使用
with open('/tmp/data_2026_full.json', 'w') as f:
    json.dump(data_2026, f, ensure_ascii=False)

# 打印新增3家确认
for d in new_entries:
    print(f"✅ {d['code']} {d['name']}: {d['amount']}万 ({d['month']})")
