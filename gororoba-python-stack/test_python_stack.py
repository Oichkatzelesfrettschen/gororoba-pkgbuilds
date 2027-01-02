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


def passes(code: str) -> None:
    done = subprocess.run([sys.executable, "-P", "-c", code], check=False, capture_output=True, text=True, timeout=600)
    assert done.returncode == 0, done.stderr[-600:]


def test_transpiler_plugins_load_with_warnings_as_errors() -> None:
    """Qiskit loads every installed plugin at its first transpile; the IQM ones import xarray."""
    code = (
        "from importlib.metadata import entry_points\n"
        "found = [e for e in entry_points() if e.group.startswith('qiskit.transpiler.')]\n"
        "assert any(e.value.startswith('iqm.') for e in found), found\n"
        "for e in found: e.load()\n"
    )
    done = subprocess.run(
        [sys.executable, "-W", "error", "-P", "-c", code], check=False, capture_output=True, text=True, timeout=600
    )
    assert done.returncode == 0, done.stderr[-600:]


def test_quantify_grids_a_one_dimensional_dataset() -> None:
    passes(
        "import xarray as xr\nfrom quantify_core.data.handling import to_gridded_dataset\n"
        "d = xr.Dataset({'x0': ('dim_0', [1.0, 2.0, 3.0]), 'y0': ('dim_0', [4.0, 5.0, 6.0])})\n"
        "g = to_gridded_dataset(d)\n"
        "assert dict(g.sizes) == {'x0': 3} and g.y0.sel(x0=2.0) == 5.0, g\n"
    )


def test_open_webui_imports_the_names_it_takes_from_mcp() -> None:
    passes(
        "import os, tempfile\n"
        "os.environ.update(WEBUI_AUTH='False', DATA_DIR=tempfile.mkdtemp())\n"
        "import open_webui.utils.mcp.client\n"
    )


def test_openquantum_server_lists_its_tools() -> None:
    passes(
        "import asyncio\nfrom openquantum_mcp.server import mcp\n"
        "names = [t.name for t in asyncio.run(mcp.list_tools())]\n"
        "assert 'list_backends' in names and len(names) > 10, names\n"
    )


def test_ported_debugger_runs_a_bell_pair_on_a_simulator_and_an_ibm_backend() -> None:
    passes(
        "import qiskit_debugger as Q\n"
        "from qiskit_ibm_runtime.fake_provider import FakeManilaV2\n"
        "Q.hw_backend = FakeManilaV2()\n"
        "for hardware in (False, True):\n"
        "    c = Q.QuantumDebugCircuit(2); c.h(0); c.bp(); c.cx(0, 1); c.bp()\n"
        "    d = Q.QCDebugger(c, use_hardware=hardware); d.run_all()\n"
        "    n = d.counts_from_last_measurement; assert n['00'] + n['11'] > 800, n"
    )


def test_ported_dynamics_solves_and_names_the_missing_pulse_backend() -> None:
    passes(
        "import numpy as np\nfrom qiskit import QiskitError\nfrom qiskit_dynamics import DynamicsBackend, Signal, Solver\n"
        "from qiskit_dynamics.pulse import InstructionToSignals\n"
        "x, z = np.array([[0, 1], [1, 0]], complex), np.diag([1, -1]).astype(complex)\n"
        "s = Solver(static_hamiltonian=5 * np.pi * z, hamiltonian_operators=[np.pi * x], rotating_frame=5 * np.pi * z,\n"
        "           hamiltonian_channels=['d0'], channel_carrier_freqs={'d0': 5.0}, dt=0.1)\n"
        "y = s.solve(t_span=[0, 1], y0=np.array([1, 0], complex), signals=[Signal(1.0, 5.0)], atol=1e-9, rtol=1e-9)\n"
        "assert abs(y.y[-1][1]) ** 2 > 0.99\n"
        "for refused, error in ((lambda: DynamicsBackend(None), ImportError),\n"
        "                       (lambda: InstructionToSignals(dt=0.1).get_signals(None), QiskitError)):\n"
        "    try:\n        refused()\n    except error as e:\n        assert 'Qiskit 2' in str(e)\n"
        "    else:\n        raise SystemExit('no refusal')"
    )


def test_ported_quafu_simulates_in_its_compiled_extension() -> None:
    passes(
        "import quafu.simulators.qfvm\nfrom quafu import QuantumCircuit, simulate\n"
        "c = QuantumCircuit(2); c.h(0); c.cnot(0, 1); c.measure([0, 1], [0, 1])\n"
        "assert abs(simulate(c).probabilities - [0.5, 0, 0, 0.5]).max() < 1e-9"
    )


def test_ported_transpiler_loads_its_router_and_keeps_the_topology_hash() -> None:
    passes(
        "from types import SimpleNamespace\nfrom qiskit_ibm_transpiler.qiskit_ibm_transpiler_rs import CircuitRouting\n"
        "from qiskit_ibm_transpiler.utils import compute_topology_hash\n"
        "edges = [[0, 1], [1, 2], [2, 3], [1, 4]]\n"
        "found = compute_topology_hash(SimpleNamespace(env_config={'gateset': [['CX', e] for e in edges]}))\n"
        "assert found == '7e799239f8573f120a2c5e15cda2e88f', found\n"
        "assert CircuitRouting.get_dists_max_value() > 0\n"
        "try:\n    CircuitRouting('/nonexistent/model.safetensors')\nexcept RuntimeError:\n    pass\n"
        "else:\n    raise SystemExit('a missing model was accepted')"
    )


def test_patched_sympy_reads_mpmath_without_deprecated_names() -> None:
    passes(
        "import warnings\nwarnings.filterwarnings('error', category=DeprecationWarning, module='sympy')\n"
        "import sympy as s\nfrom sympy.functions.combinatorial.numbers import partition\n"
        "assert partition(100) == 190569292 and s.Float((0, 5, -2)) == 1.25\n"
        "assert str(s.log(2).evalf(20)) == '0.69314718055994530942' and str(s.pi.round(3)) == '3.142'"
    )
