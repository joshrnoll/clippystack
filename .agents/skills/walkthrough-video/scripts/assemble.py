#!/usr/bin/env python3
"""Cut a recorded walkthrough to its cues and add narration, captions, and chapters.

Usage: assemble.py WORK_DIR OUT.mp4

Reads WORK_DIR/cues.json (from narrate.py) and WORK_DIR/recording.json (from
recorder.mjs). A silent wait longer than MAX_WAIT seconds, after a cue's
narration ends and before its actions finish, plays fast so it lasts MAX_WAIT.
Writes OUT.mp4 with chapters from cues that set "chapter", and OUT.srt beside it.
Exits without writing if the frames are smaller than the page's device scale.
Needs ffmpeg and ffprobe on PATH.
"""
import json
import subprocess
import sys
import wave
from pathlib import Path

MAX_WAIT = 1.0
LEAD = 0.3


def srt_time(t):
    ms = round(t * 1000)
    return f"{ms // 3600000:02}:{ms // 60000 % 60:02}:{ms // 1000 % 60:02},{ms % 1000:03}"


def main(work, out):
    work, out = Path(work).resolve(), Path(out).resolve()
    cues = json.loads((work / "cues.json").read_text())["cues"]
    rec = json.loads((work / "recording.json").read_text())
    log, frames = rec["cues"], rec["frames"]
    probe = ["ffprobe", "-v", "error", "-show_entries", "stream=width,height", "-of", "csv=p=0", str(work / frames[0]["f"])]
    size = [int(n) for n in subprocess.run(probe, capture_output=True, text=True, check=True).stdout.split(",")]
    if size != rec["size"]:
        sys.exit(f"frames are {size[0]}x{size[1]}, not {rec['size'][0]}x{rec['size'][1]}. "
                 "Launch Chromium with --force-device-scale-factor=2 and record again.")
    t0, t_end = log[0]["start"] - LEAD, log[-1]["end"]
    waits = [(c["spokenEnd"], c["done"]) for c in log if c["done"] - c["spokenEnd"] > MAX_WAIT]

    def at(t):
        x = t - t0
        for a, b in waits:
            if t > a:
                x -= (min(t, b) - a) * (1 - MAX_WAIT / (b - a))
        return x

    shown = [f for f in frames if f["t"] <= t0][-1:] + [f for f in frames if t0 < f["t"] < t_end]
    if not shown:
        sys.exit("recording.json has no frames inside the cues")
    times = [max(f["t"], t0) for f in shown] + [t_end]
    with open(work / "frames.ffconcat", "w") as fh:
        fh.write("ffconcat version 1.0\n")
        for f, a, b in zip(shown, times, times[1:]):
            fh.write(f"file '{work / f['f']}'\nduration {at(b) - at(a):.4f}\n")

    total = at(t_end)
    voiced = all("clip" in c for c in cues)
    if voiced:
        with wave.open(str(work / cues[0]["clip"])) as w:
            rate = w.getframerate()
        track = bytearray(round(total * rate) * 2)
        for c, r in zip(cues, log):
            with wave.open(str(work / c["clip"])) as w:
                pcm = w.readframes(w.getnframes())
            pos = round(at(r["start"]) * rate) * 2
            track[pos : pos + len(pcm)] = pcm[: len(track) - pos]
        with wave.open(str(work / "narration.wav"), "wb") as w:
            w.setnchannels(1)
            w.setsampwidth(2)
            w.setframerate(rate)
            w.writeframes(bytes(track))

    srt = out.with_suffix(".srt")
    srt.write_text("".join(
        f"{i}\n{srt_time(at(r['start']))} --> {srt_time(at(r['start']) + c['seconds'])}\n{c['text']}\n\n"
        for i, (c, r) in enumerate(zip(cues, log), 1)
    ))

    marks = [(at(r["start"]) if i else 0.0, c["chapter"]) for i, (c, r) in enumerate(zip(cues, log)) if c.get("chapter")]
    meta = work / "chapters.ffmeta"
    meta.write_text(";FFMETADATA1\n" + "".join(
        f"[CHAPTER]\nTIMEBASE=1/1000\nSTART={round(s * 1000)}\nEND={round(e * 1000)}\ntitle={title}\n"
        for (s, title), e in zip(marks, [m[0] for m in marks[1:]] + [total])
    ))

    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(work / "frames.ffconcat")]
    if voiced:
        cmd += ["-i", str(work / "narration.wav")]
    cmd += ["-f", "ffmetadata", "-i", str(meta), "-map", "0:v"]
    if voiced:
        cmd += ["-map", "1:a", "-af", "loudnorm=I=-16:TP=-1.5", "-c:a", "aac", "-b:a", "160k"]
    cmd += ["-map_chapters", "2" if voiced else "1",
            "-vf", "fps=30,scale=trunc(iw/2)*2:trunc(ih/2)*2,format=yuv420p",
            "-c:v", "libx264", "-crf", "20", "-preset", "medium", "-t", f"{total:.3f}",
            "-movflags", "+faststart", str(out)]
    subprocess.run(cmd, check=True)
    for s, title in marks:
        print(f"{int(s // 60)}:{int(s % 60):02} {title}")
    print(f"{out} ({total:.1f}s)\n{srt}")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    main(*sys.argv[1:])
