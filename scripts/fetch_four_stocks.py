"""
搜索指定4只股票的补税公告
"""
import sys, io, time
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
import akshare as ak

stocks = [
    ('600992', '贵绳股份'),
    ('688196', '卓越新能'),
    ('601956', '东贝集团'),
    ('300234', '开尔新材'),
]

KEYWORDS = ['补税', '补缴税款', '补缴税', '缴纳税款', '补缴企业所得', '税款补缴', '补缴增值']

# 扫描7月份公告
for month in range(7, 8):
    date_str = f"2026{month:02d}01"
    print(f"\n=== 扫描 {date_str} ===")
    try:
        df = ak.stock_notice_report(symbol="全部", date=date_str)
    except Exception as e:
        print(f"  错误: {e}")
        continue
    if df is None or df.empty:
        print("  无数据")
        continue
    
    cols = list(df.columns)
    title_col = cols[2]
    code_col = cols[0]
    name_col = cols[1]
    url_col = cols[5]
    date_col = cols[4]
    
    codes_in_month = set()
    for _, row in df.iterrows():
        code = str(row[code_col]).strip()
        for target_code, target_name in stocks:
            if code == target_code:
                title = str(row[title_col])
                if any(kw in title for kw in KEYWORDS):
                    url = str(row[url_col])
                    print(f"  ✅ {row[date_col]} {code} {row[name_col]}: {title[:80]}")
                    print(f"     URL: {url}")
                    codes_in_month.add(code)
    
    for sc, sn in stocks:
        if sc not in codes_in_month:
            print(f"  ❌ {sc} {sn}: 本日无公告")
    
    time.sleep(1)

# 也扫一下6月
for month in [6]:
    date_str = f"2026{month:02d}01"
    print(f"\n=== 扫描 {date_str} ===")
    try:
        df = ak.stock_notice_report(symbol="全部", date=date_str)
    except Exception as e:
        print(f"  错误: {e}")
        continue
    if df is None or df.empty:
        print("  无数据")
        continue
    
    cols = list(df.columns)
    codes_in_month = set()
    for _, row in df.iterrows():
        code = str(row[cols[0]]).strip()
        for target_code, target_name in stocks:
            if code == target_code:
                title = str(row[cols[2]])
                if any(kw in title for kw in KEYWORDS):
                    print(f"  ✅ {row[cols[4]]} {code} {row[cols[1]]}: {title[:80]}")
                    print(f"     URL: {row[cols[5]]}")
                    codes_in_month.add(code)
    
    for sc, sn in stocks:
        if sc not in codes_in_month:
            print(f"  ❌ {sc} {sn}: 本日无公告")
    
    time.sleep(1)

# 再扫一下之前每天...
print("\n\n=== 逐个日期检查 ===")
import datetime
start = datetime.date(2026, 6, 15)
end = datetime.date(2026, 7, 10)
d = start
while d <= end:
    if d.weekday() < 5:  # weekday
        ds = d.strftime('%Y%m%d')
        try:
            df = ak.stock_notice_report(symbol="全部", date=ds)
        except:
            d += datetime.timedelta(days=1)
            continue
        if df is not None and not df.empty:
            cols = list(df.columns)
            for _, row in df.iterrows():
                code = str(row[cols[0]]).strip()
                for target_code, target_name in stocks:
                    if code == target_code:
                        title = str(row[cols[2]])
                        if any(kw in title for kw in KEYWORDS):
                            print(f"  ✅ {ds} {code} {row[cols[1]]}: {title[:80]}")
        time.sleep(0.5)
    d += datetime.timedelta(days=1)

print("\n=== 扫描完成 ===")
