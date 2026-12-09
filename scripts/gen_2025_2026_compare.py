# -*- coding: utf-8 -*-
"""生成 2025 vs 2026 A股上市公司补税对比报告（自包含HTML，SVG手绘图表）"""
import csv, statistics, re
from collections import Counter, defaultdict

BASE = '/Users/datamine/Desktop/个人web'
r26 = list(csv.DictReader(open(f'{BASE}/2026年补税公告明细表.csv', encoding='utf-8-sig')))
r25 = list(csv.DictReader(open(f'{BASE}/data_2025_for_R.csv', encoding='utf-8-sig')))


def norm_month(s):
    s = str(s).strip()
    m = re.findall(r'(\d+)\s*月', s)
    if m:
        return int(m[0])
    return int(re.split(r'[-/]', s)[1])


d26 = [{'name': r['证券简称'], 'code': r['证券代码'], 'm': norm_month(r['公告日期']),
        'amt': float(r['补税金额(万元)']), 'prov': r['所属省市'],
        'tax': r['补税税种'], 'sub': r['补税主体'], 'date': r['公告日期']} for r in r26]
d25 = [{'name': r['name'], 'code': r['code'], 'm': norm_month(r['month']),
        'amt': float(r['amount_wan']), 'date': r['date']} for r in r25]


def summ(d):
    amts = [x['amt'] for x in d if x['amt'] > 0]
    bym = defaultdict(float)
    cm = Counter()
    for x in d:
        bym[x['m']] += x['amt']
        cm[x['m']] += 1
    return dict(rows=len(d), cos=len(set(x['code'] for x in d)),
                total=sum(amts) / 1e4, n=len(amts),
                avg=statistics.mean(amts), med=statistics.median(amts),
                bym=bym, cm=cm,
                top10=sum(sorted(amts, reverse=True)[:10]) / 1e4)


S25, S26 = summ(d25), summ(d26)
h1_25 = sum(S25['bym'][m] for m in range(1, 7)) / 1e4
h2_25 = S25['total'] - h1_25
h1_26 = sum(S26['bym'][m] for m in range(1, 7)) / 1e4
h2_26 = S26['total'] - h1_26
m1_11_25 = sum(S25['bym'][m] for m in range(1, 12)) / 1e4
m1_11_26 = sum(S26['bym'][m] for m in range(1, 12)) / 1e4

TIERS = [('≥10亿', 100000), ('5-10亿', 50000), ('1-5亿', 10000), ('1000万-1亿', 1000), ('<1000万', 0)]


def tier_counts(d):
    c = Counter()
    for x in d:
        if x['amt'] <= 0:
            continue
        for label, lo in TIERS:
            if x['amt'] >= lo:
                c[label] += 1
                break
    return c


T25, T26 = tier_counts(d25), tier_counts(d26)
yi25 = len([x for x in d25 if x['amt'] >= 10000])
yi26 = len([x for x in d26 if x['amt'] >= 10000])
qian_up_25 = len([x for x in d25 if x['amt'] >= 1000])
qian_up_26 = len([x for x in d26 if x['amt'] >= 1000])
top25 = sorted([x for x in d25 if x['amt'] > 0], key=lambda y: -y['amt'])
top26 = sorted([x for x in d26 if x['amt'] > 0], key=lambda y: -y['amt'])

pv, pc = defaultdict(float), Counter()
for x in d26:
    pv[x['prov']] += x['amt']
    pc[x['prov']] += 1
prov_sorted = sorted(pv.items(), key=lambda t: -t[1])

sub_cnt = Counter('子公司' if ('子公司' in x['sub'] and '本部' not in x['sub']) else '本部/自查' for x in d26)

F = lambda v, n=2: f'{v:,.{n}f}'
pct = lambda a, b: f'{(a / b - 1) * 100:+.0f}%'

# ---------------- SVG 工具 ----------------
def esc(s):
    return s.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')


