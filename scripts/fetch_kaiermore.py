"""
搜索4只股票公告 - 查看7月10日开尔新材详情
"""
import sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
import akshare as ak

# 7月10日的完整数据 - 看看开尔新材
print("=== 20260710 - 查找开尔新材 ===")
df = ak.stock_notice_report(symbol="全部", date="20260710")
if df is not None and not df.empty:
    cols = list(df.columns)
    for _, row in df.iterrows():
        code = str(row[cols[0]]).strip()
        name = str(row[cols[1]]).strip()
        if '开尔' in name or code == '300234':
            print(f"  {row[cols[4]]} {code} {name}: {row[cols[2]]}")
            print(f"  分类: {row[cols[3]]}")
            print(f"  URL: {row[cols[5]]}")

# 也看看7月9日、11日、13日
for ds in ["20260709", "20260710", "20260713"]:
    print(f"\n=== {ds} - 搜索4只股票 ===")
    try:
        df = ak.stock_notice_report(symbol="全部", date=ds)
    except:
        continue
    if df is not None and not df.empty:
        cols = list(df.columns)
        targets = {'600992':'贵绳', '688196':'卓越新能', '601956':'东贝', '300234':'开尔'}
        for _, row in df.iterrows():
            code = str(row[cols[0]]).strip()
            name = str(row[cols[1]]).strip()
            if code in targets or targets[code] in name if code in targets else False:
                pass
            for c, n in targets.items():
                if c == code or n in name:
                    print(f"  {row[cols[4]]} {code} {name}: {row[cols[2]][:80]}")
                    if any(kw in str(row[cols[2]]) for kw in ['税','税务','滞纳']):
                        print(f"    ✅ 税务相关!")
