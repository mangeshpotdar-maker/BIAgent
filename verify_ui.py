import asyncio
from playwright.async_api import async_playwright

async def run():
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        page = await browser.new_page(viewport={"width": 1280, "height": 800})
        await page.goto("http://localhost:3000")
        await page.wait_for_timeout(3000)
        await page.screenshot(path="frontend_verification.png", full_page=True)
        print("✓ Captured frontend verification screenshot to frontend_verification.png")
        await browser.close()

if __name__ == "__main__":
    asyncio.run(run())
