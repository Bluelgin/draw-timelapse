import unittest
from PIL import Image
from scripts.coverage_check import check

class CoverageTest(unittest.TestCase):
    def test_covered_then_hidden(self):
        hair = Image.new("L", (40, 30), 255)
        expected = Image.new("L", hair.size, 0)
        expected.paste(255, (10, 5, 30, 24))
        self.assertEqual(check(expected, hair)[0]["missing"], 0)
        hair.paste(0, (17, 10, 20, 14))
        report, missing = check(expected, hair)
        self.assertEqual(report["missing"], 12)
        self.assertEqual(missing.getbbox(), (17, 10, 20, 14))

    def test_thin_translucent(self):
        target = Image.new("L", (20,20))
        target.paste(255, (8,1,9,19))
        paint = Image.new("L", target.size, 32)
        self.assertEqual(check(target, paint, 0, 30)[0]["missing"], 0)
        self.assertEqual(check(target, paint, 0, 33)[0]["missing"], 18)
        with self.assertRaises(ValueError):
            check(target, paint)

    def test_wrong_size(self):
        with self.assertRaises(ValueError):
            check(Image.new("L", (4,4)), Image.new("L", (5,4)))
