"""
用Playwright截图7月卡片HTML
"""
import asyncio
from playwright.async_api import async_playwright
import os

HTML_DIR = '/Users/datamine/Desktop/个人web/july_cards'
OUTPUT_DIR = '/Users/datamine/Desktop/个人web/july_cards'

async def screenshot_all():
    async with async_playwright() as p:
        browser = await p.chromium.launch()
        page = await browser.new_page(viewport={'width': 480, 'height': 900})
        
        for fname in sorted(os.listdir(HTML_DIR)):
            if not fname.endswith('.html'):
                continue
            
            code = fname.split('_')[0]
            name = fname.replace('.html', '').split('_', 1)[1]
            filepath = f'file://{HTML_DIR}/{fname}'
            outpath = f'{OUTPUT_DIR}/{code}_{name}.png'
            
            await page.goto(filepath, wait_until='networkidle')
            await asyncio.sleep(0.5)
            
            # Get actual content height
            height = await page.evaluate('document.body.scrollHeight')
            await page.set_viewport_size({'width': 480, 'height': height + 40})
            
            await page.screenshot(path=outpath, full_page=True)
            print(f'✅ {code}_{name}.png ({height}px)')
        
        await browser.close()

asyncio.run(screenshot_all())
print('全部截图完成')
