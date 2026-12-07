import asyncio
import json
import shutil
from pathlib import Path

from playwright.async_api import async_playwright

HERE = Path(__file__).parent
FRAMES = HERE / "frames"
FPS = 30
LEAD, TAIL = 0.15, 0.25
SPEED = 1.15


async def main():
    items = json.loads((HERE / "timing.json").read_text(encoding="utf-8"))
    for item in items:
        item["lead"], item["tail"] = LEAD, item.get("tail", TAIL)
        item["length"] = round(LEAD + item["seconds"] + item["tail"], 3)
    if FRAMES.exists():
        shutil.rmtree(FRAMES)
    FRAMES.mkdir()
    entries = []
    async with async_playwright() as p:
        browser = await p.chromium.launch(channel="msedge")
        page = await browser.new_page(viewport={"width": 1920, "height": 1080}, device_scale_factor=2)
        await page.goto((HERE / "deck.html").as_uri() + "?capture#1")
        await page.wait_for_timeout(800)
        for item in items:
            await page.evaluate(f"show({item['slide'] - 1})")
            await page.wait_for_timeout(100)
            count = round(item["length"] * FPS)
            for k in range(count):
                await page.evaluate(f"seek({k * 1000 / FPS * item.get('speed', SPEED)})")
                path = FRAMES / f"{item['id']}_{k:04d}.jpg"
                await page.screenshot(path=str(path), type="jpeg", quality=95)
                entries.append((path, 1 / FPS))
        await browser.close()
    concat = ["ffconcat version 1.0"]
    for path, dur in entries:
        concat += [f"file '{path.as_posix()}'", f"duration {dur:.6f}"]
    (HERE / "frames.ffconcat").write_text("\n".join(concat), encoding="utf-8")
    (HERE / "segments.json").write_text(json.dumps(items, indent=1), encoding="utf-8")
    print("frames", len(entries), "video seconds", round(len(entries) / FPS, 2), "audio seconds", round(sum(i["length"] for i in items), 2))


asyncio.run(main())
