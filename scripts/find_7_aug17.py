"""
搜索000935/300508/002342/002067/000959/301305/601996的补税公告
扫描8月上旬到中旬
"""
import sys, io, time
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
import akshare as ak

targets = {'000935': '四川双马', '300508': '维宏股份', '002342': '巨力索具',
           '002067': '景兴纸业', '000959': '首钢股份', '301305': '朗坤科技',
           '601996': '丰林集团'}
KEYWORDS = ['补税','补缴税款','补缴税','缴纳税款','税款补缴','补缴增值','税务事项','涉税','补缴企业','税务处理','税务自查','补缴所得','纳税']

dates = []
for day in range(4, 18):
    dates.append(f'202608{day:02d}')

for ds in dates:
    try:
        df = ak.stock_notice_report(symbol="全部", date=ds)
    except Exception as e:
        print(f'{ds} ERR {e}')
        time.sleep(1)
        continue
    if df is None or df.empty:
        time.sleep(0.5)
        continue

    cols = list(df.columns)
    for _, row in df.iterrows():
        code = str(row[cols[0]]).strip()
        if code in targets:
            title = str(row[cols[2]])
            url = str(row[cols[5]])
            dt = str(row[cols[4]])
            flag = '✅' if any(kw in title for kw in KEYWORDS) else '  '
            print(f'{flag} {dt} {code} {row[cols[1]]}: {title[:70]}')
            print(f'   URL: {url}')
    time.sleep(0.5)

print('\n扫描完成')
