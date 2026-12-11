# /// script
# requires-python = ">=3.10,<3.13"
# dependencies = ["kokoro-onnx>=0.4", "soundfile"]
# ///
"""Voice a walkthrough script locally with Kokoro, one clip per cue.

Usage:
  uv run narrate.py script.json WORK_DIR [--silent]
  uv run narrate.py script.json --phonemes "Upgrade the DI first."

script.json:
  {"voice": "af_heart", "speed": 1.0,
   "pronounce": {"DI": "D-I"},
   "cues": [{"text": "Caption text.", "chapter": "Optional chapter title"}]}

"pronounce" swaps whole words in the spoken text only. Captions keep "text".
Writes WORK_DIR/clips/<hash>.wav and WORK_DIR/cues.json, which records each
cue's spoken length in seconds. --silent skips the voice, times each cue for
reading, and asks the recorder for a shorter hold after each action.
Model files come from $KOKORO_DIR (default ~/.cache/kokoro).
"""
import argparse
import hashlib
import json
import os
import re
import sys
from pathlib import Path

MODEL_URL = "https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0"
MODEL_FILES = ("kokoro-v1.0.onnx", "voices-v1.0.bin")


def load_kokoro():
    model_dir = Path(os.environ.get("KOKORO_DIR", "~/.cache/kokoro")).expanduser()
    missing = [f for f in MODEL_FILES if not (model_dir / f).exists()]
    if missing:
        sys.exit(
            f"Kokoro model files missing from {model_dir}: {', '.join(missing)}\n"
            f"Install them (about 350 MB):\n  mkdir -p {model_dir}\n"
            + "".join(f"  curl -L -o {model_dir / f} {MODEL_URL}/{f}\n" for f in missing)
        )
    from kokoro_onnx import Kokoro

    return Kokoro(str(model_dir / MODEL_FILES[0]), str(model_dir / MODEL_FILES[1]))


def spoken(text, pronounce):
    for word, say in pronounce.items():
        text = re.sub(rf"(?<!\w){re.escape(word)}(?!\w)", say, text)
    return text


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("script")
    ap.add_argument("work_dir", nargs="?")
    ap.add_argument("--silent", action="store_true")
    ap.add_argument("--phonemes")
    args = ap.parse_args()
    spec = json.loads(Path(args.script).read_text())
    pronounce = spec.get("pronounce", {})

    if args.phonemes:
        print(load_kokoro().tokenizer.phonemize(spoken(args.phonemes, pronounce), "en-us"))
        return
    if not args.work_dir:
        ap.error("WORK_DIR is required")

    import numpy as np
    import soundfile as sf

    voice, speed = spec.get("voice", "af_heart"), spec.get("speed", 1.0)
    work = Path(args.work_dir)
    (work / "clips").mkdir(parents=True, exist_ok=True)
    kokoro = None
    cues = []
    for i, cue in enumerate(spec["cues"]):
        words = len(cue["text"].split())
        if args.silent:
            cues.append({**cue, "seconds": round(max(1.0, words / 5), 2)})
            continue
        say = spoken(cue["text"], pronounce)
        name = hashlib.sha1(f"{voice}|{speed}|{say}".encode()).hexdigest()[:16] + ".wav"
        path = work / "clips" / name
        if not path.exists():
            kokoro = kokoro or load_kokoro()
            samples, rate = kokoro.create(say, voice=voice, speed=speed, lang="en-us")
            loud = np.where(np.abs(samples) > 0.01)[0]
            if len(loud):
                samples = samples[max(0, loud[0] - 600) : loud[-1] + 1200]
            sf.write(path, samples, rate, subtype="PCM_16")
        seconds = round(sf.info(path).duration, 3)
        wpm = words / seconds * 60
        flag = "  <- check: speaking rate is off" if not 110 <= wpm <= 220 else ""
        print(f"{i:3} {seconds:5.1f}s {wpm:4.0f} wpm  {say[:60]}{flag}")
        cues.append({**cue, "seconds": seconds, "clip": f"clips/{name}"})
    hold = {"hold": 0.6} if args.silent else {}
    (work / "cues.json").write_text(json.dumps({**hold, "cues": cues}, indent=1))
    print(f"total {sum(c['seconds'] for c in cues):.1f}s across {len(cues)} cues")


if __name__ == "__main__":
    main()
