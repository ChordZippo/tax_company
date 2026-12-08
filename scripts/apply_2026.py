"""
更新2026仪表盘HTML的DATA数组
"""
import json, re

with open('/tmp/data_2026_full.json', 'r') as f:
    data_2026 = json.load(f)

# 读取HTML
with open('/Users/datamine/Desktop/个人web/补税公告可视化.html', 'r') as f:
    html = f.read()

# 生成DATA数组JS
data_lines = []
for d in data_2026:
    data_lines.append(
        "    { rank:%s, name:'%s', code:'%s', amount:%s, month:'%s', date:'%s', level:'%s', note:'%s' },"
        % (d['rank'], d['name'], d['code'], d['amount'], d['month'], d['date'], d['level'], d['note'])
    )
data_js = '\n'.join(data_lines).rstrip(',')  # 去掉最后一个逗号

# 找到旧的DATA数组
m = re.search(r'const DATA = \[(.*?)\];', html, re.DOTALL)
if m:
    old_data = m.group(1)
    new_block = 'const DATA = [\n' + data_js + '\n];'
    html = html[:m.start()] + new_block + html[m.end():]

# 更新时间标题和筛选器（加8月）
html = html.replace('<title>2026年1-7月A股上市公司补税公告全景</title>',
                    '<title>2026年1-8月A股上市公司补税公告全景</title>')
html = html.replace('📊 2026年1-7月 A股上市公司补税可视化系统',
                    '📊 2026年1-8月 A股上市公司补税可视化系统')
html = html.replace('<option value="7月">7月</option>',
                    '<option value="7月">7月</option>\n                <option value="8月">8月</option>')
html = html.replace('数据截止 2026年7月14日', '数据截止 2026年8月4日')

with open('/Users/datamine/Desktop/个人web/补税公告可视化.html', 'w') as f:
    f.write(html)

print('✅ 2026仪表盘更新完成')
count = html.count("rank:")
print(f'总条数: {count}')
