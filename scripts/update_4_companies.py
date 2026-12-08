"""
更新4家新公司到2026年仪表盘
"""
import re

# 读取2026仪表盘
with open('/Users/datamine/Desktop/个人web/补税公告可视化.html', 'r') as f:
    html = f.read()

# 新的4家公司数据 (JS对象格式)
new_entries = [
    # 贵绳股份
    "    { rank:86, name:'贵绳股份', code:'600992', amount:2270, month:'7月', date:'7月10日', level:'千万级', note:'补税1921万+滞纳金349万' },",
    # 卓越新能
    "    { rank:87, name:'卓越新能', code:'688196', amount:4837, month:'7月', date:'7月10日', level:'千万级', note:'子公司厦门卓越补税3578万+滞纳金1259万' },",
    # 东贝集团
    "    { rank:88, name:'东贝集团', code:'601956', amount:3580, month:'7月', date:'7月10日', level:'千万级', note:'子公司东贝铸造补税2818万+滞纳金761万' },",
    # 开尔新材
    "    { rank:89, name:'开尔新材', code:'300234', amount:132, month:'7月', date:'7月10日', level:'百万级', note:'补税103万+滞纳金29万' },",
]

# 找到DATA数组结束位置，在最后一个元素前插入
# 找最后一条数据的位置
match = re.search(r"\{ rank:(\d+), name:'([^']+)', code:'([^']+)', amount:(\d+), month:'([^']+)', date:'([^']+)', level:'([^']+)', note:'([^']*)' \}", html)
# 找到最后一个}
last_positions = [m.end() for m in re.finditer(r"\{ rank:\d+, name:'[^']+', code:'[^']+', amount:\d+, month:'[^']+', date:'[^']+', level:'[^']+', note:'[^']*' \}", html)]
if last_positions:
    insert_pos = last_positions[-1]
    # Insert new entries after the last } of the last data item
    insert_text = '\n' + '\n'.join(new_entries)
    html = html[:insert_pos+1] + insert_text + html[insert_pos+1:]

with open('/Users/datamine/Desktop/个人web/补税公告可视化.html', 'w') as f:
    f.write(html)

# 验证
count = html.count("rank:")
print(f"2026仪表盘更新后数据条数: {count}")

# 验证新增
for c in ['贵绳股份','卓越新能','东贝集团','开尔新材']:
    if c in html:
        print(f"  ✅ {c} 已添加")
    else:
        print(f"  ❌ {c} 未添加")
