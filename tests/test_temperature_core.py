"""Compile and exercise the portable C aggregation core on the host."""
import ctypes as C
from pathlib import Path
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
CORE = ROOT / "firmware" / "core"


class Sample(C.Structure):
    _fields_ = [
        ("centi_c", C.c_int32), ("offset_centi_c", C.c_int32),
        ("weight", C.c_uint32), ("received_ms", C.c_uint64),
        ("valid", C.c_bool),
    ]


class TemperatureTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(cls.temp.cleanup)
        library = Path(cls.temp.name) / "temperature.so"
        subprocess.run(["cc", "-std=c11", "-Wall", "-Wextra", "-Werror",
                        "-shared", "-fPIC", str(CORE / "temperature.c"),
                        "-o", str(library)], check=True)
        cls.lib = C.CDLL(str(library))
        cls.fn = cls.lib.szt_weighted_temperature
        cls.fn.argtypes = [C.POINTER(Sample), C.c_size_t, C.c_uint64,
                           C.c_uint64, C.POINTER(C.c_int32)]
        cls.fn.restype = C.c_bool

    def aggregate(self, *samples):
        data = (Sample * len(samples))(*samples)
        result = C.c_int32(123456)
        ok = self.fn(data, len(samples), 1000, 100, C.byref(result))
        return ok, result.value

    def test_weighted(self):
        self.assertEqual(self.aggregate(Sample(2200, 0, 50, 1000, True),
                                        Sample(2000, 0, 20, 1000, True),
                                        Sample(1800, 0, 30, 1000, True)),
                         (True, 2040))

    def test_stale_and_future(self):
        self.assertEqual(self.aggregate(Sample(2200, 0, 50, 899, True),
                                        Sample(2000, 0, 20, 1001, True),
                                        Sample(1800, 0, 30, 900, True)),
                         (True, 1800))

    def test_invalid_or_disabled(self):
        self.assertEqual(self.aggregate(Sample(-32768, 0, 1, 1000, True),
                                        Sample(2000, 0, 0, 1000, True),
                                        Sample(1800, 0, 1, 1000, False)),
                         (False, 123456))

    def test_calibration(self):
        self.assertEqual(self.aggregate(Sample(2000, 25, 1, 1000, True)),
                         (True, 2025))

    def test_negative_rounding(self):
        self.assertEqual(self.aggregate(Sample(-100, 0, 1, 1000, True),
                                        Sample(-101, 0, 1, 1000, True)),
                         (True, -101))

    def test_bounds(self):
        self.assertEqual(self.aggregate(Sample(8500, 1, 1, 1000, True),
                                        Sample(2000, 501, 1, 1000, True),
                                        Sample(2000, 0, 10001, 1000, True)),
                         (False, 123456))

    def test_empty(self):
        self.assertEqual(self.aggregate(), (False, 123456))

    def test_capacity(self):
        self.assertEqual(self.aggregate(*[Sample(2000, 0, 1, 1000, True)] * 65),
                         (False, 123456))
