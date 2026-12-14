"""Compile integrated controller scenarios on the host."""
from pathlib import Path
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
CORE = ROOT / "firmware" / "core"


class ControllerTests(unittest.TestCase):
    def test_scenarios(self):
        with tempfile.TemporaryDirectory() as directory:
            binary = Path(directory) / "controller"
            sources = ["temperature.c", "sensor_registry.c", "thermostat.c", "controller.c"]
            subprocess.run(["cc", "-std=c11", "-Wall", "-Wextra", "-Werror",
                            "-I", str(CORE), *(str(CORE / s) for s in sources),
                            str(ROOT / "tests" / "controller_cases.c"),
                            "-o", str(binary)], check=True)
            subprocess.run([str(binary)], check=True)
