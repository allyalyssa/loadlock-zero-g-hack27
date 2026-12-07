import asyncio, sys
from pathlib import Path
from playwright.async_api import async_playwright
from PIL import Image

HERE = Path(__file__).parent
shots = [tuple(map(float, a.split(":"))) for a in sys.argv[2:]]
out = Path(sys.argv[1])


async def main():
    tiles = []
    async with async_playwright() as p:
        browser = await p.chromium.launch(channel="msedge")
        page = await browser.new_page(viewport={"width": 1920, "height": 1080})
        await page.goto((HERE / "deck.html").as_uri() + "?capture#1")
        await page.wait_for_timeout(800)
        for i, (slide, ms) in enumerate(shots):
            await page.evaluate(f"show({int(slide) - 1})")
            await page.evaluate(f"seek({ms})")
            path = HERE / "check" / f"pv_{i}.png"
            await page.screenshot(path=str(path))
            tiles.append(Image.open(path).resize((960, 540)))
        await browser.close()
    cols = 2
    rows = (len(tiles) + 1) // 2
    sheet = Image.new("RGB", (960 * cols, 540 * rows))
    for i, t in enumerate(tiles):
        sheet.paste(t, ((i % cols) * 960, (i // cols) * 540))
    sheet.save(out, quality=85)

asyncio.run(main())
