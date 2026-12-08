"""
通过巨潮资讯网(cninfo)搜索并下载补税公告PDF
"""
import sys, io, requests, re, time, json
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

SAVE = '/Users/datamine/Desktop/个人web/补税公告PDF'
headers = {
    'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7)',
    'Referer': 'http://www.cninfo.com.cn/',
}

targets = {
    '600992': ('贵绳股份', '贵州钢绳股份有限公司'),
    '601956': ('东贝集团', '湖北东贝机电集团股份有限公司'),
    '688196': ('卓越新能', '龙岩卓越新能源股份有限公司'),
}

for code, (short_name, full_name) in targets.items():
    print(f'\n=== {code} {short_name} ===')
    
    # 巨潮搜索API
    search_url = 'http://www.cninfo.com.cn/new/disclosure/stock'
    params = {
        'stockCode': code,
        'orgId': '',
        'pageNum': 1,
        'pageSize': 30,
        'tabName': 'fulltext',
        'category': 'category_ndbg_szsh',
        'plate': '',
        'seDate': '2026-01-01~2026-12-31',
        'keyword': '补缴税款',
        'searchkey': '',
        'sortName': '',
        'sortType': '',
        'isHLtitle': 'true',
    }
    
    try:
        r = requests.get(search_url, params=params, headers=headers, timeout=15)
        data = r.json()
        if data.get('totalAnnouncement', 0) > 0:
            items = data.get('announcements', [])
            print(f'  找到 {len(items)} 条公告')
            for item in items:
                title = item.get('announcementTitle', '')
                if any(kw in title for kw in ['补缴税款','补税','税务事项']):
                    file_path = item.get('adjunctUrl', '') or item.get('announcementFilePath', '')
                    if file_path:
                        pdf_url = f'http://static.cninfo.com.cn/{file_path}'
                        fname = f'{code}_{short_name}.pdf'
                        fpath = f'{SAVE}/{fname}'
                        
                        import os
                        if os.path.exists(fpath):
                            print(f'  ✅ 已存在: {fname}')
                        else:
                            r2 = requests.get(pdf_url, headers=headers, timeout=30)
                            if r2.status_code == 200 and len(r2.content) > 1000:
                                with open(fpath, 'wb') as f:
                                    f.write(r2.content)
                                sz = len(r2.content) / 1024
                                print(f'  ✅ 下载 {fname} ({sz:.0f}KB)')
                            else:
                                print(f'  ❌ 下载失败: HTTP {r2.status_code}')
                        break
            else:
                print(f'  ❌ 未找到补税相关公告标题')
        else:
            print(f'  无公告数据')
    except Exception as e:
        print(f'  ❌ 错误: {e}')
    
    time.sleep(2)

# 试试更广泛的搜索
print(f'\n=== 备选：通用搜索 ===')
for code, (short_name, full_name) in targets.items():
    print(f'{code} {short_name}: ', end='', flush=True)
    try:
        params = {
            'stock': code,
            'searchkey': '补缴税款',
            'sdate': '2026-01-01',
            'edate': '2026-12-31',
        }
        r = requests.get('http://www.cninfo.com.cn/new/disc/fulltext', params=params, headers=headers, timeout=15)
        data = r.json()
        count = data.get('total', 0)
        if count > 0:
            items = data.get('list', [])
            for item in items:
                title = item.get('title', '') or item.get('announcementTitle', '')
                if any(kw in title for kw in ['补缴税款','补税','税务']):
                    url = item.get('fileUrl', '') or item.get('adjunctUrl', '')
                    if url:
                        if not url.startswith('http'):
                            url = f'http://static.cninfo.com.cn/{url}'
                        print(f'✅ {title[:40]}')
                        # 下载
                        fname = f'{code}_{short_name}.pdf'
                        fpath = f'{SAVE}/{fname}'
                        import os
                        if not os.path.exists(fpath):
                            r2 = requests.get(url, headers=headers, timeout=30)
                            if r2.status_code == 200 and len(r2.content) > 1000:
                                with open(fpath, 'wb') as f:
                                    f.write(r2.content)
                                print(f'   下载: {len(r2.content)/1024:.0f}KB')
                        else:
                            print(f'   已存在')
                        break
            else:
                print('无匹配公告')
        else:
            print('无结果')
    except Exception as e:
        print(f'err: {e}')
    time.sleep(2)

# 统计
import os
total = len([f for f in os.listdir(SAVE) if f.endswith('.pdf')])
print(f'\nPDF总计: {total} 份')
