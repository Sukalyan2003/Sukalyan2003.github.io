"""Karmarkar's projective-scaling step on a canonical linear program.

Karmarkar's 1984 paper first studies linear programs in the normalized form

    minimize    c.T @ x
    subject to  A @ x = 0
                sum(x) = 1
                x >= 0

with the known interior point x = (1/n, ..., 1/n) and optimum value zero.
This demo implements the paper's characteristic loop: projectively recenter the
current point, project the cost gradient into the feasible subspace, take a step
inside the simplex's inscribed sphere, and map back.

It is an educational implementation of the original projective mechanism, not
a production LP solver. The general-LP-to-canonical-form reduction, exact
arithmetic bounds, potential-function proof, and extreme-point termination
machinery needed for the full polynomial-time theorem are outside this demo.
"""

from __future__ import annotations

import numpy as np
from scipy.optimize import linprog


def _validate_canonical_problem(
    c: np.ndarray, A: np.ndarray, x0: np.ndarray
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    c = np.asarray(c, dtype=float)
    A = np.asarray(A, dtype=float)
    x0 = np.asarray(x0, dtype=float)

    if c.ndim != 1 or A.ndim != 2 or x0.ndim != 1:
        raise ValueError("c and x0 must be vectors and A must be a matrix")
    if A.shape[1] != c.size or x0.size != c.size:
        raise ValueError("A, c, and x0 must have compatible dimensions")
    if np.any(x0 <= 0):
        raise ValueError("x0 must be strictly inside the non-negative simplex")
    if not np.isclose(x0.sum(), 1.0):
        raise ValueError("x0 must satisfy sum(x0) = 1")
    if not np.allclose(A @ x0, 0.0):
        raise ValueError("x0 must satisfy A @ x0 = 0")
    return c, A, x0


def karmarkar_projective(
    c: np.ndarray,
    A: np.ndarray,
    x0: np.ndarray | None = None,
    *,
    alpha: float = 0.25,
    tol: float = 1e-10,
    max_iter: int = 100,
    verbose: bool = False,
) -> tuple[np.ndarray, list[tuple[int, float, float]]]:
    """Minimize a canonical LP using Karmarkar's projective-scaling step.

    The caller is responsible for the canonical-form assumption that the
    optimum objective value is zero. ``alpha`` selects a fraction of the
    inscribed-simplex radius, so it must remain strictly between zero and one.

    Returns the last feasible point and the (iteration, objective, minimum
    coordinate) trace, not a convergence certificate. A projected-direction
    tolerance or max_iter can stop the run before the objective reaches tol.
    """
    c = np.asarray(c, dtype=float)
    if c.ndim != 1:
        raise ValueError("c must be a vector")
    if x0 is None:
        x0 = np.full(c.size, 1.0 / c.size)
    c, A, x = _validate_canonical_problem(c, A, x0)

    if not 0 < alpha < 1:
        raise ValueError("alpha must lie strictly between 0 and 1")
    if tol <= 0 or max_iter <= 0:
        raise ValueError("tol and max_iter must be positive")

    n = c.size
    centre = np.full(n, 1.0 / n)
    sphere_radius = 1.0 / np.sqrt(n * (n - 1))
    path: list[tuple[int, float, float]] = [(0, float(c @ x), float(x.min()))]

    if verbose:
        print(f"{'Iter':>5}  {'Objective':>12}  {'Smallest x_i':>14}")
        print("-" * 37)
        print(f"{0:>5}  {c @ x:>12.8f}  {x.min():>14.8f}")

    for iteration in range(1, max_iter + 1):
        # T_x sends the current x to the simplex centre. In the transformed
        # coordinates, A @ x = 0 becomes (A @ D) @ y = 0.
        D = np.diag(x)
        transformed_constraints = np.vstack([A @ D, np.ones((1, n))])
        transformed_cost = D @ c

        gram = transformed_constraints @ transformed_constraints.T
        if np.linalg.matrix_rank(gram) != gram.shape[0]:
            raise ValueError("canonical constraints must be linearly independent")

        # Project the transformed cost gradient into the null space of both
        # A @ D and sum(y) = 1. A step in this space preserves feasibility.
        projected = transformed_cost - transformed_constraints.T @ np.linalg.solve(
            gram, transformed_constraints @ transformed_cost
        )
        projected_norm = np.linalg.norm(projected)
        if projected_norm < tol:
            break

        y = centre - alpha * sphere_radius * projected / projected_norm
        if np.any(y <= 0):
            raise ArithmeticError("projective step left the simplex interior")

        # Inverse projective map: x = D y / (e.T D y).
        mapped = D @ y
        x = mapped / mapped.sum()
        objective = float(c @ x)
        path.append((iteration, objective, float(x.min())))

        if verbose and (iteration <= 5 or iteration % 10 == 0 or objective <= tol):
            print(f"{iteration:>5}  {objective:>12.8f}  {x.min():>14.8f}")
        if objective <= tol:
            break

    if not np.allclose(A @ x, 0.0, atol=1e-9) or not np.isclose(x.sum(), 1.0):
        raise ArithmeticError("iteration lost canonical feasibility")
    return x, path


def main() -> None:
    # The centre is feasible and the zero-cost optimum is (0, 1/2, 0, 1/2).
    c = np.array([1.0, 0.0, 1.0, 0.0])
    A = np.array([[1.0, -1.0, -1.0, 1.0]])
    x0 = np.full(4, 0.25)

    print("=" * 62)
    print("Karmarkar projective-scaling demo (canonical form)")
    print("=" * 62)
    print("minimize    x1 + x3")
    print("subject to  x1 - x2 - x3 + x4 = 0")
    print("            x1 + x2 + x3 + x4 = 1,  x >= 0")
    print("start at    (1/4, 1/4, 1/4, 1/4)")
    print()

    solution, path = karmarkar_projective(c, A, x0, verbose=True)

    result = linprog(
        c,
        A_eq=np.vstack([A, np.ones((1, c.size))]),
        b_eq=np.array([0.0, 1.0]),
        bounds=[(0, None)] * c.size,
        method="highs",
    )
    if not result.success:
        raise RuntimeError(f"SciPy HiGHS cross-check failed: {result.message}")

    print()
    print("Projective-scaling solution:", np.round(solution, 10))
    print(f"Objective: {c @ solution:.3e}")
    print(f"Equality residual: {np.linalg.norm(A @ solution):.3e}")
    print(f"Iterations: {path[-1][0]}")
    print()
    print("SciPy HiGHS optimum:", np.round(result.x, 10))
    print(f"SciPy objective: {result.fun:.3e}")
    print()
    print("This is Karmarkar's projective step on his normalized canonical form.")
    print("It is not the full arbitrary-LP reduction or a production solver.")


if __name__ == "__main__":
    main()
