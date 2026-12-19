import subprocess
import sys
from pathlib import Path

import numpy as np
import pytest

from karmarkar_demo import karmarkar_projective


def test_projective_solver_reaches_zero_cost_and_preserves_feasibility():
    c = np.array([1.0, 0.0, 1.0, 0.0])
    A = np.array([[1.0, -1.0, -1.0, 1.0]])

    solution, path = karmarkar_projective(c, A)

    assert c @ solution <= 2e-10
    assert np.all(solution > 0)
    assert solution.sum() == pytest.approx(1.0)
    assert A @ solution == pytest.approx(np.zeros(1), abs=1e-10)
    assert all(after[1] < before[1] for before, after in zip(path, path[1:]))


@pytest.mark.parametrize("alpha", [0.0, 1.0, -0.1])
def test_invalid_step_fraction_is_rejected(alpha):
    with pytest.raises(ValueError, match="alpha"):
        karmarkar_projective(
            np.array([1.0, 0.0, 1.0, 0.0]),
            np.array([[1.0, -1.0, -1.0, 1.0]]),
            alpha=alpha,
        )


def test_noncanonical_start_is_rejected():
    with pytest.raises(ValueError, match="sum"):
        karmarkar_projective(
            np.array([1.0, 0.0, 1.0, 0.0]),
            np.array([[1.0, -1.0, -1.0, 1.0]]),
            x0=np.full(4, 0.2),
        )


def test_demo_runs_and_cross_checks_with_scipy():
    script = Path(__file__).with_name("karmarkar_demo.py")
    result = subprocess.run(
        [sys.executable, str(script)],
        check=True,
        capture_output=True,
        text=True,
    )

    output = result.stdout
    assert "Karmarkar projective-scaling demo" in output
    assert "Objective:" in output
    assert "SciPy objective: 0.000e+00" in output
    assert "normalized canonical form" in output
    assert "not the full arbitrary-LP reduction" in output