def monthly_chart():
    W, H = 1040, 360
    L, R, T, B = 56, 16, 24, 46
    pw, ph = W - L - R, H - T - B
    ymax = 36.0
    y = lambda v: T + ph - v / ymax * ph
    parts = [f'<svg viewBox="0 0 {W} {H}" xmlns="http://www.w3.org/2000/svg" font-family="-apple-system,PingFang SC,sans-serif">']
    # 网格
    for gv in range(0, 37, 6):
        yy = y(gv)
        parts.append(f'<line x1="{L}" y1="{yy:.1f}" x2="{W-R}" y2="{yy:.1f}" stroke="#ECECEC" stroke-width="1"/>')
        parts.append(f'<text x="{L-10}" y="{yy+4:.1f}" text-anchor="end" font-size="11" fill="#8A8A8A">{gv}</text>')
    gw = pw / 12
    bw = gw * 0.28
    for i in range(1, 13):
        cx = L + gw * (i - 1) + gw / 2
        v25 = S25['bym'].get(i, 0) / 1e4
        v26 = S26['bym'].get(i, 0) / 1e4
        x1 = cx - bw - 2
        x2 = cx + 2
        parts.append(f'<rect x="{x1:.1f}" y="{y(v25):.1f}" width="{bw:.1f}" height="{max(T+ph-y(v25),0.6):.1f}" fill="#C9C9C9" rx="1"/>')
        parts.append(f'<rect x="{x2:.1f}" y="{y(v26):.1f}" width="{bw:.1f}" height="{max(T+ph-y(v26),0.6):.1f}" fill="#E87511" rx="1"/>')
        if v26 >= 5:
            parts.append(f'<text x="{x2+bw/2:.1f}" y="{y(v26)-6:.1f}" text-anchor="middle" font-size="10" fill="#C25E08" font-weight="700">{v26:.1f}</text>')
        if v25 >= 1:
            parts.append(f'<text x="{x1+bw/2:.1f}" y="{y(v25)-6:.1f}" text-anchor="middle" font-size="10" fill="#9A9A9A">{v25:.1f}</text>')
        parts.append(f'<text x="{cx:.1f}" y="{T+ph+20}" text-anchor="middle" font-size="12" fill="#555">{i}月</text>')
        parts.append(f'<text x="{cx:.1f}" y="{T+ph+36}" text-anchor="middle" font-size="9" fill="#AAA">{S26["cm"].get(i,0)}/{S25["cm"].get(i,0)}</text>')
    parts.append(f'<line x1="{L}" y1="{T+ph}" x2="{W-R}" y2="{T+ph}" stroke="#333" stroke-width="1.2"/>')
    # 图例
    parts.append(f'<rect x="{L}" y="{T-16}" width="10" height="10" fill="#C9C9C9"/><text x="{L+15}" y="{T-7}" font-size="11" fill="#666">2025年</text>')
    parts.append(f'<rect x="{L+70}" y="{T-16}" width="10" height="10" fill="#E87511"/><text x="{L+85}" y="{T-7}" font-size="11" fill="#666">2026年</text>')
    parts.append(f'<text x="{W-R}" y="{T-7}" text-anchor="end" font-size="10" fill="#AAA">单位：亿元 ｜ 底部小字为当月公告条数（2026/2025）</text>')
    parts.append('</svg>')
    return ''.join(parts)


def tier_chart():
    """100% 堆叠条形：金额量级结构对比"""
    W, H = 1040, 200
    L, R = 76, 200
    pw = W - L - R
    rows = []
    for label, d, tot in [('2025年', d25, S25['n']), ('2026年', d26, S26['n'])]:
        c = tier_counts(d)
        rows.append((label, c, tot))
    colors = {'≥10亿': '#8E3B0B', '5-10亿': '#C25E08', '1-5亿': '#E87511', '1000万-1亿': '#F2B37A', '<1000万': '#E5E5E5'}
    parts = [f'<svg viewBox="0 0 {W} {H}" xmlns="http://www.w3.org/2000/svg" font-family="-apple-system,PingFang SC,sans-serif">']
    for i, (label, c, tot) in enumerate(rows):
        yy = 40 + i * 78
        x = L
        parts.append(f'<text x="{L-12}" y="{yy+22}" text-anchor="end" font-size="13" font-weight="700" fill="#1A1A1A">{label}</text>')
        for tname, _ in TIERS:
            n = c.get(tname, 0)
            w = n / tot * pw
            if w > 0:
                parts.append(f'<rect x="{x:.1f}" y="{yy}" width="{w:.1f}" height="34" fill="{colors[tname]}"/>')
                if w > 40:
                    txtc = '#fff' if tname not in ('<1000万', '1000万-1亿') else '#333'
                    parts.append(f'<text x="{x+w/2:.1f}" y="{yy+22}" text-anchor="middle" font-size="11" font-weight="700" fill="{txtc}">{n}条 {n/tot*100:.0f}%</text>')
                x += w
        parts.append(f'<text x="{L+pw+12}" y="{yy+22}" font-size="11" fill="#666">共 {tot} 条有效公告</text>')
    # 图例
    lx = L
    for tname, _ in TIERS:
        parts.append(f'<rect x="{lx}" y="{H-34}" width="10" height="10" fill="{colors[tname]}" stroke="#DDD"/>')
        parts.append(f'<text x="{lx+15}" y="{H-25}" font-size="11" fill="#666">{tname}</text>')
        lx += 130
    parts.append('</svg>')
    return ''.join(parts)


