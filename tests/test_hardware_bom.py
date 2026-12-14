import tempfile
import unittest
from pathlib import Path

from scripts.check_hardware import validate_bom


class BomTests(unittest.TestCase):
    def validate(self, rows):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "bom.csv"
            path.write_text("stage,qty,component,selection,status\n" + rows, encoding="utf-8")
            return validate_bom(path)

    def test_valid(self):
        self.assertEqual(self.validate("A0,1,Board,ESP32-C6,selected\n"), [])

    def test_invalid_quantity(self):
        for quantity in ("0", "-1", "x", "1.5"):
            with self.subTest(quantity=quantity):
                self.assertTrue(self.validate(f"A0,{quantity},Board,ESP32-C6,selected\n"))

    def test_duplicate(self):
        self.assertTrue(self.validate("A0,1,Board,C6,selected\nA0,2,board,C6,selected\n"))

    def test_missing_and_extra(self):
        self.assertTrue(self.validate("A0,1,Board,C6,\n"))
        self.assertTrue(self.validate("A0,1,Board,C6,selected,extra\n"))

    def test_invalid_stage(self):
        self.assertTrue(self.validate("B9,1,Board,C6,selected\n"))

    def test_empty(self):
        self.assertTrue(self.validate(""))
