#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
批量抓取2026年1-6月所有A股上市公司补税公告
遍历每个交易日，从东方财富拉取全部公告，按关键词过滤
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

# 补税相关关键词
KEYWORDS = ["补税", "补缴税款", "补缴税", "缴纳税款", "补缴企业所得", "税款补缴", "补缴增值"]

def is_trading_day(date_str):
    """简单判断是否可能为交易日（跳过周末）"""
    dt = datetime.strptime(date_str, "%Y%m%d")
    return dt.weekday() < 5  # 周一至周五

def fetch_day(date_str):
    """获取某一天的全部公告，返回补税相关条目"""
    try:
        df = ak.stock_notice_report(symbol="全部", date=date_str)
    except Exception as e:
        print(f"  [错误] {date_str}: {e}", file=sys.stderr)
        return []
    
    if df is None or df.empty:
        return []
    
    results = []
    cols = list(df.columns)
    # 列: [code, name, title, type, date, url]
    title_col = cols[2]  # 标题列
    code_col = cols[0]
    name_col = cols[1]
    type_col = cols[3]
    url_col = cols[5]
    
    for _, row in df.iterrows():
        title = str(row[title_col])
        # 检查标题是否包含关键词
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
    start_date = datetime(2026, 1, 1)
    end_date = datetime(2026, 6, 29)
    
    all_results = []
    seen = set()  # 去重
    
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
            # 用 (code, title) 去重
            key = (item["code"], item["title"])
            if key not in seen:
                seen.add(key)
                all_results.append(item)
                print(f"\n  ✅ {item['code']} {item['name']}: {item['title']}")
        
        print(f"→ 本日{len(items)}条", file=sys.stderr)
        
        # 间隔，避免被限流
        time.sleep(2)
        current += timedelta(days=1)
    
    # 输出结果
    print("\n" + "=" * 60)
    print(f"扫描完成: {total_days}天, {trading_days}个交易日")
    print(f"找到 {len(all_results)} 条补税相关公告")
    print("=" * 60)
    
    # 按日期排序
    all_results.sort(key=lambda x: x["date"])
    
    # 打印汇总
    for i, r in enumerate(all_results, 1):
        print(f"{i:3d}. [{r['date']}] {r['code']} {r['name']}: {r['title']}")
    
    # 保存CSV
    csv_path = "/Users/datamine/Desktop/个人web/all_tax_announcements.csv"
    with open(csv_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["date", "code", "name", "title", "type", "url"])
        writer.writeheader()
        writer.writerows(all_results)
    print(f"\nCSV已保存: {csv_path}")
    
    # 按公司汇总
    company_totals = {}
    for r in all_results:
        c = r["code"]
        if c not in company_totals:
            company_totals[c] = {"name": r["name"], "count": 0, "dates": []}
        company_totals[c]["count"] += 1
        company_totals[c]["dates"].append(r["date"])
    
    print("\n各公司公告数量:")
    for code in sorted(company_totals.keys(), key=lambda x: -company_totals[x]["count"]):
        info = company_totals[code]
        print(f"  {code} {info['name']}: {info['count']}条 - {', '.join(info['dates'])}")
    
    # 与本报告已有公司对比
    print("\n注意：本脚本仅筛选标题包含关键词的公告。")
    print("实际补税金额需查阅公告正文确认。")
    print("部分公告标题不包含关键词但内容涉及补税，可能遗漏。")
    print("建议将结果与公告正文交叉验证。")

if __name__ == "__main__":
    main()
