"""
搜索600010和688095的补税公告详情
"""
import sys, io, time
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
import akshare as ak

codes = {
    '600010': '包钢股份',
    '688095': '福昕软件',
}

for code, name in codes.items():
    print(f'\n=== {code} {name} ===')
    # 逐个日期查找
    for month in range(1, 8):
        ds = f"2026{month:02d}01"
        try:
            df = ak.stock_notice_report(symbol="全部", date=ds)
            if df is not None and not df.empty:
                cols = list(df.columns)
                for _, row in df.iterrows():
                    rcode = str(row[cols[0]]).strip()
                    if rcode == code:
                        title = str(row[cols[2]])
                        url = str(row[cols[5]])
                        notice_date = str(row[cols[4]])
                        if any(kw in title for kw in ['补税','补缴税款','补缴税','缴纳税款','税款补缴','补缴增值','税务事项','补缴所得']):
                            print(f'  ✅ {notice_date}: {title[:60]}')
                            print(f'     URL: {url}')
        except:
            pass
        time.sleep(0.5)

print('\n=== 逐日扫描7月 ===')
for day in [7, 8, 9, 10, 13, 14]:
    ds = f"202607{day:02d}"
    try:
        df = ak.stock_notice_report(symbol="全部", date=ds)
        if df is not None and not df.empty:
            cols = list(df.columns)
            for _, row in df.iterrows():
                rcode = str(row[cols[0]]).strip()
                if rcode in codes:
                    title = str(row[cols[2]])
                    url = str(row[cols[5]])
                    notice_date = str(row[cols[4]])
                    if any(kw in title for kw in ['补税','补缴税款','补缴税','缴纳税款','税款补缴','补缴增值','税务事项','涉税']):
                        print(f'  ✅ {notice_date} {rcode} {codes[rcode]}: {title[:60]}')
                        print(f'     URL: {url}')
    except:
        pass
    time.sleep(1)
