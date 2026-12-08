"""
为2026年补税表格补充所属省市信息
"""
import json, csv

# 读取现有表格数据
with open('/tmp/all_data_clean.json', 'r') as f:
    all_data = json.load(f)
# 2026部分
data_2026 = [d for d in all_data if d.get('y') == '2026']

# 上市公司所属省市映射（基于注册地）
province_map = {
    '600598': '黑龙江省',
    '000932': '湖南省',
    '300015': '湖南省',
    '000878': '云南省',
    '688235': '北京市',
    '603517': '湖南省',
    '600010': '内蒙古自治区',
    '600256': '新疆维吾尔自治区',
    '002416': '广东省',
    '002128': '内蒙古自治区',
    '600667': '江苏省',
    '600981': '江苏省',
    '600390': '湖南省',
    '600575': '安徽省',
    '002382': '山东省',
    '000032': '广东省',
    '301656': '广东省',
    '301428': '贵州省',
    '002004': '重庆市',
    '688319': '四川省',
    '600703': '福建省',
    '603919': '甘肃省',
    '688234': '山东省',
    '301216': '浙江省',
    '603948': '浙江省',
    '603377': '北京市',
    '600056': '北京市',
    '600284': '上海市',
    '002390': '贵州省',
    '688196': '福建省',
    '002812': '云南省',
    '002171': '安徽省',
    '002192': '广东省',
    '603567': '黑龙江省',
    '603002': '广东省',
    '002552': '山东省',
    '002088': '山东省',
    '601956': '湖北省',
    '002075': '江苏省',
    '002400': '广东省',
    '000552': '甘肃省',
    '300489': '江苏省',
    '002100': '新疆维吾尔自治区',
    '000950': '重庆市',
    '603527': '安徽省',
    '002110': '福建省',
    '603906': '江苏省',
    '600610': '贵州省',
    '600992': '贵州省',
    '603312': '江苏省',
    '688559': '广东省',
    '688488': '江苏省',
    '600162': '广东省',
    '600552': '安徽省',
    '000560': '北京市',
    '002614': '福建省',
    '300238': '广东省',
    '603135': '江苏省',
    '300061': '上海市',
    '600375': '安徽省',
    '600821': '天津市',
    '000153': '安徽省',
    '300569': '山东省',
    '301133': '江苏省',
    '300276': '湖北省',
    '603192': '上海市',
    '688212': '浙江省',
    '300774': '北京市',
    '688513': '四川省',
    '000919': '江苏省',
    '605500': '浙江省',
    '301379': '广东省',
    '301043': '广东省',
    '000931': '北京市',
    '301395': '广东省',
    '600127': '湖南省',
    '600082': '天津市',
    '000565': '重庆市',
    '300466': '江苏省',
    '605318': '浙江省',
    '600518': '广东省',
    '688095': '福建省',
    '000705': '浙江省',
    '301266': '江苏省',
    '002893': '北京市',
    '600293': '湖北省',
    '301581': '江西省',
    '300425': '北京市',
    '300464': '广东省',
    '003040': '湖北省',
    '001236': '江苏省',
    '301201': '浙江省',
    '603988': '江苏省',
    '301198': '浙江省',
    '300234': '浙江省',
}

# 特殊处理没有代码的
no_code_province = {'科迪纳微': '广东省'}

# 读取现有表格（从JSON数据库）
with open('/Users/datamine/Desktop/个人web/2026年补税公告数据库.json', 'r') as f:
    rows = json.load(f)

# 补充省市
for row in rows:
    code = row['证券代码']
    name = row['证券简称']
    if code and code in province_map:
        row['所属省市'] = province_map[code]
    elif name in no_code_province:
        row['所属省市'] = no_code_province[name]
    else:
        row['所属省市'] = ''

# 更新JSON数据库
with open('/Users/datamine/Desktop/个人web/2026年补税公告数据库.json', 'w', encoding='utf-8') as f:
    json.dump(rows, f, ensure_ascii=False, indent=2)

# 更新CSV
csv_path = '/Users/datamine/Desktop/个人web/2026年补税公告明细表.csv'
fieldnames = list(rows[0].keys())
with open(csv_path, 'w', newline='', encoding='utf-8-sig') as f:
    writer = csv.DictWriter(f, fieldnames=fieldnames)
    writer.writeheader()
    writer.writerows(rows)

# 更新Excel
try:
    import openpyxl
    from openpyxl import Workbook
    wb = Workbook()
    ws = wb.active
    ws.title = '2026年补税明细'
    ws.append(fieldnames)
    for row in rows:
        ws.append([row[h] for h in fieldnames])
    for col_idx, h in enumerate(fieldnames, 1):
        ws.column_dimensions[openpyxl.utils.get_column_letter(col_idx)].width = max(20, len(h)*2)
    wb.save('/Users/datamine/Desktop/个人web/2026年补税公告明细表.xlsx')
    print('✅ Excel更新')
except ImportError:
    print('⚠️ openpyxl未安装')

print(f'✅ 共 {len(rows)} 条，已补充省市信息')

# 统计各省份分布
from collections import Counter
province_count = Counter(r['所属省市'] for r in rows if r['所属省市'])
print('\n=== 各省市补税公司数量分布 ===')
for prov, cnt in province_count.most_common():
    print(f'  {prov}: {cnt}家')

# 打印前15条预览
print('\n=== 预览（含省市） ===')
for r in rows[:15]:
    code = r['证券代码']
    name = r['证券简称']
    amt = r['补税金额(万元)']
    prov = r['所属省市']
    print(f'{code} {name} | {prov} | {amt}万')
