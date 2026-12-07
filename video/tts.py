import asyncio, json, os, re, subprocess
from pathlib import Path
import aiohttp, edge_tts, imageio_ffmpeg

VOICE = "en-US-BrianNeural"
RATE = "+4%"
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
            if (cached["text"], cached.get("voice"), cached.get("rate"), cached.get("trimmed")) == (item["text"], VOICE, RATE, True):
                item.update(sentences=cached["sentences"], seconds=cached["seconds"])
                print(item["id"], "cached", item["seconds"], item["sentences"])
                continue
        item["sentences"] = await speak(item["text"], mp3)
        probe = subprocess.run([ffmpeg, "-i", str(mp3), "-af", "silencedetect=n=-45dB:d=0.15", "-f", "null", "-"], capture_output=True, text=True).stderr
        h, m, s = probe.split("Duration: ")[1].split(",")[0].split(":")
        length = int(h) * 3600 + int(m) * 60 + float(s)
        marks = [(kind, float(t)) for kind, t in re.findall(r"silence_(start|end): ([0-9.]+)", probe)]
        cut = marks[1][1] - 0.04 if marks[:1] == [("start", 0.0)] else 0.0
        stop = marks[-2][1] + 0.12 if marks and marks[-1][0] == "end" and marks[-1][1] >= length - 0.05 else length
        subprocess.run([ffmpeg, "-y", "-loglevel", "error", "-i", str(mp3), "-ss", f"{cut:.3f}", "-to", f"{stop:.3f}", "-ar", "48000", "-ac", "2", str(wav)], check=True)
        item["sentences"] = [round(max(0.0, t - cut), 3) for t in item["sentences"]]
        item["seconds"] = round(stop - cut, 3)
        meta.write_text(json.dumps({"voice": VOICE, "rate": RATE, "trimmed": True, **{k: item[k] for k in ("text", "sentences", "seconds")}}), encoding="utf-8")
        print(item["id"], item["seconds"], item["sentences"], flush=True)
        await asyncio.sleep(3)
    (here / "timing.json").write_text(json.dumps(items, indent=1), encoding="utf-8")
    print("total", round(sum(i["seconds"] for i in items), 2))

asyncio.run(main())
