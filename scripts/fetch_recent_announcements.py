"""
快速扫描最近几天的补税公告（7月1日-7月6日）
"""
import akshare as ak
import pandas as pd
from datetime import datetime, date, timedelta
import re

# 补税相关关键词
KEYWORDS = ['补缴税款', '补税', '税务', '滞纳金', '税款', '税金', '补缴']
START = date(2026, 7, 4)  # 上次扫描到7月3日
END = date(2026, 7, 6)

all_results = []

for year in range(START.year, END.year + 1):
    for month in range(1, 13):
        ym_start = date(year, month, 1)
        if month == 12:
            ym_end = date(year + 1, 1, 1)
        else:
            ym_end = date(year, month + 1, 1)
        
        # 只处理目标范围内的月份
        block_start = max(START, ym_start)
        block_end = min(END, ym_end - timedelta(days=1))
        if block_start > block_end:
            continue
        
        try:
            print(f"正在获取{year}年{month}月公告...")
            df = ak.stock_notice_report(symbol="全部", date=f"{year}{month:02d}01")
            
            if df is not None and not df.empty:
                df['date'] = pd.to_datetime(df['date']).dt.date
                
                mask = (df['date'] >= block_start) & (df['date'] <= block_end)
                recent = df[mask]
                
                if not recent.empty:
                    for _, row in recent.iterrows():
                        title = str(row.get('title', ''))
                        if any(kw in title for kw in KEYWORDS):
                            all_results.append({
                                'date': row['date'],
                                'code': row.get('code', ''),
                                'name': row.get('name', ''),
                                'title': title,
                                'url': row.get('url', '')
                            })
                            print(f"  → 发现: {row['date']} {row.get('code','')} {row.get('name','')} - {title}")
        except Exception as e:
            print(f"  {year}年{month}月获取失败: {e}")

if all_results:
    df_out = pd.DataFrame(all_results).sort_values('date')
    df_out.to_csv('/Users/datamine/Desktop/个人web/all_tax_announcements_recent.csv', index=False, encoding='utf-8-sig')
    print(f"\n总计找到 {len(all_results)} 条补税公告")
    print(df_out[['date','code','name','title']].to_string(index=False))
else:
    print("\n没有发现新的补税公告")
