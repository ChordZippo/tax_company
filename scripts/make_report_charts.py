"""
生成2026补税大数据分析报告配图（基于最新105家/91亿数据）
"""
import json
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from collections import defaultdict
import matplotlib.font_manager as fm

# 中文字体
import matplotlib.font_manager as fm
_cjk = [f for f in ['Hiragino Sans GB', 'Arial Unicode MS', 'Heiti TC', 'Songti SC'] if any(fm.findfont(f, fallback_to_default=False, rebuild_if_missing=False) != f for _ in [0]) or True]
_found = None
for _f in ['Arial Unicode MS', 'Hiragino Sans GB', 'Heiti TC', 'Songti SC', 'Adobe Song Std']:
    try:
        fm.findfont(_f, fallback_to_default=False)
        _found = _f
        break
    except Exception:
        continue
if _found:
    plt.rcParams['font.sans-serif'] = [_found, 'Arial Unicode MS']
else:
    plt.rcParams['font.sans-serif'] = ['Arial Unicode MS']
plt.rcParams['axes.unicode_minus'] = False

data = json.load(open('/Users/datamine/Desktop/个人web/2026年补税公告数据库.json', encoding='utf-8'))

# 修正月份
def norm_month(d):
    d = str(d)
    if '01' in d or d.startswith('2026-01') or '1月' in d and '11' not in d and '10' not in d: return '1月'
    return {'2026-01':'1月','2026-02':'2月','2026-03':'3月','2026-04':'4月','2026-05':'5月','2026-06':'6月','2026-07':'7月','2026-08':'8月'}.get(d[:7], '6月')

months = defaultdict(lambda: [0, 0])
for r in data:
    m = r['公告日期'][:7]
    months[m][0] += 1
    months[m][1] += r['补税金额(万元)']

ORDER = ['2026-01','2026-02','2026-03','2026-04','2026-05','2026-06','2026-07','2026-08']
mlabels = ['1月','2月','3月','4月','5月','6月','7月','8月']
cnts = [months[m][0] for m in ORDER]
amts = [months[m][1]/10000 for m in ORDER]

# === 图1: 各月补税金额与公司数（双轴）===
fig, ax1 = plt.subplots(figsize=(11, 6))
fig.patch.set_facecolor('white')
bars = ax1.bar(mlabels, amts, color='#e57373', alpha=0.85, label='补税金额(亿元)')
ax1.set_ylabel('补税金额（亿元）', fontsize=13)
ax1.set_ylim(0, max(amts)*1.2)
for b, v in zip(bars, amts):
    ax1.text(b.get_x()+b.get_width()/2, v+0.5, f'{v:.1f}', ha='center', fontsize=11, fontweight='bold')
ax2 = ax1.twinx()
ax2.plot(mlabels, cnts, 'o-', color='#4fc3f7', linewidth=2.5, markersize=8, label='公司数(家)')
ax2.set_ylabel('公告公司数（家）', fontsize=13)
ax2.set_ylim(0, max(cnts)*1.35)
for x, v in zip(range(len(mlabels)), cnts):
    ax2.text(x, v+0.8, f'{v}家', ha='center', fontsize=11, color='#0277bd', fontweight='bold')
ax1.set_title('2026年A股上市公司补税公告：各月金额与公司数（1-8月，105家，约91亿元）', fontsize=14, fontweight='bold', pad=14)
plt.tight_layout()
plt.savefig('/Users/datamine/Desktop/个人web/报告配图_各月补税金额与公司数.png', dpi=160)
plt.close()

# === 图2: 金额级别分布（饼图）===
levels = defaultdict(lambda: [0, 0])
for r in data:
    levels[r['金额级别']][0] += 1
    levels[r['金额级别']][1] += r['补税金额(万元)']
fig, ax = plt.subplots(figsize=(9, 6))
fig.patch.set_facecolor('white')
labels = ['亿元级', '千万级', '百万级']
sizes = [levels[l][0] for l in labels]
vals = [levels[l][1]/10000 for l in labels]
colors = ['#e53935', '#ffb74d', '#4fc3f7']
wedges, texts, autotexts = ax.pie(sizes, labels=[f'{l}\n{s}家' for l, s in zip(labels, sizes)],
    autopct='%1.0f%%', colors=colors, startangle=90, textprops={'fontsize': 13},
    wedgeprops={'edgecolor': 'white', 'linewidth': 2})
