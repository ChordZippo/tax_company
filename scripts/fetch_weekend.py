"""
扫描2026年7月4-5日（周末，确认无公告）
"""
import sys, io, time
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
import akshare as ak

KEYWORDS = ["补税", "补缴税款", "补缴税", "缴纳税款", "补缴企业所得", "税款补缴", "补缴增值"]

for date_str in ["20260704", "20260705", "20260703"]:
    print(f"扫描 {date_str} ...", end=" ")
    try:
        df = ak.stock_notice_report(symbol="全部", date=date_str)
    except Exception as e:
        print(f"错误: {e}")
        continue
    if df is None or df.empty:
        print("无数据")
    else:
        cols = list(df.columns)
        found = 0
        for _, row in df.iterrows():
            title = str(row[cols[2]])
            if any(kw in title for kw in KEYWORDS):
                found += 1
                print(f"\n  ✅ {row[cols[0]]} {row[cols[1]]}: {title[:60]}")
        if found == 0:
            print(f"共{len(df)}条公告，无补税相关")
    time.sleep(1)
