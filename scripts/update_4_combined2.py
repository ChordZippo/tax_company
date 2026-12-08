"""
更新4家新公司到合并仪表盘（JSON格式）
"""
with open('/Users/datamine/Desktop/个人web/补税公告全景_2025_2026.html', 'r') as f:
    html = f.read()

# 在 ] 前插入新数据
new_data = """{"y": "2026", "name": "贵绳股份", "code": "600992", "amount": 2270, "m": "7", "date": "7.10", "note": "补税1921万+滞纳金349万"},
  {"y": "2026", "name": "卓越新能", "code": "688196", "amount": 4837, "m": "7", "date": "7.10", "note": "子公司厦门卓越补税3578万+滞纳金1259万"},
  {"y": "2026", "name": "东贝集团", "code": "601956", "amount": 3580, "m": "7", "date": "7.10", "note": "子公司东贝铸造补税2818万+滞纳金761万"},
  {"y": "2026", "name": "开尔新材", "code": "300234", "amount": 132, "m": "7", "date": "7.10", "note": "补税103万+滞纳金29万"}"""

# 找到 ]; 在 ALL_DATA 数组结尾
insert_pos = html.rfind("}];")  # last data item followed by ];
if insert_pos > 0:
    # insert after the closing } of last item
    # Find the last } before ];
    last_close = html.rfind("}", insert_pos - 200, insert_pos)
    if last_close > 0:
        insert_point = last_close + 1
        html = html[:insert_point] + ",\n  " + new_data + "\n" + html[insert_point:]

with open('/Users/datamine/Desktop/个人web/补税公告全景_2025_2026.html', 'w') as f:
    f.write(html)

# Verify
counts_2026 = html.count('"y": "2026"')
counts_2025 = html.count('"y": "2025"')
print(f"合并仪表盘: 2025={counts_2025}家, 2026={counts_2026}家")
for c in ['贵绳股份','卓越新能','东贝集团','开尔新材']:
    print(f"  {'✅' if c in html else '❌'} {c}")
