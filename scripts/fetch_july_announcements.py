#!/usr/bin/env python3
"""抓取2026年7月1-3日补税公告"""
import sys, io, csv, time, json
from datetime import datetime, timedelta
if sys.stdout.encoding != "utf-8":
    import codecs
    sys.stdout = codecs.getwriter("utf-8")(sys.stdout.buffer, "strict")
import akshare as ak

KEYWORDS = ["补税", "补缴税款", "补缴税", "缴纳税款", "补缴企业所得", "税款补缴", "补缴增值"]

def fetch_day(date_str):
    try:
        df = ak.stock_notice_report(symbol="全部", date=date_str)
    except Exception as e:
        print(f"  [错误] {date_str}: {e}", file=sys.stderr)
        return []
    if df is None or df.empty:
        return []
    results = []
    cols = list(df.columns)
    for _, row in df.iterrows():
        title = str(row[cols[2]])
        if any(kw in title for kw in KEYWORDS):
            results.append({
                "date": str(row[cols[4]]),
                "code": str(row[cols[0]]),
                "name": str(row[cols[1]]),
                "title": title,
                "type": str(row[cols[3]]),
                "url": str(row[cols[5]]),
            })
    return results

all_results = []
seen = set()
current = datetime(2026, 7, 1)
end = datetime(2026, 7, 3)

print(f"扫描 {current.date()} 至 {end.date()}")
while current <= end:
    ds = current.strftime("%Y%m%d")
    if current.weekday() < 5:
        print(f"\n[{ds}] ...", end=" ", file=sys.stderr)
        items = fetch_day(ds)
        for item in items:
            key = (item["code"], item["title"])
            if key not in seen:
                seen.add(key)
                all_results.append(item)
                print(f"\n  ✅ {item['code']} {item['name']}: {item['title']}")
        print(f"→ {len(items)}条", file=sys.stderr)
        time.sleep(2)
    current += timedelta(days=1)

print(f"\n\n共找到 {len(all_results)} 条公告（7月1-3日）")
for r in all_results:
    print(f"  {r['date']} {r['code']} {r['name']}: {r['title']}")

if all_results:
    csv_path = "/Users/datamine/Desktop/个人web/all_tax_announcements_july.csv"
    with open(csv_path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["date","code","name","title","type","url"])
        w.writeheader()
        w.writerows(all_results)
    print(f"\n已保存: {csv_path}")
