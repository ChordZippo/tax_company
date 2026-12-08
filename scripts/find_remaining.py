"""
精确查找贵绳股份/东贝集团/卓越新能的东财公告URL
"""
import sys, io, time
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
import akshare as ak

# 目标公司
targets = {'600992':'贵绳股份', '601956':'东贝集团', '688196':'卓越新能'}
KEYWORDS = ['补税','补缴税款','补缴税','缴纳税款','补缴企业所得','税款补缴','补缴增值','税务','涉税']

# 逐个日期查7月初每天
for day in range(1, 14):
    ds = f"202607{day:02d}"
    if day in [4,5,11,12]:
        continue
    print(f'{ds}: ', end='', flush=True)
    try:
        df = ak.stock_notice_report(symbol="全部", date=ds)
    except:
        print('err')
        time.sleep(1)
        continue
    
    if df is None or df.empty:
        print('空')
        time.sleep(0.5)
        continue
    
    cols = list(df.columns)
    found_today = []
    for _, row in df.iterrows():
        rcode = str(row[cols[0]]).strip()
        if rcode in targets:
            title = str(row[cols[2]])
            url = str(row[cols[5]])
            if any(kw in title for kw in KEYWORDS):
                found_today.append(f'✅ {rcode} {targets[rcode]}: {title[:50]} | {url}')
    
    if found_today:
        print(f'{len(found_today)}家')
        for f in found_today:
            print(f'  {f}')
    else:
        print('无目标')
    
    time.sleep(1)
