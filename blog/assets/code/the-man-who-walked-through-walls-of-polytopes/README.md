# Karmarkar Projective-Scaling Demo

An educational implementation of the characteristic projective step in
Karmarkar's 1984 linear-programming algorithm.

## What it solves

The original paper begins with a normalized, or **canonical**, linear program:

```text
minimize    cᵀx
subject to  Ax = 0
            Σxᵢ = 1
            x ≥ 0
```

It assumes that the equal-coordinate point `(1/n, ..., 1/n)` is feasible and
that the optimum objective value is zero. The demo uses a four-variable problem
with exactly those properties.

At every iteration the implementation:

1. projectively maps the current point to the centre of the simplex;
2. projects the cost gradient into the feasible subspace;
3. takes a step inside the simplex's inscribed sphere; and
4. applies the inverse projective map.

This is the mechanism that distinguishes Karmarkar's method from affine
scaling. It is not a production solver: converting an arbitrary LP into the
paper's canonical form, reproducing its exact bit-complexity bounds, and its
extreme-point termination procedure are separate pieces of the full theorem.

## Why not Mehrotra here?

Mehrotra's predictor-corrector method is a better model of later practical
primal-dual solvers. It is also a different algorithm. Since this repository's
post is about Karmarkar, the runnable example now demonstrates Karmarkar's own
projective transformation. A Mehrotra implementation would make sense as a
separate comparison, not as a substitute labelled with Karmarkar's name.

## Run

```bash
pip install -r requirements.txt
python3 karmarkar_demo.py
```

The default step fraction is `1/4`, the concrete choice given in Karmarkar's
paper. The output shows the objective falling from `0.5` to approximately
`1.899e-10` in 77 projective steps while the equality residual remains zero. SciPy's HiGHS
solver independently returns the same limiting solution:

```text
Projective-scaling solution: [0.  0.5 0.  0.5]
Objective: 1.899e-10
Equality residual: 0.000e+00
Iterations: 77

SciPy HiGHS optimum: [0.  0.5 0.  0.5]
SciPy objective: 0.000e+00
```

## Tests

```bash
python3 -m pytest test_karmarkar_demo.py -v
```

The six tests cover convergence, preservation of canonical feasibility,
strictly decreasing objective values, invalid step fractions, rejection of a
noncanonical starting point, and the SciPy cross-check.

## Files

- `karmarkar_demo.py` — projective-scaling implementation and runnable example
- `test_karmarkar_demo.py` — focused unit and subprocess tests
- `requirements.txt` — NumPy, SciPy, and pytest

## References

- N. Karmarkar, “A New Polynomial-Time Algorithm for Linear Programming,”
  *Combinatorica* 4(4), 1984: https://doi.org/10.1007/BF02579150
- S. Mehrotra, “On the Implementation of a Primal-Dual Interior Point Method,”
  *SIAM Journal on Optimization* 2(4), 1992: https://doi.org/10.1137/0802028
