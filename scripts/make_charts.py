"""
为各省补税分析文章生成配套可视化图片（matplotlib）
"""
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.font_manager as fm
import numpy as np

# 中文字体
plt.rcParams['font.sans-serif'] = ['PingFang SC', 'Heiti SC', 'Arial Unicode MS', 'STHeiti']
plt.rcParams['axes.unicode_minus'] = False

# 省份数据（金额亿元, 家数）
provinces = ['湖南','黑龙江','广东','江苏','北京','内蒙古','云南','新疆','山东','安徽',
             '贵州','福建','浙江','重庆','甘肃','四川','上海','湖北','天津','江西']
amounts = [17.80,14.54,7.37,6.70,6.20,6.17,5.88,3.44,3.43,3.01,
           1.92,1.85,1.82,1.68,1.18,0.96,0.81,0.55,0.22,0.03]
counts = [5,2,15,14,8,2,3,2,5,6,4,5,9,4,2,2,3,4,2,1]

# 按金额排序
order = np.argsort(-np.array(amounts))
provinces_s = [provinces[i] for i in order]
amounts_s = [amounts[i] for i in order]
counts_s = [counts[i] for i in order]

# ========== 图1: 各省补税金额柱状图 ==========
fig, ax = plt.subplots(figsize=(12, 7))
colors = plt.cm.Reds(np.linspace(0.3, 1.0, len(provinces_s)))
bars = ax.bar(provinces_s, amounts_s, color=colors, edgecolor='white', linewidth=0.5)
ax.set_title('2026年各省市上市公司补税金额（亿元）', fontsize=16, fontweight='bold', pad=15)
ax.set_ylabel('补税金额（亿元）', fontsize=12)
ax.set_xlabel('省份', fontsize=12)
ax.tick_params(axis='x', rotation=45, labelsize=10)
# 标注数值
for bar, v in zip(bars, amounts_s):
    ax.text(bar.get_x()+bar.get_width()/2, bar.get_height()+0.3, f'{v:.1f}',
            ha='center', va='bottom', fontsize=9, fontweight='bold')
ax.spines['top'].set_visible(False)
ax.spines['right'].set_visible(False)
ax.set_ylim(0, max(amounts_s)*1.1)
plt.tight_layout()
plt.savefig('/Users/datamine/Desktop/个人web/各省补税金额柱状图.png', dpi=150, bbox_inches='tight')
plt.close()

# ========== 图2: 各省补税公司数量柱状图 ==========
fig, ax = plt.subplots(figsize=(12, 6))
c_order = np.argsort(-np.array(counts))
prov_c = [provinces[i] for i in c_order]
cnt_c = [counts[i] for i in c_order]
colors2 = plt.cm.Blues(np.linspace(0.3, 1.0, len(prov_c)))
bars = ax.bar(prov_c, cnt_c, color=colors2, edgecolor='white', linewidth=0.5)
ax.set_title('2026年各省市上市公司补税公司数量（家）', fontsize=16, fontweight='bold', pad=15)
ax.set_ylabel('公司数量（家）', fontsize=12)
ax.tick_params(axis='x', rotation=45, labelsize=10)
for bar, v in zip(bars, cnt_c):
    ax.text(bar.get_x()+bar.get_width()/2, bar.get_height()+0.2, str(v),
            ha='center', va='bottom', fontsize=10, fontweight='bold')
ax.spines['top'].set_visible(False)
ax.spines['right'].set_visible(False)
ax.set_ylim(0, max(cnt_c)*1.15)
plt.tight_layout()
plt.savefig('/Users/datamine/Desktop/个人web/各省补税公司数量柱状图.png', dpi=150, bbox_inches='tight')
plt.close()

# ========== 图3: 金额 vs 数量 散点图 ==========
fig, ax = plt.subplots(figsize=(11, 7))
sizes = np.array(counts)*40+100
sc = ax.scatter(np.array(counts), np.array(amounts), s=sizes, c=amounts, cmap='YlOrRd',
                alpha=0.8, edgecolors='black', linewidth=0.5)
# 标注省份
for i, p in enumerate(provinces):
    ax.annotate(p, (counts[i], amounts[i]), textcoords='offset points',
                xytext=(6, 6), fontsize=9)
ax.set_xlabel('补税公司数量（家）', fontsize=12)
ax.set_ylabel('补税金额（亿元）', fontsize=12)
ax.set_title('2026年各省补税：金额 vs 公司数量', fontsize=16, fontweight='bold', pad=15)
cbar = plt.colorbar(sc)
cbar.set_label('补税金额（亿元）')
ax.spines['top'].set_visible(False)
ax.spines['right'].set_visible(False)
plt.tight_layout()
plt.savefig('/Users/datamine/Desktop/个人web/各省补税金额与数量散点图.png', dpi=150, bbox_inches='tight')
plt.close()

# ========== 图4: 区域占比饼图 ==========
# 区域划分
regions = {'东北':['黑龙江'], '华北':['北京','内蒙古','天津'], '华东':['上海','江苏','浙江','安徽','福建','山东','江西'],
           '华中':['湖南','湖北'], '华南':['广东'], '西南':['云南','贵州','重庆','四川'],
           '西北':['新疆','甘肃']}
region_map = {}
for prov, amt in zip(provinces, amounts):
    for region, plist in regions.items():
        if prov in plist:
            region_map[region] = region_map.get(region, 0) + amt
            break

fig, ax = plt.subplots(figsize=(9, 9))
region_names = list(region_map.keys())
region_vals = list(region_map.values())
wedges, texts, autotexts = ax.pie(region_vals, labels=region_names, autopct='%1.1f%%',
    startangle=90, colors=plt.cm.Set3(np.linspace(0, 1, len(region_names))),
    textprops={'fontsize': 12}, pctdistance=0.75)
for t in autotexts:
    t.set_fontsize(11)
    t.set_fontweight('bold')
ax.set_title('2026年补税金额区域分布', fontsize=16, fontweight='bold', pad=15)
plt.tight_layout()
plt.savefig('/Users/datamine/Desktop/个人web/补税金额区域分布饼图.png', dpi=150, bbox_inches='tight')
plt.close()

print('✅ 已生成4张可视化图片到本地:')
print('  1. 各省补税金额柱状图.png')
print('  2. 各省补税公司数量柱状图.png')
print('  3. 各省补税金额与数量散点图.png')
print('  4. 补税金额区域分布饼图.png')
