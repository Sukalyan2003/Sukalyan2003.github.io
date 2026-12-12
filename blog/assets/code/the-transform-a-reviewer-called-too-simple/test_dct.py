"""Tests for dct_demo.py. Run with: python3 -m pytest test_dct.py"""

import cmath
import math
import random

from dct_demo import (
    SIGNAL, basis, dct, dct2, dft, idct, idct2, idft, jpeg_quantise, jpeg_reconstruct,
    keep_lowest, keep_lowest_dft, max_error, sample_block,
)


def test_dct_matches_mirrored_dft():
    """Independent route: DCT-II from the DFT of the mirror-extended signal."""
    rng = random.Random(4)
    for n_len in (4, 8, 16):
        x = [rng.uniform(-50, 50) for _ in range(n_len)]
        y = x + x[::-1]
        for k in range(n_len):
            yk = sum(v * cmath.exp(-1j * math.pi * k * n / n_len) for n, v in enumerate(y))
            raw = (cmath.exp(-1j * math.pi * k / (2 * n_len)) * yk).real / 2
            scale = math.sqrt(1 / n_len) if k == 0 else math.sqrt(2 / n_len)
            assert abs(dct(x)[k] - scale * raw) < 1e-9


def test_basis_is_orthonormal_and_inverse_is_exact():
    for i in range(8):
        for j in range(8):
            dot = sum(a * b for a, b in zip(basis(i), basis(j)))
            assert abs(dot - (1 if i == j else 0)) < 1e-12
    assert max_error(idct(dct(SIGNAL)), SIGNAL) < 1e-9
    block = sample_block()
    assert max_error(sum(idct2(dct2(block)), []), sum(block, [])) < 1e-9


def test_energy_is_preserved():
    c = dct(SIGNAL)
    assert abs(sum(v * v for v in c) - sum(v * v for v in SIGNAL)) < 1e-6


def test_dct_beats_dft_at_equal_budget_on_smooth_row():
    c, f = dct(SIGNAL), dft(SIGNAL)
    err_dct = max_error(SIGNAL, idct(keep_lowest(c, 3)))
    err_dft = max_error(SIGNAL, idft(keep_lowest_dft(f, 3)))
    assert err_dct < 1.5 and err_dft > 10 * err_dct


def test_jpeg_quantisation_zeros_and_quality():
    block = sample_block()
    levels = jpeg_quantise(block)
    zeros = sum(v == 0 for row in levels for v in row)
    assert zeros == 54
    rebuilt = jpeg_reconstruct(levels)
    assert max_error(sum(block, []), sum(rebuilt, [])) <= 8
