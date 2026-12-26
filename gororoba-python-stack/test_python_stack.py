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
    "mitiq quantum_pipeline kaggle_benchmarks kaggle_environments open_webui "
    "qiskit_debugger qiskit_dynamics quafu qiskit_ibm_transpiler"
).split()


def run(module: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, "-P", "-c", f"import {module}"], check=False, capture_output=True, text=True, timeout=600
    )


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


def test_ported_debugger_runs_a_bell_pair_to_its_breakpoints() -> None:
    code = (
        "from qiskit_debugger import QCDebugger, QuantumDebugCircuit as C\n"
        "c = C(2); c.h(0); c.bp(); c.cx(0, 1); c.bp()\n"
        "d = QCDebugger(c); d.run_all(); assert set(d.counts_from_last_measurement) == {'00', '11'}"
    )
    done = subprocess.run([sys.executable, "-P", "-c", code], check=False, capture_output=True, text=True, timeout=600)
    assert done.returncode == 0, done.stderr[-600:]


def test_ported_dynamics_solves_and_names_the_missing_pulse_backend() -> None:
    code = (
        "import numpy as np\nfrom qiskit_dynamics import DynamicsBackend, Solver\n"
        "x = np.array([[0, 1], [1, 0]], complex)\n"
        "y = Solver(static_hamiltonian=np.pi * x).solve(t_span=[0, 0.5], y0=np.array([1, 0], complex), atol=1e-9, rtol=1e-9)\n"
        "assert abs(abs(y.y[-1][1]) - 1) < 1e-6\n"
        "try:\n    DynamicsBackend(None)\nexcept ImportError as error:\n    assert 'Qiskit 2' in str(error)\nelse:\n    raise SystemExit('no refusal')"
    )
    done = subprocess.run([sys.executable, "-P", "-c", code], check=False, capture_output=True, text=True, timeout=600)
    assert done.returncode == 0, done.stderr[-600:]
