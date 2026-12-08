"""
更新4家新公司到合并仪表盘（2025+2026）
"""
import re

with open('/Users/datamine/Desktop/个人web/补税公告全景_2025_2026.html', 'r') as f:
    html = f.read()

# 新增4家公司 (合并仪表盘格式: y, name, code, m, date, amount, note)
new_entries = [
    "    { y:'2026', name:'贵绳股份', code:'600992', m:'7', date:'2026.07.10', amount:2270, note:'补税1921万+滞纳金349万' },",
    "    { y:'2026', name:'卓越新能', code:'688196', m:'7', date:'2026.07.10', amount:4837, note:'子公司厦门卓越补税3578万+滞纳金1259万' },",
    "    { y:'2026', name:'东贝集团', code:'601956', m:'7', date:'2026.07.10', amount:3580, note:'子公司东贝铸造补税2818万+滞纳金761万' },",
    "    { y:'2026', name:'开尔新材', code:'300234', m:'7', date:'2026.07.10', amount:132, note:'补税103万+滞纳金29万' },",
]

# 找到最后的data item并插入
matches = list(re.finditer(r"\{ y:'([^']+)', name:'([^']+)', code:'([^']+)', m:'([^']+)', date:'([^']+)', amount:(\d+), note:'([^']*)' \}", html))
if matches:
    last_end = matches[-1].end()
    insert_text = '\n' + '\n'.join(new_entries)
    html = html[:last_end+1] + insert_text + html[last_end+1:]

with open('/Users/datamine/Desktop/个人web/补税公告全景_2025_2026.html', 'w') as f:
    f.write(html)

count = html.count("y:'2026'") + html.count("y:'2025'")
print(f"合并仪表盘更新后总条数: {count}")

for c in ['贵绳股份','卓越新能','东贝集团','开尔新材']:
    if c in html:
        print(f"  ✅ {c} 已添加")
    else:
        print(f"  ❌ {c} 未添加")
