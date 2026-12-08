"""
网页搜索4只股票的补税公告详情
"""
import sys, io, time, requests
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

# 1. 开尔新材 - 已有URL
urls = {
    '300234 开尔新材': 'https://data.eastmoney.com/notices/detail/300234/AN202607101826878609.html',
}

for name, url in urls.items():
    print(f"\n=== {name} ===")
    try:
        r = requests.get(url, timeout=15, headers={'User-Agent': 'Mozilla/5.0'})
        text = r.text
        # 找标题
        import re
        title_m = re.search(r'<title>(.*?)</title>', text)
        if title_m:
            print(f"  标题: {title_m.group(1)}")
        # 找pdf链接
        pdf_m = re.search(r'(https?://pdf\.dfcfw\.com/pdf/[^\"\'<>]+)', text)
        if pdf_m:
            print(f"  PDF: {pdf_m.group(1)}")
        # 尝试解析公告内容
        content_m = re.search(r'class="detail-content"[^>]*>(.*?)</div>', text, re.DOTALL)
        if content_m:
            content = content_m.group(1)[:500]
            content = re.sub(r'<[^>]+>', '', content).strip()
            print(f"  内容预览: {content[:200]}")
        else:
            print(f"  页面长度: {len(text)}")
    except Exception as e:
        print(f"  错误: {e}")

# 2. 尝试搜索其他公司
print("\n\n=== 搜索其他公司公告 ===")
for code, name in [('600992','贵绳股份'),('688196','卓越新能'),('601956','东贝集团')]:
    print(f"\n{code} {name}:")
    # 尝试直接通过东财API
    try:
        import akshare as ak
        # 个别日期搜索
        for ds in ["20260707","20260708","20260709","20260710","20260713"]:
            df = ak.stock_notice_report(symbol="全部", date=ds)
            if df is not None and not df.empty:
                cols = list(df.columns)
                for _, row in df.iterrows():
                    rcode = str(row[cols[0]]).strip()
                    rname = str(row[cols[1]]).strip()
                    if rcode == code or name in rname:
                        title = str(row[cols[2]])
                        if any(kw in title for kw in ['税','税务','补缴','滞纳']):
                            print(f"  ✅ {ds}: {title[:70]}")
                            print(f"    {row[cols[5]]}")
            time.sleep(0.5)
    except Exception as e:
        print(f"  搜索错误: {e}")
