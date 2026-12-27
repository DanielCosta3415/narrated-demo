"""Run with the Narrated Demo Windows runtime."""
import sys
import tempfile
import unittest
from pathlib import Path

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "studio"))
from slides import draw_slide


class SlidesTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.output = Path(temp.name) / "frame.png"

    def test_cards(self):
        cards = [("Do roteiro à tela", "Um pedido fictício, do preenchimento à confirmação."),
                 ("Pedido salvo", "A confirmação aparece na tela ao final da demonstração.")]
        for index, card in enumerate(cards, 1):
            draw_slide(*card, index, 2, self.output)
            with Image.open(self.output) as image:
                self.assertEqual((image.format, image.mode, image.size), ("PNG", "RGB", (1920, 1080)))
                self.assertGreater(len(image.crop((120, 230, 1050, 820)).getcolors(65536)), 100)
                self.assertEqual(image.getpixel((1700, 972)) == (107, 232, 207), index == 2)

    def test_overflow(self):
        for title, body in [("a"*50, "texto"), ("Título", "palavra " * 80),
                            ("A\nB\nC", "teste"), (" ", "texto"), ("A", "B\x00")]:
            with self.subTest(title=title), self.assertRaises(ValueError):
                draw_slide(title, body, 1, 2, self.output)
            self.assertFalse(self.output.exists())

    def test_invalid_index(self):
        for pair in [(0, 3), (4, 3), (True, 1), (1, 1.5)]:
            with self.subTest(pair=pair), self.assertRaises(ValueError):
                draw_slide("A", "B", *pair, self.output)


if __name__ == "__main__":
    unittest.main()
