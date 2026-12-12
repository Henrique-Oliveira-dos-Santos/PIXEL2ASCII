import unittest
import tempfile
from pathlib import Path
from unittest.mock import patch
from PIL import Image, ImageDraw

from pixel2ascii.terminal import _skull_frame, skull_logo
from pixel2ascii.app import _load_skull_frames


class TerminalArtTests(unittest.TestCase):
    def test_menu_skull_has_requested_height(self):
        art = skull_logo(width=35, height=12)
        self.assertEqual(len(art.splitlines()), 12)
        self.assertIn("#", art)

    def test_skull_changes_during_rotation(self):
        front = _skull_frame(0.0, width=43, height=19)
        side = _skull_frame(1.57079632679, width=43, height=19)
        self.assertNotEqual(front, side)

    def test_custom_skull_gif_loads_multiple_ascii_frames(self):
        with tempfile.TemporaryDirectory() as tmp:
            gif_path = Path(tmp) / "skull.gif"
            first = Image.new("RGB", (80, 80), "black")
            second = Image.new("RGB", (80, 80), "black")
            ImageDraw.Draw(first).ellipse((10, 10, 60, 60), fill="white")
            ImageDraw.Draw(second).ellipse((20, 10, 70, 60), fill="white")
            first.save(gif_path, save_all=True, append_images=[second], duration=60, loop=0)
            with patch("pixel2ascii.app.SKULL_GIF", gif_path):
                frames = _load_skull_frames()
            self.assertGreaterEqual(len(frames), 2)
            self.assertNotEqual(frames[0][0], frames[1][0])


if __name__ == "__main__":
    unittest.main()
