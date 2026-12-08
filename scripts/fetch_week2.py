"""
聚焦扫描7月7日-13日 每一条公告，查找目标公司
"""
import sys, io, time, datetime
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
import akshare as ak

stocks = {'600992':'贵绳股份','688196':'卓越新能','601956':'东贝集团','300234':'开尔新材'}

start = datetime.date(2026, 7, 7)
end = datetime.date(2026, 7, 13)
d = start
while d <= end:
    if d.weekday() >= 5:
        d += datetime.timedelta(days=1)
        continue
    ds = d.strftime('%Y%m%d')
    print(f"\n=== {ds} ({d.strftime('%A')}) ===")
    try:
        df = ak.stock_notice_report(symbol="全部", date=ds)
    except Exception as e:
        print(f"  获取失败: {e}")
        d += datetime.timedelta(days=1)
        continue
    if df is None or df.empty:
        print(f"  无数据")
        d += datetime.timedelta(days=1)
        continue
    
    cols = list(df.columns)
    for _, row in df.iterrows():
        rcode = str(row[cols[0]]).strip()
        rname = str(row[cols[1]]).strip()
        title = str(row[cols[2]])
        for sc, sn in stocks.items():
            if sc == rcode or sn in rname:
                is_tax = any(kw in title for kw in ['税','税务','补缴','滞纳'])
                label = '✅' if is_tax else '📄'
                print(f"  {label} {rcode} {rname}: {title[:70]}")
                if is_tax:
                    print(f"    URL: {row[cols[5]]}")
    
    time.sleep(1)
    d += datetime.timedelta(days=1)

print("\n\n=== 完成 ===")
