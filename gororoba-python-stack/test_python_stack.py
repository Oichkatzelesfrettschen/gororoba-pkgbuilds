"""The installed set equals the lock, and the libraries that cap a version below the lock still import."""

from __future__ import annotations

import subprocess
import sys
from importlib import metadata
from pathlib import Path

import pytest

LOCK = Path(__file__).with_name("requirements.lock")
MODULES = (
    "numpy scipy sympy flint matplotlib torch pennylane cirq qiskit qiskit_aer qiskit_ibm_runtime perceval "
    "iqm.iqm_client iqm.qiskit_iqm iqm.cpc iqm.pulse iqm.qaoa iqm.benchmarks iqm.station_control "
    "quantuminspire qiskit_quantuminspire pennylane_quantuminspire pennylane_qiskit openquantum_mcp "
    "mitiq quantum_pipeline kaggle_benchmarks kaggle_environments open_webui"
).split()
# Qiskit 2 removed the modules these two import; a pass here asks for their removal from the table.
BROKEN = {"qiskit_debugger": "Aer", "qiskit_dynamics": "qiskit.pulse"}


def run(module: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run([sys.executable, "-P", "-c", f"import {module}"], capture_output=True, text=True, timeout=600)


def test_installed_set_equals_the_lock() -> None:
    lines = [line.split(";")[0].split("\\")[0].strip() for line in LOCK.read_text(encoding="utf-8").splitlines()]
    pins = dict(line.split("==") for line in lines if "==" in line and not line.startswith(("#", "-")))
    assert len(pins) > 600
    wrong = {name: pin for name, pin in pins.items() if metadata.version(name) != pin}
    assert not wrong


@pytest.mark.parametrize("module", MODULES)
def test_module_imports(module: str) -> None:
    done = run(module)
    assert done.returncode == 0, done.stderr[-600:]


@pytest.mark.parametrize("module", sorted(BROKEN))
def test_known_broken_import_names_the_removed_module(module: str) -> None:
    done = run(module)
    assert done.returncode != 0 and BROKEN[module] in done.stderr
