"""
第二种方案：通过已知URL下载PDF，其余的用网页搜索
"""
import re, os, requests, time, sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
import akshare as ak

SAVE = '/Users/datamine/Desktop/个人web/补税公告PDF'
headers = {'User-Agent': 'Mozilla/5.0'}

# 已知的URL（从之前会话和搜索中收集的）
known_urls = {
    '600162': 'https://data.eastmoney.com/notices/detail/600162/AN202606301826586727.html',  # 香江控股
    '688212': 'https://data.eastmoney.com/notices/detail/688212/AN202606301826592228.html',  # 澳华内镜
    '300234': 'https://data.eastmoney.com/notices/detail/300234/AN202607101826878609.html',  # 开尔新材
    '600981': 'https://data.eastmoney.com/notices/detail/600981/AN202606301826588032.html',  # 苏豪汇鸿
    '001236': 'https://data.eastmoney.com/notices/detail/001236/AN202607021826658648.html',  # 弘业期货
    '002110': 'https://data.eastmoney.com/notices/detail/002110/AN202607011826630808.html',  # 三钢闽光
}

def download_pdf(code, name, url):
    """从东财公告页下载PDF"""
    fname = f"{code}_{name}.pdf"
    fpath = os.path.join(SAVE, fname)
    if os.path.exists(fpath):
        return '已存在'
    try:
        r = requests.get(url, timeout=15, headers=headers)
        pdf_urls = re.findall(r'(https?://pdf\.dfcfw\.com/pdf/[^\"\'<>]+)', r.text)
        if pdf_urls:
            r2 = requests.get(pdf_urls[0], timeout=30, headers=headers)
            with open(fpath, 'wb') as f:
                f.write(r2.content)
            return f'✅ {len(r2.content)/1024:.0f}KB'
        # 也尝试找公告内容
        return '❌ 无PDF链接'
    except Exception as e:
        return f'❌ {e}'

# 批量下载已知URL
print('=== 批量下载已知URL ===')
with open('/Users/datamine/Desktop/个人web/补税公告可视化.html', 'r') as f:
    html = f.read()

for code, url in known_urls.items():
    m = re.search(rf"code:'{code}',\s*name:'([^']+)'", html)
    name = m.group(1) if m else '?'
    result = download_pdf(code, name, url)
    print(f'  {code} {name}: {result}')
    time.sleep(1)

print('\n=== 对其他未下载的，用akshare逐日扫描 ===')
# 已下载的
pdf_codes = set()
for fn in os.listdir(SAVE):
    mm = re.search(r'(\d{6})', fn)
    if mm: pdf_codes.add(mm.group(1))

remaining = [c for c in ['000565','000878','000931','000932','002004','002128','002171','002382','002416',
    '300489','300774','301043','301216','301379','600518','600575','600821','600992',
    '601956','603312','603377','603517','603948','688196','688235','688513'] if c not in pdf_codes]

print(f'剩余 {len(remaining)} 家需逐日扫描...')

# 对每家公司，逐个日期查
for code in remaining:
    m = re.search(rf"code:'{code}',\s*name:'([^']+)'", html)
    name = m.group(1) if m else '?'
    print(f'  {code} {name}: ', end='', flush=True)
    
    found = False
    for date_str in ['20260101','20260201','20260301','20260401','20260501','20260601','20260701']:
        try:
            df = ak.stock_notice_report(symbol="全部", date=date_str)
            if df is not None and not df.empty:
                cols = list(df.columns)
                for _, row in df.iterrows():
                    if str(row[cols[0]]).strip() == code:
                        # 具体日期查找
                        pass
        except:
            pass
        time.sleep(0.3)
    
    # 对没找到的，尝试逐个交易日搜索
    import datetime
    for day in range(1, 14):
        ds = f"202607{day:02d}"
        if ds in ['20260704','20260705','20260711','20260712']:
            continue
        try:
            df = ak.stock_notice_report(symbol="全部", date=ds)
            if df is not None and not df.empty:
                cols = list(df.columns)
                for _, row in df.iterrows():
                    if str(row[cols[0]]).strip() == code:
                        title = str(row[cols[2]])
                        url = str(row[cols[5]])
                        if any(kw in title for kw in ['税','税务','补缴','滞纳']):
                            print(f'✅ {ds} {title[:40]}')
                            result = download_pdf(code, name, url)
                            print(f'    下载: {result}')
                            found = True
                            break
        except:
            pass
        time.sleep(0.5)
        if found:
            break
    
    if not found:
        print('❌ 未找到')

print(f'\n=== 完成 ===')
import os
print(f'PDF总数: {len([f for f in os.listdir(SAVE) if f.endswith(\".pdf\")])}')
