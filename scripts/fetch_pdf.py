"""
下载东财公告PDF查看详情
"""
import sys, io, requests, re, json
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

headers = {'User-Agent': 'Mozilla/5.0'}

# 开尔新材公告页面 - 提取PDF链接
url = 'https://data.eastmoney.com/notices/detail/300234/AN202607101826878609.html'
try:
    r = requests.get(url, timeout=15, headers=headers)
    text = r.text
    # 找PDF链接
    pdf_urls = re.findall(r'(https?://pdf\.dfcfw\.com/pdf/[^\"\'<>]+)', text)
    # 找announcement title
    title_m = re.search(r'"announcementTitle"[^:]*:\s*"([^"]+)"', text)
    notice_title = title_m.group(1) if title_m else 'unknown'
    print(f"公告标题: {notice_title}")
    for pu in pdf_urls:
        print(f"PDF: {pu}")
    # 也找json数据
    json_m = re.search(r'<script id="notice-detail"[^>]*>(.*?)</script>', text, re.DOTALL)
    if json_m:
        try:
            data = json.loads(json_m.group(1))
            print(f"JSON: 标题={data.get('title')}, 日期={data.get('noticeDate')}")
        except:
            pass
except Exception as e:
    print(f"错误: {e}")

# 搜索其他公司 - 直接用公告搜索API
print("\n\n=== 尝试直接搜索 ===")
try:
    import akshare as ak
    # 尝试用不同方式
    for code_str in ["600992", "688196", "601956"]:
        print(f"\n{code_str}:")
        # 看看6月是否有
        for d in ["20260615","20260616","20260617","20260618","20260619","20260622","20260623","20260624","20260625","20260626","20260629","20260630"]:
            try:
                df = ak.stock_notice_report(symbol="全部", date=d)
                if df is not None and not df.empty:
                    cols = list(df.columns)
                    for _, row in df.iterrows():
                        rcode = str(row[cols[0]]).strip()
                        if rcode == code_str:
                            title = str(row[cols[2]])
                            if any(kw in title for kw in ['税','税务','补缴','滞纳','补']):
                                print(f"  ✅ {d}: {title[:80]}")
                                print(f"    {row[cols[5]]}")
                            else:
                                print(f"  📄 {d}: {title[:60]}")
            except:
                pass
            import time; time.sleep(0.3)
except Exception as e:
    print(f"错误: {e}")
