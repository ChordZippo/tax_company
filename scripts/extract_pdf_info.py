"""
从2026年PDF中提取补税主体、税种信息
"""
import PyPDF2, os, re, json

PDF_DIR = '/Users/datamine/Desktop/个人web/补税公告PDF'
extracted = {}

for fname in os.listdir(PDF_DIR):
    if not fname.endswith('.pdf') or '2025' in fname:
        continue
    code_match = re.search(r'(\d{6})', fname)
    if not code_match:
        continue
    code = code_match.group(1)
    
    fpath = os.path.join(PDF_DIR, fname)
    try:
        with open(fpath, 'rb') as f:
            reader = PyPDF2.PdfReader(f)
            text = ''
            for page in reader.pages[:4]:
                text += page.extract_text() or ''
        text = text.replace('\n', ' ')
        
        info = {'file': fname}
        
        # 提取上市公司全称（证券简称后的公司名称）
        # 尝试找"股份有限公司"等
        company_m = re.search(r'(?:公司全称|公司名称|\w{2,20}(?:股份有限公司|集团有限公司|股份公司))', text)
        
        # 提取补税主体（子公司/分公司）
        subject = ''
        for kw in ['子公司', '全资子公司', '控股子公司', '孙公司', '分公司']:
            m = re.search(kw + r'([\w（）()·]{2,20}?)(?:有限公司|有限责任公司)', text)
            if m:
                subject = m.group(0)
                break
        
        # 提取税种
        tax_types = []
        for tax in ['企业所得税', '增值税', '消费税', '房产税', '土地增值税', '环保税', '印花税', '附加税', '个人所得税', '契税', '城建税']:
            if tax in text:
                tax_types.append(tax)
        
        # 提取金额
        amount_m = re.search(r'(\d[\d,]*\.?\d*)\s*万', text)
        amount = amount_m.group(1) if amount_m else ''
        
        info['subject'] = subject
        info['tax_types'] = tax_types
        info['amount_text'] = amount
        
        extracted[code] = info
        print(f'{code}: 主体={subject or "未提取"} | 税种={",".join(tax_types) or "未提取"} | 金额={amount}')
    except Exception as e:
        print(f'{code}: 解析失败 {e}')

with open('/tmp/pdf_extracted.json', 'w') as f:
    json.dump(extracted, f, ensure_ascii=False, indent=2)
print(f'\n共解析 {len(extracted)} 个PDF')
