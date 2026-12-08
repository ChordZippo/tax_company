"""
生成7月补税公司竖版卡片 - 单页HTML渲染 + 浏览器截图
"""
import os, json

# 读取数据
with open('/tmp/all_data_clean.json', 'r') as f:
    all_data = json.load(f)

# 2026年整体数据
total_2026 = sum(d['amount'] for d in all_data if d.get('y') == '2026')
count_2026 = len([d for d in all_data if d.get('y') == '2026'])

# 7月公司
july = sorted([d for d in all_data if d.get('y') == '2026' and d.get('m') == '7'],
              key=lambda x: -x['amount'])

HTML_TEMPLATE = """<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<style>
* {{ margin:0; padding:0; box-sizing:border-box; }}
body {{ 
    font-family: -apple-system, 'PingFang SC', 'Microsoft YaHei', sans-serif;
    background: linear-gradient(135deg, #1a1a2e 0%, #16213e 100%);
    color: #e0e0e0; width: 480px; padding: 24px;
}}
.card {{
    background: rgba(255,255,255,0.06);
    border: 1px solid rgba(255,255,255,0.1);
    border-radius: 16px; padding: 24px; margin-bottom: 16px;
    backdrop-filter: blur(10px);
}}
.badge {{
    display: inline-block; padding: 4px 10px; border-radius: 20px;
    font-size: 12px; font-weight: 600;
}}
.badge-red {{ background: rgba(255,67,67,0.2); color: #ff4343; }}
.badge-orange {{ background: rgba(255,152,0,0.2); color: #ff9800; }}
.badge-blue {{ background: rgba(33,150,243,0.2); color: #2196f3; }}
.header {{ text-align: center; margin-bottom: 20px; }}
.title {{ font-size: 24px; font-weight: 700; color: #fff; margin-bottom: 4px; }}
.subtitle {{ font-size: 13px; color: #999; }}
.amount-box {{
    background: rgba(255,67,67,0.1); border: 1px solid rgba(255,67,67,0.3);
    border-radius: 12px; padding: 16px; text-align: center; margin-bottom: 16px;
}}
.amount-value {{ font-size: 36px; font-weight: 800; color: #ff6b6b; }}
.amount-unit {{ font-size: 14px; color: #ccc; }}
.row {{ display: flex; gap: 12px; margin-bottom: 12px; }}
.col {{ flex: 1; background: rgba(255,255,255,0.04); border-radius: 10px; padding: 12px; }}
.label {{ font-size: 11px; color: #888; margin-bottom: 4px; text-transform: uppercase; letter-spacing: 0.5px; }}
.value {{ font-size: 14px; color: #e0e0e0; line-height: 1.4; }}
.section-title {{ font-size: 16px; font-weight: 700; color: #4fc3f7; margin: 16px 0 8px; }}
.section-text {{ font-size: 13px; color: #bbb; line-height: 1.6; margin-bottom: 12px; }}
.divider {{ height: 1px; background: rgba(255,255,255,0.08); margin: 16px 0; }}
.footer {{ text-align: center; font-size: 10px; color: #666; margin-top: 12px; }}
.highlight {{ color: #ff6b6b; font-weight: 600; }}
.highlight-blue {{ color: #4fc3f7; font-weight: 600; }}
</style>
</head>
<body>

<div class="header">
    <div class="title">{name}</div>
    <div class="subtitle">{code} · {company_name}</div>
</div>

<div class="amount-box">
    <div class="amount-value">{amount_display}</div>
    <div class="amount-unit">万元（{amount_yi}亿元）</div>
</div>

<div class="row">
    <div class="col">
        <div class="label">📅 公告日期</div>
        <div class="value">{date_display}</div>
    </div>
    <div class="col">
        <div class="label">📊 金额级别</div>
        <div class="value">{level_badge}</div>
    </div>
</div>

<div class="row">
    <div class="col">
        <div class="label">🏛 涉及主体</div>
        <div class="value">{subject}</div>
    </div>
    <div class="col">
        <div class="label">💰 税种</div>
        <div class="value">{tax_type}</div>
    </div>
</div>

<div class="divider"></div>

<div class="section-title">📌 补税原因分析</div>
<div class="section-text">{cause}</div>

<div class="section-title">💼 财务影响</div>
<div class="section-text">{impact}</div>

<div class="divider"></div>

<div class="section-title">📊 2026年补税全景</div>
<div class="section-text">{context}</div>

<div class="footer">
    数据来源：巨潮资讯网 / 东方财富网 · 统计时间：2026年1-7月<br>
    仅供参考，不构成投资建议
</div>

</body>
</html>
"""

