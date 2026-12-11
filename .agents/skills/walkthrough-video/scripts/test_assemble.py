"""Tests for assemble.py, run as the command line callers use.

Run: python3 -m unittest discover -s <this directory>
Needs ffmpeg and ffprobe; skipped without them.
"""
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
import wave
from pathlib import Path

SCRIPT = Path(__file__).with_name("assemble.py")
RATE = 24000


@unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"), "needs ffmpeg and ffprobe")
class AssembleTest(unittest.TestCase):
    def setUp(self):
        self.work = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.work)
        (self.work / "frames").mkdir()
        for i, color in enumerate(("red", "blue")):
            subprocess.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i", f"color={color}:size=64x48",
                            "-frames:v", "1", str(self.work / f"frames/{i}.jpg")], check=True)

    def write(self, cues, log, size=(64, 48), voiced=True):
        if voiced:
            (self.work / "clips").mkdir()
            for i, c in enumerate(cues):
                c["clip"] = f"clips/{i}.wav"
                with wave.open(str(self.work / c["clip"]), "wb") as w:
                    w.setnchannels(1)
                    w.setsampwidth(2)
                    w.setframerate(RATE)
                    w.writeframes(b"\x10\x00" * round(c["seconds"] * RATE))
        (self.work / "cues.json").write_text(json.dumps({"cues": cues}))
        frames = [{"f": "frames/0.jpg", "t": 99.0}, {"f": "frames/1.jpg", "t": 104.0}]
        (self.work / "recording.json").write_text(json.dumps({"size": list(size), "frames": frames, "cues": log}))

    def run_assemble(self):
        out = self.work / "out.mp4"
        result = subprocess.run([sys.executable, str(SCRIPT), str(self.work), str(out)], capture_output=True, text=True)
        return result, out

    def duration(self, path):
        probe = ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)]
        return float(subprocess.run(probe, capture_output=True, text=True, check=True).stdout)

    def two_cues(self, wait):
        """Cue 0 speaks for 2 s. Cue 1 speaks for 1 s, then its action runs `wait` s past the speech."""
        cues = [{"text": "First line.", "seconds": 2.0, "chapter": "Start"},
                {"text": "Second line.", "seconds": 1.0, "chapter": "Wait"}]
        log = [{"start": 100.0, "spokenEnd": 102.0, "done": 100.0, "end": 102.3},
               {"start": 102.3, "spokenEnd": 103.3, "done": 103.3 + wait, "end": 104.3 + wait}]
        return cues, log

    def test_long_silent_wait_plays_in_one_second(self):
        self.write(*self.two_cues(wait=5.0))
        result, out = self.run_assemble()
        self.assertEqual(result.returncode, 0, result.stderr)
        # 0.3 s lead + 2.3 s + 1 s speech + 5 s wait shown as 1 s + 1 s hold
        self.assertAlmostEqual(self.duration(out), 5.6, delta=0.1)
        srt = out.with_suffix(".srt").read_text()
        self.assertIn("00:00:00,300 --> 00:00:02,300\nFirst line.", srt)
        self.assertIn("00:00:02,600 --> 00:00:03,600\nSecond line.", srt)
        self.assertIn("0:02 Wait", result.stdout)

    def test_short_wait_plays_in_real_time(self):
        self.write(*self.two_cues(wait=0.8))
        result, out = self.run_assemble()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertAlmostEqual(self.duration(out), 0.3 + 2.3 + 1.0 + 0.8 + 1.0, delta=0.1)

    def test_silent_script_has_no_audio(self):
        self.write(*self.two_cues(wait=0.0), voiced=False)
        result, out = self.run_assemble()
        self.assertEqual(result.returncode, 0, result.stderr)
        probe = ["ffprobe", "-v", "error", "-show_entries", "stream=codec_type", "-of", "csv=p=0", str(out)]
        self.assertNotIn("audio", subprocess.run(probe, capture_output=True, text=True).stdout)

    def test_refuses_frames_below_device_scale(self):
        self.write(*self.two_cues(wait=0.0), size=(128, 96))
        result, out = self.run_assemble()
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("--force-device-scale-factor=2", result.stderr)
        self.assertFalse(out.exists())


if __name__ == "__main__":
    unittest.main()
