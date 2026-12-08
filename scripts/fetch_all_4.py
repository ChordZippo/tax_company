"""
全局搜索4只股票的补税/税务类公告 - 遍历所有有数据的月份
"""
import sys, io, time, datetime
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
import akshare as ak

stocks = ['600992', '688196', '601956', '300234']
stock_names = {'600992':'贵绳股份', '688196':'卓越新能', '601956':'东贝集团', '300234':'开尔新材'}
found = {s:[] for s in stocks}

# 扫描2026年1-7月
for month in range(1, 8):
    date_str = f"2026{month:02d}01"
    print(f"扫描 {date_str} ...")
    try:
        df = ak.stock_notice_report(symbol="全部", date=date_str)
    except:
        continue
    if df is None or df.empty:
        continue
    
    cols = list(df.columns)
    for _, row in df.iterrows():
        code = str(row[cols[0]]).strip()
        if code in stocks:
            title = str(row[cols[2]])
            found[code].append({
                'date': str(row[cols[4]]),
                'title': title,
                'type': str(row[cols[3]]),
                'url': str(row[cols[5]])
            })
    time.sleep(1)

# 输出结果
print("\n\n=== 搜索结果 ===")
for code, items in found.items():
    print(f"\n{code} {stock_names[code]}: {len(items)}条公告")
    for item in items:
        tax_keywords = ['税','税务','补缴','滞纳']
        is_tax = any(kw in item['title'] for kw in tax_keywords)
        print(f"  {item['date']} | {item['title'][:70]} {'✅ 税务相关' if is_tax else ''}")
        print(f"    URL: {item['url']}")
