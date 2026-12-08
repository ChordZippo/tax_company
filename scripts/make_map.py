"""
生成2026年补税金额地图可视化（ECharts 自包含HTML）
"""
import json

# 按省市汇总数据（金额：万元）
prov_data = [
    ('湖南省', 178000), ('黑龙江省', 145400), ('广东省', 73700), ('江苏省', 67000),
    ('北京市', 62000), ('内蒙古自治区', 61700), ('云南省', 58800), ('新疆维吾尔自治区', 34400),
    ('山东省', 34300), ('安徽省', 30100), ('贵州省', 19200), ('福建省', 18500),
    ('浙江省', 18200), ('重庆市', 16800), ('甘肃省', 11800), ('四川省', 9600),
    ('上海市', 8100), ('湖北省', 5500), ('天津市', 2200), ('江西省', 300),
]

prov_count = {
    '湖南省': 5, '黑龙江省': 2, '广东省': 15, '江苏省': 14, '北京市': 8, '内蒙古自治区': 2,
    '云南省': 3, '新疆维吾尔自治区': 2, '山东省': 5, '安徽省': 6, '贵州省': 4, '福建省': 5,
    '浙江省': 9, '重庆市': 4, '甘肃省': 2, '四川省': 2, '上海市': 3, '湖北省': 4,
    '天津市': 2, '江西省': 1,
}

# ECharts 地图 data
map_data = [{'name': p, 'value': round(a/10000, 2)} for p, a in prov_data]  # 亿元
tooltip_data = [{'name': p, 'value': round(a/10000, 2), 'count': prov_count[p]} for p, a in prov_data]

html = f"""<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>2026年A股补税金额地图</title>
<style>
body {{ font-family: -apple-system,'PingFang SC','Microsoft YaHei',sans-serif; background:#0f1923; color:#e0e0e0; margin:0; padding:0; }}
.header {{ text-align:center; padding:20px; background:linear-gradient(135deg,#1a2735,#0d1b2a); }}
.header h1 {{ margin:0; font-size:22px; color:#fff; }}
.header p {{ margin:6px 0 0; font-size:13px; color:#8899aa; }}
.stats {{ display:flex; justify-content:center; gap:40px; margin:18px 0; flex-wrap:wrap; }}
.stat {{ text-align:center; }}
.stat-value {{ font-size:28px; font-weight:800; color:#ff6b6b; }}
.stat-label {{ font-size:12px; color:#8899aa; }}
#chart {{ width:100%; height:80vh; min-height:500px; }}
.footer {{ text-align:center; font-size:11px; color:#667; padding:15px; }}
</style>
<script src="https://cdn.jsdelivr.net/npm/echarts@5.4.3/dist/echarts.min.js"></script>
<script src="https://cdn.jsdelivr.net/npm/echarts@5.4.3/map/js/china.js"></script>
</head>
<body>
<div class="header">
    <h1>🗺 2026年A股上市公司补税金额地图</h1>
    <p>数据范围：2026年1-8月 · 98家上市公司 · 涉及20个省市</p>
</div>

<div class="stats">
    <div class="stat">
        <div class="stat-value">98</div>
        <div class="stat-label">补税公司数</div>
    </div>
    <div class="stat">
        <div class="stat-value">85.6亿</div>
        <div class="stat-label">补税总额（万元8.56亿→亿元）</div>
    </div>
    <div class="stat">
        <div class="stat-value">20</div>
        <div class="stat-label">涉及省市</div>
    </div>
</div>

<div id="chart"></div>

<div class="footer">
    数据来源：上市公司公告 / 巨潮资讯网 · 金额单位为亿元 · 仅供参考
</div>

<script>
var chart = echarts.init(document.getElementById('chart'));
var mapData = {json.dumps(map_data, ensure_ascii=False)};
var tooltipData = {json.dumps(tooltip_data, ensure_ascii=False)};

var option = {{
    title: {{ text: '各省市补税金额（亿元）', left: 'center', top: 10, textStyle: {{ color: '#e0e0e0', fontSize: 15 }} }},
    tooltip: {{
        trigger: 'item',
        formatter: function(params) {{
            var item = tooltipData.find(function(d) {{ return d.name === params.name; }});
            return '<b>' + params.name + '</b><br/>补税金额：' + params.value + '亿元<br/>补税公司：' + (item ? item.count : 0) + '家';
        }}
    }},
    visualMap: {{
        min: 0,
        max: 20,
        left: 'left',
        top: 'bottom',
        text: ['高', '低'],
        calculable: true,
        inRange: {{
            color: ['#e0f3ff', '#4fc3f7', '#ffb74d', '#ff6b6b', '#c62828']
        }},
        textStyle: {{ color: '#e0e0e0' }}
    }},
    series: [{{
        name: '补税金额',
        type: 'map',
        map: 'china',
        roam: true,
        label: {{ show: true, fontSize: 9, color: '#333' }},
        itemStyle: {{ borderColor: '#333' }},
        emphasis: {{
            label: {{ show: true, fontSize: 11 }},
            itemStyle: {{ shadowBlur: 10, shadowOffsetX: 0, shadowColor: 'rgba(0,0,0,0.5)' }}
        }},
        data: mapData
    }}]
}};

chart.setOption(option);
window.addEventListener('resize', function() {{ chart.resize(); }});
</script>
</body>
</html>"""

path = '/Users/datamine/Desktop/个人web/2026年补税金额地图.html'
with open(path, 'w', encoding='utf-8') as f:
    f.write(html)
print(f'✅ 地图HTML已生成: {path}')
