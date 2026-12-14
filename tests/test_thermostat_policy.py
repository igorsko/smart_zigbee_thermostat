"""Host-only tests for the abstract Thermorossi modulation policy."""
import ctypes as C
from pathlib import Path
import subprocess
import tempfile
import unittest

CORE = Path(__file__).resolve().parents[1] / "firmware" / "core"
FAULT, HEAT, SATISFIED, IDLE = range(4)


class PolicyTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        temp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(temp.cleanup)
        library = Path(temp.name) / "policy.so"
        subprocess.run(["cc", "-std=c11", "-Wall", "-Wextra", "-Werror",
                        "-shared", "-fPIC", str(CORE / "thermostat.c"),
                        "-o", str(library)], check=True)
        cls.lib = C.CDLL(str(library))
        cls.fn = cls.lib.szt_modulation_policy
        cls.fn.argtypes = [C.c_int, C.c_bool, C.c_bool, C.c_int32,
                           C.c_int32, C.c_int32]
        cls.fn.restype = C.c_int

    def policy(self, previous, temperature=2100, enabled=True, valid=True,
               target=2100, hysteresis=200):
        return self.fn(previous, enabled, valid, temperature, target, hysteresis)

    def test_thresholds(self):
        self.assertEqual(self.policy(IDLE, 2000), HEAT)
        self.assertEqual(self.policy(HEAT, 2200), SATISFIED)

    def test_deadband(self):
        for state in (IDLE, HEAT, SATISFIED):
            self.assertEqual(self.policy(state, 2100), state)

    def test_disabled(self):
        self.assertEqual(self.policy(HEAT, enabled=False), IDLE)

    def test_invalid_measurement(self):
        self.assertEqual(self.policy(HEAT, valid=False), FAULT)
        self.assertEqual(self.policy(HEAT, -32768), FAULT)

    def test_fault_latched(self):
        self.assertEqual(self.policy(FAULT, 1900), FAULT)
        self.assertEqual(self.policy(FAULT, enabled=False), FAULT)

    def test_bad_configuration(self):
        for width in (0, 199, 1001):
            self.assertEqual(self.policy(IDLE, hysteresis=width), FAULT)
        self.assertEqual(self.policy(IDLE, target=4000), FAULT)

    def test_invalid_state(self):
        self.assertEqual(self.policy(99), FAULT)

    def test_odd_width(self):
        self.assertEqual(self.policy(IDLE, 2000, hysteresis=201), IDLE)
        self.assertEqual(self.policy(IDLE, 1999, hysteresis=201), HEAT)
        self.assertEqual(self.policy(IDLE, 2200, hysteresis=201), IDLE)
        self.assertEqual(self.policy(IDLE, 2201, hysteresis=201), SATISFIED)
