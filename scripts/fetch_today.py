"""
扫描2026年7月6日补税公告
"""
import sys, io, csv, time
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

import akshare as ak

KEYWORDS = ["补税", "补缴税款", "补缴税", "缴纳税款", "补缴企业所得", "税款补缴", "补缴增值"]

dates = ["20260706"]  # 今日（周一）

for date_str in dates:
    print(f"扫描 {date_str} ...")
    try:
        df = ak.stock_notice_report(symbol="全部", date=date_str)
    except Exception as e:
        print(f"  错误: {e}")
        continue
    
    if df is None or df.empty:
        print(f"  无数据")
        continue
    
    cols = list(df.columns)
    title_col = cols[2]
    code_col = cols[0]
    name_col = cols[1]
    url_col = cols[5]
    
    found = []
    for _, row in df.iterrows():
        title = str(row[title_col])
        if any(kw in title for kw in KEYWORDS):
            found.append({
                "code": str(row[code_col]),
                "name": str(row[name_col]),
                "title": title,
                "url": str(row[url_col]),
            })
            print(f"  ✅ {row[code_col]} {row[name_col]}: {title[:60]}")
    
    if not found:
        print(f"  未发现补税公告")
    
    time.sleep(1)
