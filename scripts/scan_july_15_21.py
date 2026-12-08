"""
扫描7月15日-21日是否有新的补税公告
"""
import sys, io, time, datetime
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
import akshare as ak

# 已有的公司code（用于去重）
existing_codes = set()
with open('/Users/datamine/Desktop/个人web/补税公告可视化.html', 'r') as f:
    html = f.read()
import re
for m in re.finditer(r"code:'(\d+)'", html):
    existing_codes.add(m.group(1))

print(f'已有公司数: {len(existing_codes)}')

KEYWORDS = ['补税','补缴税款','补缴税','缴纳税款','税款补缴','补缴增值','税务事项','涉税','补缴企业']
found = []

# 扫描15-21日
start = datetime.date(2026, 7, 15)
end = datetime.date(2026, 7, 21)
d = start
while d <= end:
    if d.weekday() >= 5:
        d += datetime.timedelta(days=1)
        continue
    ds = d.strftime('%Y%m%d')
    print(f'\n{d} ({ds}): ', end='', flush=True)
    try:
        df = ak.stock_notice_report(symbol="全部", date=ds)
    except Exception as e:
        print(f'err: {e}')
        d += datetime.timedelta(days=1)
        continue
    
    if df is None or df.empty:
        print('无数据')
        d += datetime.timedelta(days=1)
        continue
    
    cols = list(df.columns)
    found_today = []
    for _, row in df.iterrows():
        code = str(row[cols[0]]).strip()
        title = str(row[cols[2]])
        url = str(row[cols[5]])
        if any(kw in title for kw in KEYWORDS):
            is_new = code not in existing_codes
            found_today.append((code, str(row[cols[1]]), title, url, is_new))
    
    if found_today:
        print(f'{len(found_today)}条')
        for code, name, title, url, is_new in found_today:
            tag = '🆕' if is_new else '🔁'
            print(f'  {tag} {code} {name}: {title[:50]}')
            if is_new:
                found.append((code, name, title, url, ds))
    else:
        print('无匹配')
    
    time.sleep(1.5)
    d += datetime.timedelta(days=1)

if found:
    print(f'\n\n=== 发现 {len(found)} 家新公司 ===')
    for code, name, title, url, ds in found:
        print(f'  🆕 {code} {name} ({ds}): {title[:60]}')
        print(f'     {url}')
else:
    print('\n\n✅ 未发现新的补税公告')
