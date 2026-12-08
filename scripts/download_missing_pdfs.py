"""
补下载2026年缺漏的32家补税公告PDF
"""
import re, os, requests, time, sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

# 从仪表盘提取所有公司信息
with open('/Users/datamine/Desktop/个人web/补税公告可视化.html', 'r') as f:
    html = f.read()

companies = {}
for m in re.finditer(r"\{ rank:(\d+), name:'([^']+)', code:'(\d+)', amount:(\d+), month:'([^']+)', date:'([^']+)', level:'([^']+)', note:'([^']*)' \}", html):
    code = m.group(3)
    companies[code] = {
        'name': m.group(2),
        'rank': int(m.group(1)),
        'amount': m.group(4),
        'month': m.group(5),
        'note': m.group(8)
    }

# 已下载的PDF
pdf_codes = set()
for fname in os.listdir('/Users/datamine/Desktop/个人web/补税公告PDF'):
    mm = re.search(r'(\d{6})', fname)
    if mm:
        pdf_codes.add(mm.group(1))

missing_codes = sorted([c for c in companies if c not in pdf_codes])
print(f'需要下载 {len(missing_codes)} 家公司的PDF\n')

# 批量搜索补税公告URL - 用akshare逐日扫描
import akshare as ak
import datetime

# 策略：对每个缺PDF的公司，从已知时间附近搜索
# 先搜整个1-7月
found_urls = {}
for code in missing_codes:
    c = companies[code]
    print(f'搜索 {code} {c["name"]} ...', end=' ')
    
    # 用 month 字段缩小范围
    month_str = c['month'].replace('月','')
    date_str = f"2026{int(month_str):02d}01"
    
    try:
        df = ak.stock_notice_report(symbol="全部", date=date_str)
        if df is not None and not df.empty:
            cols = list(df.columns)
            for _, row in df.iterrows():
                rcode = str(row[cols[0]]).strip()
                if rcode == code:
                    title = str(row[cols[2]])
                    if any(kw in title for kw in ['补税','补缴税款','补缴税','缴纳税款','补缴企业所得','税款补缴','补缴增值','税务','涉税']):
                        url = str(row[cols[5]]).strip()
                        found_urls[code] = url
                        print(f'✅ {title[:40]}')
                        break
            else:
                print('❌ 本月未找到')
        else:
            print('❌ 无数据')
    except Exception as e:
        print(f'⚠️ {e}')
    time.sleep(1)

print(f'\n=== 找到URL: {len(found_urls)}/{len(missing_codes)} ===')

# 下载PDF
SAVE_DIR = '/Users/datamine/Desktop/个人web/补税公告PDF'
headers = {'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7)'}

downloaded = 0
for code, url in found_urls.items():
    c = companies[code]
    fname = f"{code}_{c['name']}.pdf"
    fpath = os.path.join(SAVE_DIR, fname)
    
    if os.path.exists(fpath):
        print(f'  ✅ 已存在: {fname}')
        downloaded += 1
        continue
    
    try:
        # Get the actual HTML page to find PDF URL
        r = requests.get(url, timeout=15, headers=headers)
        pdf_urls = re.findall(r'(https?://pdf\.dfcfw\.com/pdf/[^\"\'<>]+)', r.text)
        
        if pdf_urls:
            pdf_url = pdf_urls[0]
            # Download PDF
            r2 = requests.get(pdf_url, timeout=30, headers=headers)
            with open(fpath, 'wb') as f:
                f.write(r2.content)
            size_kb = len(r2.content) / 1024
            print(f'  ✅ {fname} ({size_kb:.0f}KB)')
            downloaded += 1
        else:
            print(f'  ❌ {fname}: 未找到PDF链接')
    except Exception as e:
        print(f'  ❌ {fname}: {e}')
    time.sleep(2)

print(f'\n下载完成: {downloaded}/{len(found_urls)} 份')
print(f'总计: {len(os.listdir(SAVE_DIR))} 份PDF在文件夹中')