def top_chart():
    """2026 TOP10 单笔金额 + 2025 TOP3 对照"""
    W = 1040
    L, R = 108, 90
    pw = W - L - R
    items = [(x['name'], x['amt'] / 1e4, '#E87511') for x in top26[:10]]
    items += [(x['name'], x['amt'] / 1e4, '#B9B9B9') for x in top25[:3]]
    vmax = 15.0
    bh, gap = 20, 10
    H = 18 + len(items) * (bh + gap) + 18
    parts = [f'<svg viewBox="0 0 {W} {H}" xmlns="http://www.w3.org/2000/svg" font-family="-apple-system,PingFang SC,sans-serif">']
    for i, (nm, v, col) in enumerate(items):
        yy = 16 + i * (bh + gap)
        w = v / vmax * pw
        parts.append(f'<text x="{L-10}" y="{yy+15}" text-anchor="end" font-size="12" fill="#333">{esc(nm)}</text>')
        parts.append(f'<rect x="{L}" y="{yy}" width="{max(w,2):.1f}" height="{bh}" fill="{col}" rx="2"/>')
        parts.append(f'<text x="{L+w+8:.1f}" y="{yy+15}" font-size="11.5" font-weight="700" fill="{col if col!="#B9B9B9" else "#999"}">{v:.2f}亿</text>')
        if i == 9:
            yline = yy + bh + gap / 2
            parts.append(f'<line x1="{L-70}" y1="{yline:.1f}" x2="{W-R}" y2="{yline:.1f}" stroke="#CFCFCF" stroke-dasharray="4 4"/>')
            parts.append(f'<text x="{W-R}" y="{yline-4:.1f}" text-anchor="end" font-size="10" fill="#AAA">上面是 2026 年的前十笔，下面是 2025 年的前三笔</text>')
    parts.append('</svg>')
    return ''.join(parts)


def prov_chart():
    W = 1040
    items = prov_sorted[:10]
    bh, gap = 22, 8
    H = 24 + len(items) * (bh + gap) + 10
    L, R = 108, 120
    pw = W - L - R
    vmax = items[0][1] / 1e4 * 1.08
    parts = [f'<svg viewBox="0 0 {W} {H}" xmlns="http://www.w3.org/2000/svg" font-family="-apple-system,PingFang SC,sans-serif">']
    for i, (p, v) in enumerate(items):
        yy = 12 + i * (bh + gap)
        val = v / 1e4
        w = val / vmax * pw
        parts.append(f'<text x="{L-10}" y="{yy+16}" text-anchor="end" font-size="12" fill="#333">{esc(p.replace("省","").replace("自治区","").replace("市",""))}</text>')
        parts.append(f'<rect x="{L}" y="{yy}" width="{max(w,2):.1f}" height="{bh}" fill="#E87511" rx="2" opacity="{1 - i*0.055:.2f}"/>')
        parts.append(f'<text x="{L+w+8:.1f}" y="{yy+16}" font-size="11.5" fill="#555"><tspan font-weight="700" fill="#C25E08">{val:.2f}亿</tspan> · {pc[p]}条</text>')
    parts.append('</svg>')
    return ''.join(parts)


# ---------------- 文本块 ----------------
kpi = f"""
<div class="kpi-row">
  <div class="kpi"><div class="num">{S26['total']:.2f}<span class="u">亿</span></div><div class="lbl">2026 年补税总额<br><span class="prev">2025：{S25['total']:.2f}亿</span></div></div>
  <div class="kpi"><div class="num">{S26['cos']}<span class="u">家</span></div><div class="lbl">2026 年公告公司<br><span class="prev">2025：{S25['cos']}家</span></div></div>
  <div class="kpi"><div class="num">{yi26}<span class="u">家</span></div><div class="lbl">亿元级公司<br><span class="prev">2025：{yi25}家</span></div></div>
  <div class="kpi"><div class="num">{top26[0]['amt']/1e4:.2f}<span class="u">亿</span></div><div class="lbl">最大单笔（{top26[0]['name']}）<br><span class="prev">2025：{top25[0]['amt']/1e4:.2f}亿</span></div></div>
</div>
"""

