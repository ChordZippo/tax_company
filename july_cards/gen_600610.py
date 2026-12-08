"""
生成600610中毅达的竖版信息卡片
"""
import os

html = '''<!DOCTYPE html>
<html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<style>
*{margin:0;padding:0;box-sizing:border-box}
body{font-family:-apple-system,'PingFang SC','Microsoft YaHei',sans-serif;background:linear-gradient(135deg,#1a1a2e,#16213e);color:#e0e0e0;width:480px;padding:24px}
.card{background:rgba(255,255,255,0.06);border:1px solid rgba(255,255,255,0.1);border-radius:16px;padding:24px;margin-bottom:16px}
.badge{display:inline-block;padding:4px 10px;border-radius:20px;font-size:12px;font-weight:600}
.badge-orange{background:rgba(255,152,0,0.2);color:#ff9800}
.header{text-align:center;margin-bottom:20px}
.title{font-size:24px;font-weight:700;color:#fff;margin-bottom:4px}
.subtitle{font-size:13px;color:#999}
.amount-box{background:rgba(255,67,67,0.1);border:1px solid rgba(255,67,67,0.3);border-radius:12px;padding:16px;text-align:center;margin-bottom:16px}
.amount-value{font-size:36px;font-weight:800;color:#ff6b6b}
.amount-unit{font-size:14px;color:#ccc}
.row{display:flex;gap:12px;margin-bottom:12px}
.col{flex:1;background:rgba(255,255,255,0.04);border-radius:10px;padding:12px}
.label{font-size:11px;color:#888;margin-bottom:4px;text-transform:uppercase;letter-spacing:.5px}
.value{font-size:14px;color:#e0e0e0;line-height:1.4}
.section-title{font-size:16px;font-weight:700;color:#4fc3f7;margin:16px 0 8px}
.section-text{font-size:13px;color:#bbb;line-height:1.6;margin-bottom:12px}
.divider{height:1px;background:rgba(255,255,255,0.08);margin:16px 0}
.footer{text-align:center;font-size:10px;color:#666;margin-top:12px}
.highlight{color:#ff6b6b;font-weight:600}
.highlight-blue{color:#4fc3f7;font-weight:600}
</style></head><body>

<div class="header">
    <div class="title">中毅达</div>
    <div class="subtitle">600910 · 贵州中毅达股份有限公司</div>
</div>

<div class="amount-box">
    <div class="amount-value">2,339</div>
    <div class="amount-unit">万元（0.23亿元）</div>
</div>

<div class="row">
    <div class="col">
        <div class="label">📅 公告日期</div>
        <div class="value">2026年7月17日</div>
    </div>
    <div class="col">
        <div class="label">📊 金额级别</div>
        <div class="value"><span class="badge badge-orange">千万级</span></div>
    </div>
</div>

<div class="row">
    <div class="col">
        <div class="label">🏛 涉及主体</div>
        <div class="value">全资子公司<br>赤峰瑞阳化工</div>
    </div>
    <div class="col">
        <div class="label">💰 涉及期间</div>
        <div class="value">2025年度<br>2026年1-4月</div>
    </div>
</div>

<div class="divider"></div>

<div class="section-title">📌 补税原因分析</div>
<div class="section-text">
全资子公司赤峰瑞阳化工有限公司近期实施补缴税款工作，就2025年度及2026年1-4月的税款和滞纳金进行补缴。本次补缴不涉及行政处罚，属于企业主动合规行为。
</div>

<div class="section-title">💼 财务影响</div>
<div class="section-text">
补缴税款2,338.82万元已计入2026年当期损益，将对公司2026年净利润产生一定影响。中毅达此前经历ST和重组，财务基础相对薄弱，2,339万元的补缴金额对公司经营有实质影响，但公司表示不会影响正常经营。
</div>

<div class="divider"></div>

<div class="section-title">📊 2026年补税全景</div>
<div class="section-text">
2026年上半年A股市场迎来"补税风暴"，截至7月21日，已有<span class="highlight-blue">92家</span>公司发布补税公告，涉及总金额约<span class="highlight-blue">83.5亿元</span>。

7月下半月（15-21日）新增2家：<strong>中国一重</strong>（3,366万）和<strong>中毅达</strong>（2,339万），节奏较上半月有所放缓。
</div>

<div class="footer">
    数据来源：巨潮资讯网 / 东方财富网 · 统计时间：2026年1-7月<br>
    仅供参考，不构成投资建议
</div>

</body></html>'''

fpath = '/Users/datamine/Desktop/个人web/july_cards/600610_中毅达.html'
with open(fpath, 'w', encoding='utf-8') as f:
    f.write(html)
print('✅ july_cards/600610_中毅达.html')
