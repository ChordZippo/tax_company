"""
用巨潮资讯网(cninfo) API 搜索7家公司的补税公告
"""
import sys, io, requests, re, time, json
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

headers = {
    'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7)',
    'Referer': 'http://www.cninfo.com.cn/',
}

targets = {
    '000935': '四川双马',
    '300508': '维宏股份',
    '002342': '巨力索具',
    '002067': '景兴纸业',
    '000959': '首钢股份',
    '301305': '朗坤科技',
    '601996': '丰林集团',
}

for code, short_name in targets.items():
    print(f'\n=== {code} {short_name} ===')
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
        'keyword': '补缴',
        'searchkey': '',
        'sortName': '',
        'sortType': '',
        'isHLtitle': 'true',
    }
    try:
        r = requests.get(search_url, params=params, headers=headers, timeout=15)
        data = r.json()
        total = data.get('totalAnnouncement', 0)
        if total > 0:
            items = data.get('announcements', [])
            print(f'  找到 {len(items)} 条 (keyword=补缴)')
            for item in items:
                title = item.get('announcementTitle', '')
                dt = item.get('announcementTime', 0)
                import datetime
                ds = datetime.datetime.fromtimestamp(dt/1000).strftime('%Y-%m-%d') if dt else '?'
                fp = item.get('adjunctUrl', '') or item.get('announcementFilePath', '')
                print(f'  {ds} | {title[:60]} | {fp}')
        else:
            # 无结果，用关键词"税务"再试
            params['keyword'] = '税务'
            r2 = requests.get(search_url, params=params, headers=headers, timeout=15)
            data2 = r2.json()
            total2 = data2.get('totalAnnouncement', 0)
            print(f'  (补缴无结果) 税务相关 {total2} 条')
            if total2 > 0:
                for item in data2.get('announcements', []):
                    title = item.get('announcementTitle', '')
                    dt = item.get('announcementTime', 0)
                    import datetime
                    ds = datetime.datetime.fromtimestamp(dt/1000).strftime('%Y-%m-%d') if dt else '?'
                    fp = item.get('adjunctUrl', '') or item.get('announcementFilePath', '')
                    print(f'  {ds} | {title[:60]} | {fp}')
    except Exception as e:
        print(f'  ERR {e}')
    time.sleep(0.5)