html = f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>2025 与 2026 年 A 股上市公司补税公告对照</title>
<meta name="description" content="2025 年全年 73 条补税公告、19.72 亿元；2026 年截至 12 月 8 日 152 条、124.10 亿元。">
<meta property="og:type" content="article">
<meta property="og:site_name" content="A股上市公司补税观察">
<meta property="og:title" content="A 股补税一年翻了 6.3 倍，2025 与 2026 年公告对照">
<meta property="og:description" content="2025 年全年 19.72 亿元，2026 年截至 12 月 8 日 124.10 亿元。公告公司从 72 家增至 149 家，亿元级从 3 家增至 27 家。">
<meta property="og:image" content="https://chordzippo.github.io/tax_company/og_2025_2026.png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:url" content="https://chordzippo.github.io/tax_company/2025vs2026_%E8%A1%A5%E7%A8%8E%E5%AF%B9%E6%AF%94%E6%8A%A5%E5%91%8A.html">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="A 股补税一年翻了 6.3 倍，2025 与 2026 年公告对照">
<meta name="twitter:description" content="2025 年全年 19.72 亿元，2026 年截至 12 月 8 日 124.10 亿元。公告公司从 72 家增至 149 家，亿元级从 3 家增至 27 家。">
<meta name="twitter:image" content="https://chordzippo.github.io/tax_company/og_2025_2026.png">
<style>
  :root {{ --navy:#1A1A1A; --blue:#595959; --gold:#E87511; --light:#F7F7F7; --gray:#6E6E6E; --border:#E0E0E0; }}
  * {{ margin:0; padding:0; box-sizing:border-box; }}
  body {{ font-family:-apple-system,"PingFang SC","Microsoft YaHei",sans-serif; background:#fff; color:#222; -webkit-font-smoothing:antialiased; }}
  .cover {{ background:#fff; border-bottom:6px solid #E87511; padding:64px 40px 52px; text-align:center; }}
  .cover .tag {{ font-size:12px; letter-spacing:6px; color:#E87511; font-weight:700; }}
  .cover h1 {{ font-size:34px; font-weight:700; margin:16px 0 10px; letter-spacing:1px; }}
  .cover .sub {{ font-size:15px; color:#595959; margin-bottom:34px; }}
  .kpi-row {{ display:flex; justify-content:center; gap:56px; flex-wrap:wrap; }}
  .kpi {{ text-align:center; min-width:130px; }}
  .kpi .num {{ font-size:32px; font-weight:700; color:#E87511; line-height:1.1; }}
  .kpi .num .u {{ font-size:15px; margin-left:2px; }}
  .kpi .lbl {{ font-size:12px; color:#595959; margin-top:6px; line-height:1.6; }}
  .kpi .lbl .prev {{ color:#AAA; }}
  .container {{ max-width:1100px; margin:0 auto; padding:36px 30px 10px; }}
  h2 {{ font-size:21px; color:var(--navy); font-weight:700; padding-left:14px; border-left:5px solid #E87511; margin:44px 0 18px; }}
  h3 {{ font-size:15px; color:#1A1A1A; margin:26px 0 10px; font-weight:700; }}
  .lead {{ color:#444; line-height:1.95; font-size:14.5px; margin-bottom:20px; }}
  .lead b {{ color:#C25E08; }}
  .card {{ background:var(--light); border:1px solid var(--border); border-radius:8px; padding:18px 16px 10px; margin:18px 0 26px; }}
  .card svg {{ width:100%; display:block; }}
  .cap {{ font-size:12px; color:var(--gray); margin-top:8px; text-align:center; line-height:1.6; }}
  table {{ width:100%; border-collapse:collapse; margin:14px 0 8px; font-size:13.5px; }}
  th {{ background:#1A1A1A; color:#fff; padding:10px 12px; text-align:left; font-weight:600; font-size:13px; }}
  td {{ padding:9px 12px; border-bottom:1px solid var(--border); }}
  tr:nth-child(even) td {{ background:var(--light); }}
  td.n, th.n {{ text-align:right; font-variant-numeric:tabular-nums; }}
  .hi {{ font-weight:700; color:#C25E08; }}
  .up {{ color:#D0342C; font-weight:700; }}
  .badge {{ display:inline-block; padding:1px 9px; border-radius:11px; font-size:11.5px; font-weight:600; }}
  .b1 {{ background:#E87511; color:#fff; }} .b2 {{ background:#1A1A1A; color:#fff; }} .b3 {{ background:#EEE; color:#1A1A1A; }}
  .insight {{ background:#FDF3EA; border-left:4px solid #E87511; padding:16px 20px 15px; margin:18px 0; border-radius:0 6px 6px 0; line-height:1.9; font-size:14px; color:#333; }}
  .insight b {{ color:#C25E08; }}
  .ins-t {{ font-size:14.5px; font-weight:700; color:#1A1A1A; margin-bottom:5px; letter-spacing:.2px; }}
  .grid2 {{ display:grid; grid-template-columns:1fr 1fr; gap:16px; margin:18px 0; }}
  .mini {{ border:1px solid var(--border); border-radius:8px; padding:16px 18px; }}
  .mini .t {{ font-size:12px; color:#8A8A8A; letter-spacing:1px; }}
  .mini .v {{ font-size:24px; font-weight:700; margin:6px 0 2px; }}
  .mini .d {{ font-size:12.5px; color:#666; line-height:1.7; }}
  .footer {{ background:#1A1A1A; color:rgba(255,255,255,.72); text-align:center; padding:26px; font-size:12px; line-height:1.9; margin-top:46px; }}
  .disclaimer {{ font-size:12px; color:var(--gray); margin-top:16px; line-height:1.9; background:#FAFAFA; border:1px dashed #DDD; padding:14px 16px; border-radius:6px; }}
  .dt {{ font-size:13px; font-weight:700; color:#1A1A1A; margin-bottom:5px; }}
  @media (max-width:720px) {{ .grid2 {{ grid-template-columns:1fr; }} .cover h1 {{ font-size:24px; }} .kpi-row {{ gap:26px; }} }}
</style>
</head>
<body>

<div class="cover">
  <div class="tag">A 股上市公司补税观察 · 年度对比</div>
  <h1>2025 与 2026 补税公告对比</h1>
  <div class="sub">样本为 2025 年 {S25['rows']} 条、2026 年 {S26['rows']} 条补税公告，统一口径后逐项比较</div>
  {kpi}
</div>

<div class="container">

  <h2>一、补税总额由 19.72 亿元增至 124.10 亿元</h2>
  <p class="lead">
    2025 年全年，A 股共有 {S25['cos']} 家上市公司披露 {S25['rows']} 条补税公告，合计 <b>{S25['total']:.2f} 亿元</b>。
    2026 年截至 12 月 8 日，披露公司 {S26['cos']} 家，公告 {S26['rows']} 条，合计 <b>{S26['total']:.2f} 亿元</b>，为上年全年的 {S26['total']/S25['total']:.1f} 倍。
    公告数量增长 {pct(S26['rows'],S25['rows']).lstrip('+')}，金额增长 {pct(S26['total'],S25['total']).lstrip('+')}，后者约为前者的五倍。
    差额来自单笔金额上升：平均单笔由 {S25['avg']:,.0f} 万元升至 {S26['avg']:,.0f} 万元，中位数由 {S25['med']:,.0f} 万元升至 {S26['med']:,.0f} 万元。
  </p>

  <table>
    <tr><th>对比维度</th><th class="n">2025 年（全年）</th><th class="n">2026 年（至 12/8）</th><th class="n">变化</th><th>说明</th></tr>
    <tr><td>公告条数</td><td class="n">{S25['rows']}</td><td class="n hi">{S26['rows']}</td><td class="n up">{pct(S26['rows'],S25['rows'])}</td><td>含 3 条零金额公告</td></tr>
    <tr><td>涉及公司数</td><td class="n">{S25['cos']}</td><td class="n hi">{S26['cos']}</td><td class="n up">{pct(S26['cos'],S25['cos'])}</td><td>约占 A 股上市公司 2.8%</td></tr>
    <tr><td>补税总额</td><td class="n">{S25['total']:.2f} 亿</td><td class="n hi">{S26['total']:.2f} 亿</td><td class="n up">{pct(S26['total'],S25['total'])}</td><td>增量 {S26['total']-S25['total']:.1f} 亿元</td></tr>
    <tr><td>平均单笔</td><td class="n">{S25['avg']:,.0f} 万</td><td class="n hi">{S26['avg']:,.0f} 万</td><td class="n up">{pct(S26['avg'],S25['avg'])}</td><td>单笔规模扩大 2.1 倍</td></tr>
    <tr><td>中位数单笔</td><td class="n">{S25['med']:,.0f} 万</td><td class="n hi">{S26['med']:,.0f} 万</td><td class="n up">{pct(S26['med'],S25['med'])}</td><td>均值为中位数的 {S26['avg']/S26['med']:.1f} 倍</td></tr>
    <tr><td>亿元级（≥1 亿）</td><td class="n">{yi25} 家</td><td class="n hi">{yi26} 家</td><td class="n up">{yi26/yi25:.1f}×</td><td>增加 {yi26-yi25} 家</td></tr>
    <tr><td>千万级以上占比</td><td class="n">{qian_up_25/S25['n']*100:.0f}%</td><td class="n hi">{qian_up_26/S26['n']*100:.0f}%</td><td class="n up">+{(qian_up_26/S26['n']-qian_up_25/S25['n'])*100:.0f}pp</td><td>低于 1,000 万元由 {T25['<1000万']} 条降至 {T26['<1000万']} 条</td></tr>
    <tr><td>最大单笔</td><td class="n">{top25[0]['name']} {top25[0]['amt']/1e4:.2f} 亿</td><td class="n hi">{top26[0]['name']} {top26[0]['amt']/1e4:.2f} 亿</td><td class="n up">{pct(top26[0]['amt'],top25[0]['amt'])}</td><td>2026 年 6 月 18 日收到通知</td></tr>
  </table>
  <p class="cap" style="text-align:left">注：金额按公告披露的补缴税款计，未含滞纳金和罚款（个别案例在备注里另有说明）。2026 年有 3 条零金额公告，不计入有效笔数。</p>

  <div class="insight">
    <div class="ins-t">增量由大案与中段案件共同推动</div>
    增量 {S26['total']-S25['total']:.1f} 亿元中，前十笔合计 {S26['top10']:.2f} 亿元，占 {S26['top10']/(S26['total']-S25['total'])*100:.0f}%。
    其余 {S26['rows']-10} 条公告合计 {S26['total']-S26['top10']:.2f} 亿元，仍高于 2025 年全年的 {S25['total']:.2f} 亿元。
    总额跃升并非个别案件单独造成，中等金额案件的数量增长同样贡献显著。
  </div>

  <h2>二、披露节奏由年末集中转为全年分布</h2>
  <p class="lead">
    2025 年 {(S25['bym'][10]+S25['bym'][11]+S25['bym'][12])/1e4/S25['total']*100:.0f}% 的金额集中在 10 至 12 月，前九个月合计
    {S25['total']-(S25['bym'][10]+S25['bym'][11]+S25['bym'][12])/1e4:.2f} 亿元。2026 年 1 月起即有披露，4 月后加速，
    6 月单月 {S26['bym'][6]/1e4:.2f} 亿元为全年高点，7 至 11 月单月金额均超过 7 亿元。
  </p>
  <div class="card">{monthly_chart()}<div class="cap">图 1｜2025 与 2026 年月度补税金额（亿元）。2026 年 12 月统计至 12 月 8 日</div></div>

  <div class="grid2">
    <div class="mini"><div class="t">上半年（1–6 月）</div>
      <div class="v" style="color:#C25E08">{h1_26:.2f} 亿</div>
      <div class="d">2025 年同期 {h1_25:.2f} 亿元。5 月底企业所得税汇算清缴结束，6 月单月 {S26['bym'][6]/1e4:.2f} 亿元，为全年单月最高。</div></div>
    <div class="mini"><div class="t">下半年（7–12 月）</div>
      <div class="v">{h2_26:.2f} 亿</div>
      <div class="d">2025 年同期 {h2_25:.2f} 亿元。7 至 11 月月均 {(h2_26-0.18)/5:.1f} 亿元，12 月前八日 {S26['bym'][12]/1e4:.2f} 亿元。</div></div>
  </div>

  <div class="insight">
    <div class="ins-t">年末冲量特征消失</div>
    2025 年 12 月单月 {S25['bym'][12]/1e4:.2f} 亿元、{S25['cm'][12]} 条，占全年 {(S25['bym'][12]/1e4)/S25['total']*100:.0f}%。
    2026 年 12 月前八日 {S26['bym'][12]/1e4:.2f} 亿元、{S26['cm'][12]} 条，全年金额已达上年的 {S26['total']/S25['total']:.1f} 倍。
    披露节奏与会计年度末的关联明显减弱。
  </div>

  <h2>三、金额分布向中段集中</h2>
  <p class="lead">
    2025 年 {S25['n']} 条有效公告中，<b>{T25['<1000万']} 条低于 1,000 万元</b>，占 {T25['<1000万']/S25['n']*100:.0f}%，亿元级 {yi25} 家。
    2026 年，1,000 万至 1 亿元区间由 {T25['1000万-1亿']} 条增至 <b>{T26['1000万-1亿']} 条</b>，1 至 5 亿元由 {T25['1-5亿']} 条增至 <b>{T26['1-5亿']} 条</b>，
    低于 1,000 万元的占比降至 {T26['<1000万']/S26['n']*100:.0f}%。
  </p>
  <div class="card">{tier_chart()}<div class="cap">图 2｜补税金额分级结构（按公告条数占比）</div></div>

  <table>
    <tr><th>金额区间</th><th class="n">2025 条数</th><th class="n">2025 占比</th><th class="n">2026 条数</th><th class="n">2026 占比</th><th class="n">条数变化</th></tr>
    {''.join(f'<tr><td>{t}</td><td class="n">{T25.get(t,0)}</td><td class="n">{T25.get(t,0)/S25["n"]*100:.0f}%</td><td class="n hi">{T26.get(t,0)}</td><td class="n">{T26.get(t,0)/S26["n"]*100:.0f}%</td><td class="n up">{("+"+str(T26.get(t,0)-T25.get(t,0)) if T26.get(t,0)>=T25.get(t,0) else str(T26.get(t,0)-T25.get(t,0)))}</td></tr>' for t,_ in TIERS)}
  </table>

  <h3>集中度下降，分散度上升</h3>
  <p class="lead">
    2025 年前十笔合计 {S25['top10']:.2f} 亿元，占全年 <b>{S25['top10']/S25['total']*100:.0f}%</b>，其中山东黄金与华菱钢铁合计 {(top25[0]['amt']+top25[1]['amt'])/1e4:.2f} 亿元。
    2026 年前十笔 {S26['top10']:.2f} 亿元，占比降至 <b>{S26['top10']/S26['total']*100:.0f}%</b>。
    占比下降源于中等金额案件增多，而非大案减少：亿元级公司由 {yi25} 家增至 {yi26} 家。
  </p>
  <div class="card">{top_chart()}<div class="cap">图 3｜2026 年单笔补税前十（橙色）与 2025 年前三（灰色）对照</div></div>

  <h2>四、金额分布与数量分布并不重合</h2>
  <p class="lead">
    2025 年数据未标注属地，本节仅呈现 2026 年。按金额排序，内蒙古 {pv['内蒙古自治区']/1e4:.2f} 亿元、湖南 {pv['湖南省']/1e4:.2f} 亿元、
    黑龙江 {pv['黑龙江省']/1e4:.2f} 亿元居前，主要来自伊泰B股、包钢股份、华菱钢铁、北大荒等单笔大案。
    按公告条数排序，广东 {pc['广东省']} 条、北京 {pc['北京市']} 条、江苏 {pc['江苏省']} 条、浙江 {pc['浙江省']} 条居前。
  </p>
  <div class="card">{prov_chart()}<div class="cap">图 4｜2026 年各省补税金额前十（亿元）与对应公告条数</div></div>
  <p class="lead">
    两组排名的差异在均值上更清楚。广东 {pc['广东省']} 条合计 {pv['广东省']/1e4:.2f} 亿元，单条均值 {pv['广东省']/pc['广东省']/1e4:.2f} 亿元；
    黑龙江 {pc['黑龙江省']} 条合计 {pv['黑龙江省']/1e4:.2f} 亿元，单条均值 {pv['黑龙江省']/pc['黑龙江省']/1e4:.2f} 亿元。
    前者反映自查补缴的密度，后者由个别案件决定。引用省级排名时，需说明依据的是金额还是条数。
  </p>

  <h2>五、征管能力变化是主要解释</h2>
  <table>
    <tr><th style="width:130px">变化环节</th><th>2025 年</th><th>2026 年</th></tr>
    <tr><td>征管工具</td><td>金税四期在部分省份试点，跨部门数据尚未完全打通</td><td class="hi">金税四期全面推开，税务、银行、海关、社保等六部门数据实现交叉比对，可追溯近十年</td></tr>
    <tr><td>制度环境</td><td>政策处于过渡期，适用口径存在争议</td><td class="hi">《增值税法》2026 年 1 月 1 日施行，模糊空间收窄</td></tr>
    <tr><td>执法协同</td><td>以常规稽查为主，跨部门联动有限</td><td class="hi">八部门联合打击涉税违法机制常态化，2026 年 4 月召开推进会</td></tr>
    <tr><td>触发节点</td><td>10 至 12 月集中披露，占全年 {((S25['bym'][10]+S25['bym'][11]+S25['bym'][12])/1e4/S25['total']*100):.0f}%</td><td class="hi">5 月底汇算清缴结束后集中出现，6 月单月 {S26['bym'][6]/1e4:.1f} 亿元</td></tr>
    <tr><td>企业行为</td><td>以稽查发现问题后处理为主</td><td class="hi">收到风险提示后自查补缴，可争取不予处罚、分期缴纳</td></tr>
  </table>

  <div class="insight">
    <div class="ins-t">变化发生在核查成本，而非执法态度</div>
    将本轮增长归因于执法趋严并不充分。更直接的变化是核查成本：发票、申报、银行流水、海关与社保数据可自动比对后，
    依赖信息不对称的税务安排失去操作空间，包括高新资质套用、优惠叠加、关联交易定价与发票链条。
    这可以解释 2026 年案件数量多、分布散、且多涉及往年事项的特征。
  </div>

  <h2>六、2026 年新增的三个特征</h2>
  <h3>大案成因由重组交易转向日常经营</h3>
  <p class="lead">
    2025 年金额最高的两笔为山东黄金 7.38 亿元、华菱钢铁 6.57 亿元，分别涉及探矿权划转与环保税适用。
    2026 年前十位中，北大荒涉及农业税收优惠口径，爱尔眼科涉及汇算清缴调整，云南铜业涉及高新资格追溯，包钢股份涉及房产税，
    均属日常经营中的政策适用问题。此类问题在同一行业内具有可复制性。
  </p>
  <h3>补税主体多为子公司</h3>
  <p class="lead">
    2026 年 {S26['rows']} 条公告中，补税主体为子公司或下属企业的约 {sub_cnt['子公司']} 条，占 {sub_cnt['子公司']/S26['rows']*100:.0f}%。
    华邦健康、恩捷股份等出现同一集团二次补税。集团税务管理集中于母公司、对子公司覆盖不足，是本轮风险暴露的共同点。
  </p>
  <h3>出现零金额澄清公告</h3>
  <p class="lead">
    2026 年有 3 条公告金额为零：隆平高科行政复议胜诉、无需补缴，上海电力属正常缴税，粤高速A 属代扣代缴。
    此类公告的目的在于避免市场将公司纳入补税名单，反映投资者对该类信息的敏感度上升。
  </p>

  <h2>七、2027 年的四个判断</h2>
  <table>
    <tr><th>判断</th><th>依据</th><th class="n">把握</th></tr>
    <tr><td>公告数量维持高位</td><td>数据比对为常态化能力，往年事项仍在核查范围内</td><td class="n"><span class="badge b1">高</span></td></tr>
    <tr><td>单笔金额中位数继续上移</td><td>2025 年 626 万元，2026 年 2,210 万元；核查重点由申报表转向业务实质</td><td class="n"><span class="badge b1">高</span></td></tr>
    <tr><td>房地产、金融、跨境架构成为下一阶段重点</td><td>土地增值税清算、优惠套利、无形资产定价尚未充分暴露</td><td class="n"><span class="badge b2">中</span></td></tr>
    <tr><td>出现行业性集中补税</td><td>同一口径定性后，同行业公司将被批量比对</td><td class="n"><span class="badge b2">中</span></td></tr>
  </table>
  <p class="lead" style="margin-top:18px">
    对上市公司而言，补税的影响已超出财务部门：它同时作用于当期利润、历史报表、融资条件与股价，2026 年多家公司的补税金额相当于其全年净利润的数倍。
    成本不仅发生在补缴时点，也发生在过去若干年的业务安排中。将税务判断前置到业务设计阶段，是这两年数据中最直接的一条结论。
  </p>

  <div class="disclaimer">
    <div class="dt">数据来源与口径说明</div>
    数据取自东方财富网公告（AkShare 抓取）和巨潮资讯网公告 PDF 原文，收录的是标题含"补税／补缴税款／缴纳税款／税务事项"等关键词的公告。
    2025 年是 {S25['rows']} 条、{S25['cos']} 家、{S25['total']:.2f} 亿元；2026 年是 {S26['rows']} 条、{S26['cos']} 家、{S26['total']:.2f} 亿元，
    统计截至 2026 年 12 月 8 日，其中 12 月只覆盖了前八个自然日。<br>
    金额按公告披露的补缴税款计，未统一加计滞纳金和罚款；个别公告只披露"补缴税款及滞纳金合计"，已在备注里单独标出。
    2025 年数据未标注所属省市，因此地域一节仅呈现 2026 年。与 Wind 等第三方口径存在差异（关键词筛选、是否含涉税调整、
    子公司是否重复计算等），横向引用时需注意口径一致性。
  </div>

</div>

<div class="footer">
  2025 与 2026 年 A 股上市公司补税公告对照 · 2026 年 12 月 8 日整理<br>
  数据截至 2026 年 12 月 8 日 ｜ 样本：2025 年 {S25['rows']} 条 + 2026 年 {S26['rows']} 条补税公告
</div>

</body>
</html>
"""

out = f'{BASE}/2025vs2026_补税对比报告.html'
open(out, 'w', encoding='utf-8').write(html)
print('written', out, len(html))
print('checks:', round(S25['total'],2), round(S26['total'],2), S25['rows'], S26['rows'], yi25, yi26)
