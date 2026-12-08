"""
搜索002614、600703、603919的补税公告
"""
import sys, io, time
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
import akshare as ak

targets = {'002614': '奥佳华', '600703': '三安光电', '603919': '金徽酒'}
KEYWORDS = ['补税','补缴税款','补缴税','缴纳税款','税款补缴','补缴增值','税务事项','涉税','补缴企业','税务处理']

# 扫描7月下旬和8月
dates = []
for day in range(21, 32):
    dates.append(f'202607{day:02d}')
for day in range(1, 5):
    dates.append(f'202608{day:02d}')

for ds in dates:
    if ds.endswith('07') and ds[-2:] == '27':
        pass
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
            if any(kw in title for kw in KEYWORDS):
                print(f'✅ {dt} {code} {row[cols[1]]}: {title[:60]}')
                print(f'   URL: {url}')
    time.sleep(0.8)

print('\n扫描完成')
