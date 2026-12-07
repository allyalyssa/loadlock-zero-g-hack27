import asyncio
from pathlib import Path

from PIL import Image
from playwright.async_api import async_playwright

HERE = Path(__file__).parent
OUT = HERE / "slides"


async def main():
    OUT.mkdir(exist_ok=True)
    async with async_playwright() as p:
        browser = await p.chromium.launch(channel="msedge")
        page = await browser.new_page(viewport={"width": 1920, "height": 1080}, device_scale_factor=2)
        await page.goto((HERE / "deck.html").as_uri() + "?capture#1")
        await page.wait_for_timeout(800)
        count = await page.evaluate("document.querySelectorAll('.slide').length")
        for n in range(count):
            await page.evaluate(f"show({n})")
            await page.evaluate("seek(12170)")
            await page.screenshot(path=str(OUT / f"LoadLock-slide-{n + 1}.jpg"), type="jpeg", quality=90)
        await browser.close()
    pages = [Image.open(OUT / f"LoadLock-slide-{n + 1}.jpg").convert("RGB").resize((1920, 1080), Image.LANCZOS) for n in range(count)]
    pages[0].save(HERE / "LoadLock-slides.pdf", save_all=True, append_images=pages[1:], resolution=144)


asyncio.run(main())
