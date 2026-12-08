"""
生成完全自包含的补税金额地图HTML（内联ECharts+地图GeoJSON）
"""
import json

# 读取ECharts库和地图数据
with open('/tmp/echarts.min.js', 'r', encoding='utf-8') as f:
    echarts_js = f.read()
with open('/tmp/china_geo.json', 'r', encoding='utf-8') as f:
    china_geo = f.read()

# 省市数据（金额：亿元）
prov_data = [
    ('湖南省', 17.80), ('黑龙江省', 14.54), ('广东省', 7.37), ('江苏省', 6.70),
    ('北京市', 6.20), ('内蒙古自治区', 6.17), ('云南省', 5.88), ('新疆维吾尔自治区', 3.44),
    ('山东省', 3.43), ('安徽省', 3.01), ('贵州省', 1.92), ('福建省', 1.85),
    ('浙江省', 1.82), ('重庆市', 1.68), ('甘肃省', 1.18), ('四川省', 0.96),
    ('上海市', 0.81), ('湖北省', 0.55), ('天津市', 0.22), ('江西省', 0.03),
]
prov_count = {
    '湖南省': 5, '黑龙江省': 2, '广东省': 15, '江苏省': 14, '北京市': 8, '内蒙古自治区': 2,
    '云南省': 3, '新疆维吾尔自治区': 2, '山东省': 5, '安徽省': 6, '贵州省': 4, '福建省': 5,
    '浙江省': 9, '重庆市': 4, '甘肃省': 2, '四川省': 2, '上海市': 3, '湖北省': 4,
    '天津市': 2, '江西省': 1,
}

map_data = [{'name': p, 'value': a} for p, a in prov_data]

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
</head>
<body>
<div class="header">
    <h1>🗺 2026年A股上市公司补税金额地图</h1>
    <p>数据范围：2026年1-8月 · 98家上市公司 · 涉及20个省市</p>
</div>

<div class="stats">
    <div class="stat"><div class="stat-value">98</div><div class="stat-label">补税公司数</div></div>
    <div class="stat"><div class="stat-value">85.6亿</div><div class="stat-label">补税总额</div></div>
    <div class="stat"><div class="stat-value">20</div><div class="stat-label">涉及省市</div></div>
</div>

<div id="chart"></div>

<div class="footer">数据来源：上市公司公告 / 巨潮资讯网 · 金额单位为亿元 · 仅供参考</div>

<script>
{echarts_js}
var chinaMapGeo = {china_geo};
echarts.registerMap('china', chinaMapGeo);

var chart = echarts.init(document.getElementById('chart'));
var mapData = {json.dumps(map_data, ensure_ascii=False)};
var countData = {json.dumps(prov_count, ensure_ascii=False)};

var option = {{
    title: {{ text: '各省市补税金额（亿元）', left: 'center', top: 10, textStyle: {{ color: '#e0e0e0', fontSize: 15 }} }},
    tooltip: {{
        trigger: 'item',
        formatter: function(params) {{
            var cnt = countData[params.name] || 0;
            return '<b>' + params.name + '</b><br/>补税金额：' + params.value + '亿元<br/>补税公司：' + cnt + '家';
        }}
    }},
    visualMap: {{
        min: 0, max: 20, left: 'left', top: 'bottom', text: ['高', '低'], calculable: true,
        inRange: {{ color: ['#e0f3ff', '#4fc3f7', '#ffb74d', '#ff6b6b', '#c62828'] }},
        textStyle: {{ color: '#e0e0e0' }}
    }},
    series: [{{
        name: '补税金额', type: 'map', map: 'china', roam: true,
        label: {{ show: true, fontSize: 9, color: '#333' }},
        itemStyle: {{ borderColor: '#333' }},
        emphasis: {{ label: {{ show: true, fontSize: 11 }}, itemStyle: {{ shadowBlur: 10, shadowColor: 'rgba(0,0,0,0.5)' }} }},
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
import os
size = os.path.getsize(path) / 1024
print(f'✅ 自包含地图已生成: {path} ({size:.0f}KB)')
