    
    if not found:
        print('❌ 未找到')

print('\n=== 完成 ===')
import os
total = len([f for f in os.listdir(SAVE) if f.endswith('.pdf')])
print(f'PDF总数: {total}')
