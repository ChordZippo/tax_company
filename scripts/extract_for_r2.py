"""
Extract data from both dashboards as proper CSV for R
"""
import re, json, csv

def parse_js_objects(text):
    """Parse JS array of objects with single-quoted keys/values or unquoted keys."""
    # Find all {...} blocks
    objects = []
    depth = 0
    start = -1
    for i, c in enumerate(text):
        if c == '{':
            if depth == 0:
                start = i
            depth += 1
        elif c == '}':
            depth -= 1
            if depth == 0 and start >= 0:
                obj_text = text[start:i+1]
                objects.append(obj_text)
                start = -1
    return objects

def parse_js_object(obj_text):
    """Parse a JS object into dict, handling both JSON and JS shorthand."""
    # Try JSON first
    try:
        return json.loads(obj_text)
    except:
        pass
    
    # Manual parsing for JS objects
    result = {}
    # Remove { }
    inner = obj_text.strip()[1:-1].strip()
    
    # Split by commas but respect nested structures
    parts = []
    depth = 0
    current = []
    in_string = False
    string_char = None
    
    for c in inner:
        if c in ("'", '"') and not in_string:
            in_string = True
            string_char = c
            current.append(c)
        elif c == string_char and in_string:
            in_string = False
            string_char = None
            current.append(c)
        elif c in ('{', '[') and not in_string:
            depth += 1
            current.append(c)
        elif c in ('}', ']') and not in_string:
            depth -= 1
            current.append(c)
        elif c == ',' and depth == 0 and not in_string:
            parts.append(''.join(current).strip())
            current = []
        else:
            current.append(c)
    
    if current:
        parts.append(''.join(current).strip())
    
    for part in parts:
        if ':' not in part:
            continue
        # Split on first :
        colon = part.index(':')
        key = part[:colon].strip().strip("'\"")
        val = part[colon+1:].strip().strip("'\"").strip()
        result[key] = val
    
    return result

# === 2025年 (JSON format) ===
with open('/Users/datamine/Desktop/个人web/补税公告可视化_2025.html', 'r') as f:
    html = f.read()

m = re.search(r'const DATA\s*=\s*(\[.*?\])\s*;', html, re.DOTALL)
data_2025 = []
if m:
    raw = m.group(1)
    for obj_text in parse_js_objects(raw):
        d = parse_js_object(obj_text)
        if d and 'name' in d:
            data_2025.append(d)

print(f'2025: {len(data_2025)} companies')

# === 2026年 (JS shorthand format) ===
with open('/Users/datamine/Desktop/个人web/补税公告可视化.html', 'r') as f:
    html = f.read()

m = re.search(r'const DATA\s*=\s*(\[.*?\])\s*;', html, re.DOTALL)
data_2026 = []
if m:
    raw = m.group(1)
    for obj_text in parse_js_objects(raw):
        d = parse_js_object(obj_text)
        if d and 'name' in d:
            data_2026.append(d)

print(f'2026: {len(data_2026)} companies')

# === Export CSVs ===
def safe_int(v):
    try:
        return int(float(v))
    except:
        return 0

# 2025
with open('/Users/datamine/Desktop/个人web/data_2025_for_R.csv', 'w', newline='', encoding='utf-8-sig') as f:
    w = csv.writer(f)
    w.writerow(['name','code','month','date','amount_wan'])
    for d in data_2025:
        w.writerow([
            d.get('name',''),
            d.get('code',''),
            d.get('m',''),
            d.get('date',''),
            safe_int(d.get('amount',0))
        ])

# 2026
with open('/Users/datamine/Desktop/个人web/data_2026_for_R.csv', 'w', newline='', encoding='utf-8-sig') as f:
    w = csv.writer(f)
    w.writerow(['name','code','month','date','amount_wan','level'])
    for d in data_2026:
        w.writerow([
            d.get('name',''),
            d.get('code',''),
            d.get('month',''),
            d.get('date',''),
            safe_int(d.get('amount',0)),
            d.get('level','')
        ])

# === Stats ===
total_2025 = sum(safe_int(d.get('amount',0)) for d in data_2025)
total_2026 = sum(safe_int(d.get('amount',0)) for d in data_2026)
print(f'\n2025 total: {total_2025}万元 = {total_2025/10000:.2f}亿元')
print(f'2026 total: {total_2026}万元 = {total_2026/10000:.2f}亿元')

# Monthly (2025)
print('\n=== 2025各月 ===')
for m in range(1,13):
    m_str = f'{m}月'
    subset = [d for d in data_2025 if d.get('m','') == m_str]
    s = sum(safe_int(d.get('amount',0)) for d in subset)
    print(f'{m}月: {len(subset)}家, {s}万元')

# Monthly (2026)
print('\n=== 2026各月 ===')
for m in ['1月','2月','3月','4月','5月','6月','7月']:
    subset = [d for d in data_2026 if d.get('month','') == m]
    s = sum(safe_int(d.get('amount',0)) for d in subset)
    print(f'{m}: {len(subset)}家, {s}万元')

# Level distribution
print('\n=== 2026金额分级 ===')
for l in ['百万级','千万级','亿元级']:
    subset = [d for d in data_2026 if d.get('level','') == l]
    s = sum(safe_int(d.get('amount',0)) for d in subset)
    print(f'{l}: {len(subset)}家, 合计{s}万元')

# 2025 level by amount
print('\n=== 2025金额分级 ===')
levels_2025 = {'百万级': 0, '千万级': 0, '亿元级': 0}
for d in data_2025:
    amt = safe_int(d.get('amount',0))
    if amt >= 10000:
        levels_2025['亿元级'] += 1
    elif amt >= 1000:
        levels_2025['千万级'] += 1
    else:
        levels_2025['百万级'] += 1
for l, c in levels_2025.items():
    subset = [d for d in data_2025 if (l=='亿元级' and safe_int(d.get('amount',0))>=10000) or (l=='千万级' and 1000<=safe_int(d.get('amount',0))<10000) or (l=='百万级' and safe_int(d.get('amount',0))<1000)]
    s = sum(safe_int(d.get('amount',0)) for d in subset)
    print(f'{l}: {c}家, 合计{s}万元')

# Top 10 each year
print('\n=== 2025 Top10 ===')
data_2025_sorted = sorted(data_2025, key=lambda d: -safe_int(d.get('amount',0)))
for i, d in enumerate(data_2025_sorted[:10], 1):
    print(f'{i}. {d["name"]} ({d["code"]}): {safe_int(d["amount"])}万元')

print('\n=== 2026 Top10 ===')
data_2026_sorted = sorted(data_2026, key=lambda d: -safe_int(d.get('amount',0)))
for i, d in enumerate(data_2026_sorted[:10], 1):
    print(f'{i}. {d["name"]} ({d["code"]}): {safe_int(d["amount"])}万元')
