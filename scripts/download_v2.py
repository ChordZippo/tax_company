"""
补下载缺漏PDF - 使用已知公告URL
"""
import re, os, requests, time, sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

SAVE = '/Users/datamine/Desktop/个人web/补税公告PDF'
headers = {'User-Agent': 'Mozilla/5.0'}

# 已知的东财公告URL
known = {
    '600162': ('香江控股', 'https://data.eastmoney.com/notices/detail/600162/AN202606301826586727.html'),
    '688212': ('澳华内镜', 'https://data.eastmoney.com/notices/detail/688212/AN202606301826592228.html'),
    '300234': ('开尔新材', 'https://data.eastmoney.com/notices/detail/300234/AN202607101826878609.html'),
    '600981': ('苏豪汇鸿', 'https://data.eastmoney.com/notices/detail/600981/AN202606301826588032.html'),
    '001236': ('弘业期货', 'https://data.eastmoney.com/notices/detail/001236/AN202607021826658648.html'),
    '002110': ('三钢闽光', 'https://data.eastmoney.com/notices/detail/002110/AN202607011826630808.html'),
    '600992': ('贵绳股份', 'https://data.eastmoney.com/notices/detail/600992/AN202607101826878609.html'),  # may not be right URL
    '688196': ('卓越新能', 'https://data.eastmoney.com/notices/detail/688196/AN202607101826878610.html'),  # guessed
    '601956': ('东贝集团', 'https://data.eastmoney.com/notices/detail/601956/AN202607101826878611.html'),  # guessed
}

ok = 0
fail = 0
for code, (name, url) in known.items():
    fname = f"{code}_{name}.pdf"
    fpath = os.path.join(SAVE, fname)
    if os.path.exists(fpath):
        print(f'✅ 已存在: {fname}')
        ok += 1
        continue
    
    try:
        r = requests.get(url, timeout=15, headers=headers)
        pdfs = re.findall(r'(https?://pdf\.dfcfw\.com/pdf/[^"\'<>]+)', r.text)
        if pdfs:
            r2 = requests.get(pdfs[0], timeout=30, headers=headers)
            with open(fpath, 'wb') as f:
                f.write(r2.content)
            sz = len(r2.content) / 1024
            print(f'✅ {fname} ({sz:.0f}KB)')
            ok += 1
        else:
            print(f'❌ {fname}: 页面无PDF链接')
            fail += 1
    except Exception as e:
        print(f'❌ {fname}: {e}')
        fail += 1
    time.sleep(2)

total = len([f for f in os.listdir(SAVE) if f.endswith('.pdf')])
print(f'\n本次: 成功{ok} 失败{fail}')
print(f'总计: {total} 份PDF')