# 公司详细信息 - 需要逐个填写
company_details = {
    "600010": {"company_name": "包钢股份（内蒙古包钢钢联股份有限公司）", "subject": "控股子公司\n稀土钢板材公司", "tax_type": "增值税\n附加税\n水利建设基金", "cause": "子公司根据税务部门要求开展自查，对涉税事项进行核实后发现增值税、附加税及水利建设基金申报不合规，需补缴税款及滞纳金。", "impact": "计入2026年当期损益，影响归母净利润约2.34亿元。包钢股份2026Q1已亏损4.63亿元，H1预计盈利2.3-3亿元，补税金额约占H1利润的80%。"},
    "600981": {"company_name": "苏豪汇鸿（江苏苏豪汇鸿集团股份有限公司）", "subject": "多家附属公司", "tax_type": "多种税种", "cause": "多家子公司自查发现税务问题，涉及增值税、企业所得税等多个税种的申报差异。", "impact": "合计2.26亿元，占公司2025年净利润比例较大，对2026年财务表现形成压力。"},
    "688196": {"company_name": "卓越新能（龙岩卓越新能源股份有限公司）", "subject": "全资子公司\n厦门卓越生物质能源", "tax_type": "企业所得税", "cause": "子公司对2022-2024年度所得税纳税额进行自查调整，涉及生物柴油行业税收优惠政策适用范围的重新认定。", "impact": "补缴税款及滞纳金合计4,837万元，已全额缴纳，计入2026年当期损益。公司2025年净利润约1.2亿元，此次补缴约占其40%。"},
    "601956": {"company_name": "东贝集团（湖北东贝机电集团股份有限公司）", "subject": "全资子公司\n东贝铸造", "tax_type": "增值税等", "cause": "子公司根据税务部门要求开展涉税事项自查，发现增值税等税种申报存在差异。", "impact": "补缴税款2,818万元+滞纳金761万元，合计3,580万元。已全额缴纳，计入2026年当期损益。公司2025年归母净利润仅1.8亿元，补税影响显著。"},
    "601106": {"company_name": "中国一重（中国第一重型机械股份公司）", "subject": "全资子公司一重工程技术\n控股子公司一重核电石化", "tax_type": "企业增值税", "cause": "两家子公司自查发现增值税申报存在差异。一重工程技术需补缴1,823.79万元+滞纳金1,332.45万元；一重核电石化需补缴207万元+滞纳金2.38万元。非主观偷漏税，不涉及行政处罚。", "impact": "合计3,365.62万元计入2026年当期损益。公司2026Q1归母净利润约1.8亿元，补税约占季度利润的19%。"},
    "002110": {"company_name": "三钢闽光（福建三钢闽光股份有限公司）", "subject": "三家子公司", "tax_type": "增值税\n附加税", "cause": "三家子公司分别进行税务自查，发现增值税及附加税申报存在差异，涉及税收优惠政策适用问题。", "impact": "合计2,881万元，已缴纳完毕。对公司2026年利润有一定影响。"},
    "600992": {"company_name": "贵绳股份（贵州钢绳股份有限公司）", "subject": "公司本部", "tax_type": "增值税\n附加税", "cause": "公司收到税务部门通知后开展自查，发现2022-2025年期间增值税及附加税申报存在差异。", "impact": "补缴税款1,921万元+滞纳金349万元，合计2,270万元。公司2025年归母净利润约8,500万元，补税约占27%。"},
    "600162": {"company_name": "香江控股（深圳香江控股股份有限公司）", "subject": "公司本部", "tax_type": "滞纳金", "cause": "公司就此前税务事项缴纳滞纳金，涉及历史期间的税款计算差异。", "impact": "1,969万元（仅滞纳金部分），对2026年利润有一定影响。"},
    "688212": {"company_name": "澳华内镜（浙江澳华内镜科技股份有限公司）", "subject": "公司本部", "tax_type": "企业所得税等", "cause": "公司自查发现纳税申报存在差异，需补缴相关税款。", "impact": "补缴税款合计1,217万元，已缴纳完毕，计入2026年当期损益。公司规模较小，影响不容忽视。"},
    "688095": {"company_name": "福昕软件（福建福昕软件开发股份有限公司）", "subject": "公司本部", "tax_type": "涉税事项", "cause": "公司按主管税务部门要求对涉税事项开展自查，发现纳税申报存在差异。", "impact": "补缴税款及滞纳金合计约399万元，金额不大但说明金税四期对IT行业的监管覆盖。"},
    "001236": {"company_name": "弘业期货（弘业期货股份有限公司）", "subject": "公司本部", "tax_type": "房产税", "cause": "自查发现房产税申报存在差异，涉及历史期间的房产税计算问题。", "impact": "补缴房产税及滞纳金172万元，金额较小，对公司财务影响有限。"},
    "300234": {"company_name": "开尔新材（浙江开尔新材料科技股份有限公司）", "subject": "公司本部", "tax_type": "多种税种", "cause": "公司根据税收法律法规要求开展纳税自查，发现相关税种申报存在差异。", "impact": "补缴税款103万元+滞纳金29万元，合计132万元，已全额缴纳，不涉及行政处罚。"},
}

