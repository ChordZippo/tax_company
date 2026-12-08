"""
Extract data from both dashboards and export CSV for R
"""
import re, json, csv

# === 2026年 ===
with open('/Users/datamine/Desktop/个人web/补税公告可视化.html', 'r') as f:
    html = f.read()

m = re.search(r'const DATA\s*=\s*(\[.*?\])\s*;', html, re.DOTALL)
data_2026 = []
if m:
    raw = m.group(1)
    # Manual parsing of JS array of objects
    # Replace single-quoted key-value pairs 
    items = re.findall(r"\{([^}]+)\}", raw)
    for item in items:
        d = {}
        for kv in re.findall(r"(\w+):\s*'?([^,'}]+)'?", item):
            d[kv[0].strip()] = kv[1].strip().strip("'\"").replace(',', '')
        if 'name' in d:
            data_2026.append(d)

print(f'2026: {len(data_2026)} companies')

# === 2025年 ===
with open('/Users/datamine/Desktop/个人web/补税公告可视化_2025.html', 'r') as f:
    html = f.read()

m = re.search(r'const DATA\s*=\s*(\[.*?\])\s*;', html, re.DOTALL)
data_2025 = []
if m:
    raw = m.group(1)
    items = re.findall(r"\{([^}]+)\}", raw)
    for item in items:
        d = {}
        for kv in re.findall(r"(\w+):\s*'?([^,'}]+)'?", item):
            d[kv[0].strip()] = kv[1].strip().strip("'\"").replace(',', '')
        if 'name' in d:
            data_2025.append(d)

print(f'2025: {len(data_2025)} companies')

# === 导出CSV ===
with open('/Users/datamine/Desktop/个人web/data_for_r_2026.csv', 'w', newline='', encoding='utf-8-sig') as f:
    w = csv.writer(f)
    w.writerow(['rank','name','code','amount','month','date','level','note'])
    for d in data_2026:
        w.writerow([
            d.get('rank',''),
            d.get('name',''),
            d.get('code',''),
            d.get('amount','0'),
            d.get('month',''),
            d.get('date',''),
            d.get('level',''),
            d.get('note','')
        ])

with open('/Users/datamine/Desktop/个人web/data_for_r_2025.csv', 'w', newline='', encoding='utf-8-sig') as f:
    w = csv.writer(f)
    w.writerow(['name','code','month','date','amount','note'])
    for d in data_2025:
        w.writerow([
            d.get('name',''),
            d.get('code',''),
            d.get('m','') or d.get('month',''),
            d.get('date',''),
            d.get('amount','0'),
            d.get('note','')
        ])

# Stats
total_2025 = sum(int(d.get('amount',0)) for d in data_2025)
total_2026 = sum(int(d.get('amount',0)) for d in data_2026)
print(f'2025 total: {total_2025}万元 = {total_2025/10000:.2f}亿元')
print(f'2026 total: {total_2026}万元 = {total_2026/10000:.2f}亿元')

# Monthly distribution
months = ['1月','2月','3月','4月','5月','6月','7月']
print('\n=== 2026各月 ===')
for m in months:
    subset = [d for d in data_2026 if d.get('month','')==m]
    s = sum(int(d.get('amount',0)) for d in subset)
    print(f'{m}: {len(subset)}家, {s}万元')

# 2025 monthly from `m` field or `month` field
print('\n=== 2025各月 ===')
for m in range(1,13):
    m_str = f'{m}月'
    subset = [d for d in data_2025 if d.get('m','')==m_str or d.get('month','')==m_str]
    s = sum(int(d.get('amount',0)) for d in subset)
    print(f'{m}月: {len(subset)}家, {s}万元')

# Level distribution
levels = ['百万级','千万级','亿元级']
print('\n=== 2026金额分级 ===')
for l in levels:
    subset = [d for d in data_2026 if d.get('level','')==l]
    print(f'{l}: {len(subset)}家')

print('\n=== 2025金额分级 ===')
for l in levels:
    subset = [d for d in data_2025 if d.get('level','')==l]
    print(f'{l}: {len(subset)}家')
