"""
搜索600610的补税公告
"""
import sys, io, time
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
import akshare as ak

KEYWORDS = ['补税','补缴税款','补缴税','缴纳税款','税款补缴','补缴增值','税务事项','涉税']

# 查7月所有月份，特别关注7月17日和20日
for month in range(7, 8):
    ds = f"2026{month:02d}01"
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
        if code == '600610':
            title = str(row[cols[2]])
            url = str(row[cols[5]])
            dt = str(row[cols[4]])
            print(f'{dt} {code} {row[cols[1]]}: {title[:60]}')
            if any(kw in title for kw in KEYWORDS):
                print(f'  ✅ 税务相关! {url}')
    time.sleep(1)

# 逐个交易日查
print()
for day in [17, 20, 21]:
    ds = f"202607{day:02d}"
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
        if code == '600610':
            title = str(row[cols[2]])
            url = str(row[cols[5]])
            print(f'{ds} {code} {row[cols[1]]}: {title[:60]}')
            if any(kw in title for kw in KEYWORDS):
                print(f'  ✅ 税务相关! {url}')
    time.sleep(1)