for d in july:
    code = d['code']
    detail = company_details.get(code, {"company_name": d['name'], "subject": "待确认", "tax_type": "待确认", "cause": d.get('note', '待补充'), "impact": "待补充"})
    
    amount_yi = d['amount'] / 10000
    
    # 金额级别
    if d['amount'] >= 10000:
        level_badge = '<span class="badge badge-red">亿元级</span>'
    elif d['amount'] >= 1000:
        level_badge = '<span class="badge badge-orange">千万级</span>'
    else:
        level_badge = '<span class="badge badge-blue">百万级</span>'
    
    # 日期显示
    date_display = f"2026年{d['m']}月{d['date'].split('.')[1] if '.' in d['date'] else d['date']}日"
    
    # 2026年补税全景
    context = f"""2026年上半年A股市场迎来“补税风暴”，截至7月15日，已有<span class="highlight-blue">{count_2026}</span>家公司发布补税公告，涉及总金额约<span class="highlight-blue">{total_2026/10000:.1f}亿元</span>。

主要原因包括：税收优惠政策适用不合规（约40%）、汇算清缴/政策调整（约20%）、金税四期大数据监管下历史问题被追溯（约30%）、其他税务合规问题（约10%）。

7月补税呈加速趋势，单月已有12家公司公告，涉及金额约7.9亿元。其中包钢股份(3.21亿)、苏豪汇鸿(2.26亿)金额较大。"""

    html_content = HTML_TEMPLATE.format(
        name=d['name'],
        code=code,
        company_name=detail['company_name'],
        amount_display=f"{d['amount']:,}",
        amount_yi=f"{amount_yi:.2f}",
        date_display=date_display,
        level_badge=level_badge,
        subject=detail['subject'],
        tax_type=detail['tax_type'],
        cause=detail['cause'],
        impact=detail['impact'],
        context=context
    )
    
    filename = f"/Users/datamine/Desktop/个人web/july_cards/{code}_{d['name']}.html"
    with open(filename, 'w', encoding='utf-8') as f:
        f.write(html_content)
    print(f"✅ {code} {d['name']}.html")

print(f"\n共生成 {len(july)} 个HTML文件")
