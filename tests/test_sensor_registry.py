"""Compile and execute registry scenarios on the host."""
from pathlib import Path
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
CORE = ROOT / "firmware" / "core"


class RegistryTests(unittest.TestCase):
    def test_registry_scenarios(self):
        with tempfile.TemporaryDirectory() as directory:
            binary = Path(directory) / "registry"
            subprocess.run(["cc", "-std=c11", "-Wall", "-Wextra", "-Werror",
                            "-I", str(CORE), str(CORE / "temperature.c"),
                            str(CORE / "sensor_registry.c"),
                            str(ROOT / "tests" / "registry_cases.c"),
                            "-o", str(binary)], check=True)
            subprocess.run([str(binary)], check=True)
