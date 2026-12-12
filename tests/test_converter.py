import tempfile
import unittest
from unittest.mock import patch
from pathlib import Path

from PIL import Image

from pixel2ascii.converter import art_to_image, image_to_art, terminal_art_text, _native_rgb_to_ascii


class ConverterTests(unittest.TestCase):
    def test_output_width_matches_request(self):
        image = Image.new("RGB", (100, 50), (180, 180, 180))
        art = image_to_art(image, width=40, mode="bw")
        self.assertEqual(art.width, 40)
        self.assertEqual(len(art.text.splitlines()), art.height)
        self.assertTrue(all(len(line) == 40 for line in art.text.splitlines()))

    def test_color_mode_keeps_pixel_color(self):
        image = Image.new("RGB", (10, 10), (220, 20, 30))
        art = image_to_art(image, width=20, mode="color")
        self.assertEqual(tuple(int(v) for v in art.colors[0][0]), (220, 20, 30))

    def test_matrix_mode_uses_green_palette(self):
        image = Image.new("RGB", (10, 10), (255, 255, 255))
        art = image_to_art(image, width=20, mode="matrix")
        red, green, blue = art.colors[0][0]
        self.assertEqual(int(red), 30)
        self.assertEqual(int(green), 255)
        self.assertEqual(int(blue), 85)

    def test_fast_mode_returns_same_grid_dimensions(self):
        image = Image.new("RGB", (320, 180), (40, 100, 180))
        normal = image_to_art(image, width=64, mode="color")
        fast = image_to_art(image, width=64, mode="color", fast=True)
        self.assertEqual((fast.width, fast.height), (normal.width, normal.height))
        self.assertEqual(len(fast.colors), fast.height)

    def test_art_to_image_creates_rendered_image(self):
        image = Image.new("RGB", (40, 20), (200, 100, 40))
        art = image_to_art(image, width=30, mode="color")
        rendered = art_to_image(art, "color")
        self.assertEqual(rendered.size, (art.width * 9 + 12, art.height * 16 + 12))
        self.assertEqual(rendered.mode, "RGB")

    def test_black_and_white_does_not_store_color_grid(self):
        image = Image.new("RGB", (30, 20), (200, 100, 40))
        art = image_to_art(image, width=30, mode="bw")
        self.assertEqual(art.colors, [])

    def test_native_core_matches_numpy_fallback(self):
        if _native_rgb_to_ascii is None:
            self.skipTest("Núcleo C não compilado neste ambiente")
        image = Image.new("RGB", (77, 43), (0, 0, 0))
        pixels = image.load()
        for y in range(image.height):
            for x in range(image.width):
                pixels[x, y] = ((x * 17) % 256, (y * 31) % 256, ((x + y) * 13) % 256)
        native = image_to_art(image, width=55, mode="bw")
        with patch("pixel2ascii.converter._native_rgb_to_ascii", None):
            fallback = image_to_art(image, width=55, mode="bw")
        self.assertEqual(native.text, fallback.text)

    def test_ansi_256_reuses_color_code_across_a_line(self):
        image = Image.new("RGB", (30, 20), (220, 20, 30))
        art = image_to_art(image, width=30, mode="color")
        rendered = terminal_art_text(art, "color", 80)
        self.assertLessEqual(rendered.count("\033[38;5;"), art.height)
        self.assertIn("\033[0m", rendered)

    def test_pillow_and_numpy_fallback_remain_usable_without_native_libraries(self):
        image = Image.new("RGB", (100, 60), (40, 120, 210))
        with patch("pixel2ascii.converter.cv2", None), patch("pixel2ascii.converter._native_rgb_to_ascii", None):
            result = image_to_art(image, width=40, mode="bw")
        self.assertEqual(result.width, 40)
        self.assertGreater(result.height, 0)


if __name__ == "__main__":
    unittest.main()
