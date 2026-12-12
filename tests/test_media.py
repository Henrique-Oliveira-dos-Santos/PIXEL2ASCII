import tempfile
import unittest
import io
import sys
from unittest.mock import patch
from pathlib import Path

from PIL import Image, ImageDraw

from pixel2ascii.media import convert_gif, preview_animated_media


class MediaConversionTests(unittest.TestCase):
    def test_gif_conversion_keeps_animation(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            frames = []
            for x in (0, 15, 30, 45):
                frame = Image.new("RGB", (80, 50), "black")
                ImageDraw.Draw(frame).ellipse((x, 10, x + 15, 25), fill="white")
                frames.append(frame)
            source = root / "moving.gif"
            frames[0].save(source, save_all=True, append_images=frames[1:], duration=80, loop=0)
            outputs = convert_gif(source, root / "out", 30, "bw", " .:-=+*#%@", max_frames=20)
            gif_output = next(path for path in outputs if path.suffix == ".gif")
            with Image.open(gif_output) as result:
                self.assertGreater(result.n_frames, 1)

    def test_animated_preview_repeats_until_enter(self):
        class FakeTTY(io.StringIO):
            def isatty(self):
                return True

        class FakeKeys:
            def __init__(self):
                self.calls = 0
            def __enter__(self):
                return self
            def __exit__(self, *args):
                return None
            def poll(self, timeout=0.0):
                import time
                time.sleep(timeout)
                self.calls += 1
                # Deixa os dois quadros passarem e o primeiro quadro repetir.
                return "\r" if self.calls >= 6 else None

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            frames = []
            for color in ("red", "blue"):
                frame = Image.new("RGB", (80, 50), "black")
                ImageDraw.Draw(frame).rectangle((10, 10, 45, 30), fill=color)
                frames.append(frame)
            source = root / "repeat.gif"
            frames[0].save(source, save_all=True, append_images=frames[1:], duration=30, loop=0)
            output = io.StringIO()
            with patch("pixel2ascii.media.KeyPoller", FakeKeys), \
                 patch("pixel2ascii.media.terminal_size", return_value=(80, 24)), \
                 patch("sys.stdin", FakeTTY()), patch("sys.stdout", output):
                preview_animated_media(source, "gif", 32, "bw", " .:-=+*#%@", preview_fps=30)
            screen = output.getvalue()
            self.assertGreaterEqual(screen.count("Quadro 1/2"), 2)
            self.assertIn("\033[?1049l", screen)


if __name__ == "__main__":
    unittest.main()
