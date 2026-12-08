"""
搜索301201、300569、300061的补税公告
"""
import sys, io, time
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
import akshare as ak

targets = {'301201': '?', '300569': '?', '300061': '?'}
KEYWORDS = ['补税','补缴税款','补缴税','缴纳税款','税款补缴','补缴增值','税务事项','涉税','补缴企业','税务处理']

# 扫描7月下半月和8月上旬
dates = []
for day in range(20, 32):
    dates.append(f'202607{day:02d}')
for day in range(1, 6):
    dates.append(f'202608{day:02d}')

for ds in dates:
    try:
        df = ak.stock_notice_report(symbol="全部", date=ds)
    except:
        time.sleep(1)
        continue
    if df is None or df.empty:
        time.sleep(1)
        continue
    
    cols = list(df.columns)
    for _, row in df.iterrows():
        code = str(row[cols[0]]).strip()
        if code in targets:
            title = str(row[cols[2]])
            url = str(row[cols[5]])
            dt = str(row[cols[4]])
            # 记录公司名
            targets[code] = str(row[cols[1]])
            if any(kw in title for kw in KEYWORDS):
                print(f'✅ {dt} {code} {row[cols[1]]}: {title[:60]}')
                print(f'   URL: {url}')
    time.sleep(0.8)

print('\n公司确认:')
for c, n in targets.items():
    print(f'  {c}: {n}')
