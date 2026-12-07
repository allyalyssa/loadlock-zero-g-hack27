import asyncio, json, os, subprocess
from pathlib import Path
import aiohttp, edge_tts, imageio_ffmpeg

VOICE = "en-US-BrianNeural"
RATE = "+12%"
here = Path(__file__).parent
out = here / "audio"
out.mkdir(exist_ok=True)
ffmpeg = imageio_ffmpeg.get_ffmpeg_exe()


async def speak(text, mp3):
    for attempt in range(10):
        try:
            sentences = []
            part = mp3.with_suffix(".part")
            with open(part, "wb") as f:
                async for chunk in edge_tts.Communicate(text, VOICE, rate=RATE, boundary="SentenceBoundary").stream():
                    if chunk["type"] == "audio":
                        f.write(chunk["data"])
                    elif chunk["type"] == "SentenceBoundary":
                        sentences.append(round(chunk["offset"] / 1e7, 3))
            os.replace(part, mp3)
            return sentences
        except (edge_tts.exceptions.NoAudioReceived, edge_tts.exceptions.WebSocketError, aiohttp.ClientError, asyncio.TimeoutError):
            if attempt == 9:
                raise
            print("retry", attempt + 1, flush=True)
            await asyncio.sleep(4 + 4 * attempt)


async def main():
    items = json.loads((here / "narration.json").read_text(encoding="utf-8"))
    for item in items:
        mp3 = out / f"{item['id']}.mp3"
        wav = out / f"{item['id']}.wav"
        meta = out / f"{item['id']}.json"
        if meta.exists() and wav.exists():
            cached = json.loads(meta.read_text(encoding="utf-8"))
            if (cached["text"], cached.get("voice"), cached.get("rate")) == (item["text"], VOICE, RATE):
                item.update(sentences=cached["sentences"], seconds=cached["seconds"])
                print(item["id"], "cached", item["seconds"], item["sentences"])
                continue
        item["sentences"] = await speak(item["text"], mp3)
        subprocess.run([ffmpeg, "-y", "-loglevel", "error", "-i", str(mp3), "-ar", "48000", "-ac", "2", str(wav)], check=True)
        info = subprocess.run([ffmpeg, "-i", str(wav)], capture_output=True, text=True).stderr
        h, m, s = info.split("Duration: ")[1].split(",")[0].split(":")
        item["seconds"] = round(int(h) * 3600 + int(m) * 60 + float(s), 3)
        meta.write_text(json.dumps({"voice": VOICE, "rate": RATE, **{k: item[k] for k in ("text", "sentences", "seconds")}}), encoding="utf-8")
        print(item["id"], item["seconds"], item["sentences"], flush=True)
        await asyncio.sleep(3)
    (here / "timing.json").write_text(json.dumps(items, indent=1), encoding="utf-8")
    print("total", round(sum(i["seconds"] for i in items), 2))

asyncio.run(main())
