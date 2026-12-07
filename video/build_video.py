import json
import subprocess
import wave
from pathlib import Path

import imageio_ffmpeg
from PIL import Image

HERE = Path(__file__).parent
RATE, CHANNELS, WIDTH = 48000, 2, 2

items = json.loads((HERE / "segments.json").read_text(encoding="utf-8"))
frames = bytearray()
for item in items:
    with wave.open(str(HERE / "audio" / f"{item['id']}.wav")) as w:
        assert (w.getframerate(), w.getnchannels(), w.getsampwidth()) == (RATE, CHANNELS, WIDTH)
        clip = w.readframes(w.getnframes())
    total = round(item["length"] * RATE)
    lead = round(item["lead"] * RATE)
    body = bytearray(total * CHANNELS * WIDTH)
    start = lead * CHANNELS * WIDTH
    clip = clip[: len(body) - start]
    body[start:start + len(clip)] = clip
    frames += body

out = HERE / "narration-full.wav"
with wave.open(str(out), "wb") as w:
    w.setnchannels(CHANNELS)
    w.setsampwidth(WIDTH)
    w.setframerate(RATE)
    w.writeframes(bytes(frames))
print("audio seconds", len(frames) / (RATE * CHANNELS * WIDTH))

FPS = 30
entries, path = [], None
for line in (HERE / "frames.ffconcat").read_text(encoding="utf-8").splitlines():
    if line.startswith("file "):
        path = line[6:-1]
    elif line.startswith("duration "):
        entries.append((path, float(line.split()[1])))

ffmpeg = imageio_ffmpeg.get_ffmpeg_exe()
cmd = [ffmpeg, "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "3840x2160", "-r", str(FPS), "-i", "-",
       "-i", str(out), "-c:v", "libx264", "-crf", "17", "-preset", "medium", "-pix_fmt", "yuv420p",
       "-c:a", "aac", "-b:a", "160k", "-ac", "2", "-movflags", "+faststart", "-shortest", str(HERE / "LoadLock-demo.mp4")]
proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
total = sum(d for _, d in entries)
count = round(total * FPS)
edge, k, cached, written = entries[0][1], 0, (None, None), 0
for i in range(count):
    t = (i + 0.5) / FPS
    while t >= edge and k + 1 < len(entries):
        k += 1
        edge += entries[k][1]
    src = entries[k][0]
    if cached[0] != src:
        im = Image.open(src).convert("RGB")
        if im.size != (3840, 2160):
            im = im.resize((3840, 2160), Image.LANCZOS)
        cached = (src, im.tobytes())
    proc.stdin.write(cached[1])
    written += 1
proc.stdin.close()
proc.wait()
print("video frames", written, "seconds", written / FPS)
print(HERE / "LoadLock-demo.mp4")