for t in autotexts: t.set_fontsize(12); t.set_fontweight('bold'); t.set_color('white')
ax.set_title('2026年补税金额级别分布（公司数量）', fontsize=14, fontweight='bold', pad=14)
# 金额注释
note = ' / '.join(f'{l}:{v:.1f}亿' for l, v in zip(labels, vals))
plt.figtext(0.5, 0.02, note, ha='center', fontsize=11, color='#555')
plt.tight_layout()
plt.savefig('/Users/datamine/Desktop/个人web/报告配图_金额级别分布.png', dpi=160)
plt.close()

# === 图3: Top10 公司 ===
top = sorted(data, key=lambda x: -x['补税金额(万元)'])[:10][::-1]
names = [r['证券简称'] for r in top]
vals = [r['补税金额(万元)']/10000 for r in top]
fig, ax = plt.subplots(figsize=(11, 6.5))
fig.patch.set_facecolor('white')
bars = ax.barh(names, vals, color=['#c62828' if v >= 10 else '#e57373' if v >= 5 else '#ffb74d' for v in vals])
for b, v in zip(bars, vals):
    ax.text(v+0.2, b.get_y()+b.get_height()/2, f'{v:.2f}亿', va='center', fontsize=11, fontweight='bold')
ax.set_xlabel('补税金额（亿元）', fontsize=12)
ax.set_title('2026年A股补税金额TOP10公司（截至8月17日）', fontsize=14, fontweight='bold', pad=14)
ax.tick_params(axis='y', labelsize=11)
ax.set_xlim(0, max(vals)*1.15)
plt.tight_layout()
plt.savefig('/Users/datamine/Desktop/个人web/报告配图_Top10公司.png', dpi=160)
plt.close()

# === 图4: 省份分布（横向柱状）===
prov = defaultdict(lambda: [0, 0])
for r in data:
    prov[r['所属省市']][0] += 1
    prov[r['所属省市']][1] += r['补税金额(万元)']
pv = sorted(prov.items(), key=lambda x: -x[1][1])[:10][::-1]
pnames = [p.replace('自治区','').replace('壮族','').replace('维吾尔','').replace('回族','') for p, _ in pv]
pvals = [v[1]/10000 for _, v in pv]
pcnts = [v[0] for _, v in pv]
fig, ax = plt.subplots(figsize=(11, 6.5))
fig.patch.set_facecolor('white')
bars = ax.barh(pnames, pvals, color='#4fc3f7', alpha=0.9)
for b, v, c in zip(bars, pvals, pcnts):
    ax.text(v+0.15, b.get_y()+b.get_height()/2, f'{v:.1f}亿/{c}家', va='center', fontsize=10.5, fontweight='bold')
ax.set_xlabel('补税金额（亿元）', fontsize=12)
ax.set_title('2026年补税金额TOP10省份（亿元/公司数）', fontsize=14, fontweight='bold', pad=14)
ax.tick_params(axis='y', labelsize=11)
ax.set_xlim(0, max(pvals)*1.18)
plt.tight_layout()
plt.savefig('/Users/datamine/Desktop/个人web/报告配图_省份TOP10.png', dpi=160)
plt.close()

# === 图5: KPI总览卡片 ===
fig, ax = plt.subplots(figsize=(12, 3.2))
fig.patch.set_facecolor('#0d1b2a')
ax.axis('off')
cards = [
    ('105', '家公司补税', '#e53935'),
    ('90.8', '亿元总金额', '#ffb74d'),
    ('19', '家亿元级', '#4fc3f7'),
    ('22', '个省市涉及', '#81c784'),
]
x = 0.02
for val, label, color in cards:
    ax.text(x, 0.62, val, fontsize=34, fontweight='bold', color=color, transform=ax.transAxes)
    ax.text(x, 0.28, label, fontsize=15, color='#e0e0e0', transform=ax.transAxes)
    x += 0.24
ax.set_title('2026年1-8月 A股上市公司补税全景', fontsize=16, fontweight='bold', color='white', pad=8)
plt.tight_layout()
plt.savefig('/Users/datamine/Desktop/个人web/报告配图_KPI总览.png', dpi=160, facecolor='#0d1b2a')
plt.close()

print('✅ 5张配图已生成')
