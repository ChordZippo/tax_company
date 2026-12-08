"""对比仪表盘中的公司与已下载PDF"""
import re, os

# 从2026仪表盘提取所有code
with open('/Users/datamine/Desktop/个人web/补税公告可视化.html', 'r') as f:
    html = f.read()

codes_in_dash = set()
for m in re.finditer(r"code:'(\d+)'", html):
    codes_in_dash.add(m.group(1))
print(f'2026仪表盘公司数: {len(codes_in_dash)}')

# 已下载的PDF codes
pdf_codes = set()
for fname in os.listdir('/Users/datamine/Desktop/个人web/补税公告PDF'):
    m = re.search(r'(\d{6})', fname)
    if m:
        pdf_codes.add(m.group(1))
print(f'2026已下载PDF数: {len(pdf_codes)}')

missing = codes_in_dash - pdf_codes
if missing:
    print(f'\n❌ 2026缺PDF的公司 ({len(missing)}家):')
    for code in sorted(missing):
        # find name
        m = re.search(r"code:'" + code + r"',\s*name:'([^']+)'", html)
        name = m.group(1) if m else '?'
        print(f'  {code} {name}')
else:
    print('✅ 2026 PDF全部下载完整')

print()

# 2025
with open('/Users/datamine/Desktop/个人web/补税公告可视化_2025.html', 'r') as f:
    html = f.read()

codes_2025 = set()
for m in re.finditer(r'"code":\s*"(\d+)"', html):
    codes_2025.add(m.group(1))
print(f'2025仪表盘公司数: {len(codes_2025)}')

pdf_2025_codes = set()
for fname in os.listdir('/Users/datamine/Desktop/个人web/补税公告PDF_2025'):
    m = re.search(r'(\d{6})', fname)
    if m:
        pdf_2025_codes.add(m.group(1))
print(f'2025已下载PDF数: {len(pdf_2025_codes)}')

missing_2025 = codes_2025 - pdf_2025_codes
if missing_2025:
    print(f'\n❌ 2025缺PDF的公司 ({len(missing_2025)}家):')
    for code in sorted(missing_2025):
        m = re.search(r'"code":\s*"(\d+)"[^}]*"name":\s*"([^"]+)"', html)
        name = '?'
        for mm in re.finditer(r'"code":\s*"(\d+)"[^}]*"name":\s*"([^"]+)"', html):
            if mm.group(1) == code:
                name = mm.group(2)
                break
        print(f'  {code} {name}')
else:
    print('✅ 2025 PDF全部下载完整')

# 也检查2025的CSV是否有多余记录
print()
print('=== 2025 CSV vs PDF ===')
with open('/Users/datamine/Desktop/个人web/all_tax_announcements_2025.csv', 'r') as f:
    lines = f.readlines()
csv_codes_2025 = set()
for line in lines[1:]:
    parts = line.strip().split(',')
    if len(parts) >= 2:
        csv_codes_2025.add(parts[1])
extra_in_csv = csv_codes_2025 - pdf_2025_codes
if extra_in_csv:
    print(f'CSV有但PDF未下载: {extra_in_csv}')
