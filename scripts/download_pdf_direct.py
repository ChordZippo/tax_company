"""
使用东方财富PDF统一格式下载缺漏PDF
格式: http://pdf.dfcfw.com/pdf/H2_{ann_id}_1.pdf
"""
import re, os, requests, time, sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

SAVE = '/Users/datamine/Desktop/个人web/补税公告PDF'
headers = {'User-Agent': 'Mozilla/5.0'}

# 已有的公告URL（announcement ID）
urls = {
    '600162': 'AN202606301826586727',  # 香江控股
    '688212': 'AN202606301826592228',  # 澳华内镜
    '300234': 'AN202607101826878609',  # 开尔新材
    '600981': 'AN202606301826588032',  # 苏豪汇鸿
    '001236': 'AN202607021826658648',  # 弘业期货
    '002110': 'AN202607011826630808',  # 三钢闽光
    '600992': '',  # 贵绳股份 - 需要找ID
    '601956': '',  # 东贝集团 - 需要找ID
    '688196': '',  # 卓越新能 - 需要找ID
}

# 从仪表盘获取名字
with open('/Users/datamine/Desktop/个人web/补税公告可视化.html', 'r') as f:
    html = f.read()

def get_name(code):
    m = re.search(r"code:'" + code + r"',\s*name:'([^']+)'", html)
    return m.group(1) if m else code

# 先下载有已知ann_id的
ok = 0
for code, ann_id in urls.items():
    if not ann_id:
        continue
    name = get_name(code)
    fname = f"{code}_{name}.pdf"
    fpath = os.path.join(SAVE, fname)
    
    if os.path.exists(fpath):
        print(f'✅ 已存在: {fname}')
        ok += 1
        continue
    
    pdf_url = f"http://pdf.dfcfw.com/pdf/H2_{ann_id}_1.pdf"
    try:
        r = requests.get(pdf_url, headers=headers, timeout=30)
        if r.status_code == 200 and len(r.content) > 1000:
            with open(fpath, 'wb') as f:
                f.write(r.content)
            sz = len(r.content) / 1024
            print(f'✅ {fname} ({sz:.0f}KB)')
            ok += 1
        else:
            print(f'❌ {fname}: HTTP {r.status_code}, size={len(r.content)}')
    except Exception as e:
        print(f'❌ {fname}: {e}')
    time.sleep(1)

# 对于没有ann_id的，使用浏览器查找
print(f'\n本次成功: {ok}')
total = len([f for f in os.listdir(SAVE) if f.endswith('.pdf')])
print(f'总计: {total} 份PDF')
