"""
直接搜索4只股票的补税公告 - 按股票代码查询
"""
import sys, io, time
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
import akshare as ak
import datetime

stocks = {
    '600992': '贵绳股份',
    '688196': '卓越新能', 
    '601956': '东贝集团',
    '300234': '开尔新材',
}

KEYWORDS = ['补税', '补缴税款', '补缴税', '缴纳税款', '补缴企业所得', '税款补缴', '补缴增值', '涉税', '税务']

# 尝试专用接口
for code, name in stocks.items():
    print(f"\n=== {code} {name} ===")
    try:
        df = ak.stock_notice_report(symbol=code, date="20260701")
        if df is not None and not df.empty:
            cols = list(df.columns)
            print(f"  {len(df)}条公告:")
            for _, row in df.iterrows():
                title = str(row[cols[2]])
                print(f"  {row[cols[4]]} - {title[:80]}")
                if any(kw in title for kw in KEYWORDS):
                    print(f"    ✅ 匹配关键词!")
        else:
            print(f"  无公告数据")
    except Exception as e:
        print(f"  错误: {e}")
    time.sleep(1)

# 再按近期日期逐个查看
print(f"\n\n=== 逐个搜索近期 ===")
today = datetime.date(2026, 7, 13)
for days_ago in range(30):
    d = today - datetime.timedelta(days=days_ago)
    if d.weekday() >= 5:
        continue
    ds = d.strftime('%Y%m%d')
    try:
        df = ak.stock_notice_report(symbol="全部", date=ds)
    except:
        continue
    if df is None or df.empty:
        continue
    
    cols = list(df.columns)
    for _, row in df.iterrows():
        rcode = str(row[cols[0]]).strip()
        if rcode in stocks:
            title = str(row[cols[2]])
            print(f"  {ds} {rcode} {row[cols[1]]}: {title[:80]}")
    time.sleep(0.3)

print("\n=== 完成 ===")
