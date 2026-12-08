#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
批量抓取2025年1-12月所有A股上市公司补税公告
"""

import sys
import io
import json
import csv
import time
from datetime import datetime, timedelta

if sys.stdout.encoding != "utf-8":
    import codecs
    sys.stdout = codecs.getwriter("utf-8")(sys.stdout.buffer, "strict")

import akshare as ak
import pandas as pd

KEYWORDS = ["补税", "补缴税款", "补缴税", "缴纳税款", "补缴企业所得", "税款补缴", "补缴增值"]

def is_trading_day(date_str):
    dt = datetime.strptime(date_str, "%Y%m%d")
    return dt.weekday() < 5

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
    title_col = cols[2]
    code_col = cols[0]
    name_col = cols[1]
    type_col = cols[3]
    url_col = cols[5]
    for _, row in df.iterrows():
        title = str(row[title_col])
        if any(kw in title for kw in KEYWORDS):
            results.append({
                "date": str(row[cols[4]]),
                "code": str(row[code_col]),
                "name": str(row[name_col]),
                "title": title,
                "type": str(row[type_col]),
                "url": str(row[url_col]),
            })
    return results

def main():
    start_date = datetime(2025, 1, 1)
    end_date = datetime(2025, 12, 31)
    
    all_results = []
    seen = set()
    current = start_date
    total_days = 0
    trading_days = 0
    
    print(f"开始扫描: {start_date.strftime('%Y-%m-%d')} 至 {end_date.strftime('%Y-%m-%d')}")
    print("=" * 60)
    
    while current <= end_date:
        date_str = current.strftime("%Y%m%d")
        total_days += 1
        if not is_trading_day(date_str):
            current += timedelta(days=1)
            continue
        trading_days += 1
        print(f"[{trading_days}] {date_str} ...", end=" ", file=sys.stderr)
        sys.stderr.flush()
        items = fetch_day(date_str)
        for item in items:
            key = (item["code"], item["title"])
            if key not in seen:
                seen.add(key)
                all_results.append(item)
                print(f"\n  ✅ {item['code']} {item['name']}: {item['title']}")
        print(f"→ 本日{len(items)}条", file=sys.stderr)
        time.sleep(2)
        current += timedelta(days=1)
    
    print("\n" + "=" * 60)
    print(f"扫描完成: {total_days}天, {trading_days}个交易日")
    print(f"找到 {len(all_results)} 条补税相关公告")
    print("=" * 60)
    
    all_results.sort(key=lambda x: x["date"])
    for i, r in enumerate(all_results, 1):
        print(f"{i:3d}. [{r['date']}] {r['code']} {r['name']}: {r['title']}")
    
    csv_path = "/Users/datamine/Desktop/个人web/all_tax_announcements_2025.csv"
    with open(csv_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["date", "code", "name", "title", "type", "url"])
        writer.writeheader()
        writer.writerows(all_results)
    print(f"\nCSV已保存: {csv_path}")

if __name__ == "__main__":
    main()
