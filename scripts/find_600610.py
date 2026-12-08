"""
搜索600610的补税公告详情
"""
import sys, io, time
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
import akshare as ak

KEYWORDS = ['补税','补缴税款','补缴税','缴纳税款','税款补缴','补缴增值','税务事项','涉税']

for ds in ["20260717","20260718","20260720","20260721"]:
    print(f'\n=== {ds} ===')
    try:
        df = ak.stock_notice_report(symbol="全部", date=ds)
    except:
        print('error')
        time.sleep(1)
        continue
    if df is None or df.empty:
        print('无数据')
        time.sleep(1)
        continue
    
    cols = list(df.columns)
    for _, row in df.iterrows():
        code = str(row[cols[0]]).strip()
        if code == '600610':
            title = str(row[cols[2]])
            url = str(row[cols[5]])
            print(f'  代码匹配: {row[cols[4]]} {code} {row[cols[1]]}: {title[:60]}')
            if any(kw in title for kw in KEYWORDS):
                print(f'    ✅ 税务相关! URL: {url}')
    
    time.sleep(1)

# 也试试cninfo
import urllib.request, json
try:
    req = urllib.request.Request(
        'http://www.cninfo.com.cn/new/hisAnnouncement/query',
        data=b'pageNum=1&pageSize=5&stock=600610&tabName=fulltext&plate=&category=&trade=&column=sse&searchkey=%E8%A1%A5%E7%BC%B4%E7%A8%8E%E6%AC%BE&secid=&seDate=2026-07-01~2026-07-31',
        headers={'Content-Type': 'application/x-www-form-urlencoded', 'User-Agent': 'Mozilla/5.0'},
        method='POST'
    )
    resp = urllib.request.urlopen(req, timeout=15)
    data = json.loads(resp.read())
    if data.get('totalAnnouncement', 0) > 0:
        for item in data.get('announcements', []):
            title = item.get('announcementTitle', '')
            print(f'\ncninfo: {item.get(\"announcementTime\",\"\")} {title[:60]}')
            if any(kw in title for kw in KEYWORDS):
                file_path = item.get('adjunctUrl', '') or item.get('announcementFilePath', '')
                print(f'  PDF: https://static.cninfo.com.cn/{file_path}')
    else:
        print('\ncninfo: 无数据')
except Exception as e:
    print(f'\ncninfo错误: {e}')
