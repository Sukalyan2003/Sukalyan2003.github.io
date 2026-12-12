"""
dct_demo.py: the discrete cosine transform, from the definition.

Educational, standard library only. It shows three things:
  1. The DCT-II rewrites N samples as N weights on cosine shapes, and the
     inverse gets the samples back exactly (it is lossless on its own).
  2. For smooth data, most of the energy lands in a few low-frequency weights,
     much more so than with the discrete Fourier transform (DFT), whose
     implied wrap-around creates a jump at the block edge.
  3. JPEG-style compression: quantise an 8x8 block's DCT weights with the
     standard luminance table, count the zeros, and rebuild the block.

This is not a JPEG codec: no colour conversion, zigzag entropy coding or
Huffman tables. Real codecs use fast factorisations or integer approximations.
"""

from __future__ import annotations

import cmath
import math

# ---------------------------------------------------------------------------
# 1-D transforms
# ---------------------------------------------------------------------------

def dct(x: list[float]) -> list[float]:
    """Orthonormal DCT-II: X_k = a_k * sum_n x_n cos(pi (2n+1) k / 2N)."""
    n_len = len(x)
    out = []
    for k in range(n_len):
        scale = math.sqrt(1 / n_len) if k == 0 else math.sqrt(2 / n_len)
        out.append(scale * sum(v * math.cos(math.pi * (2 * n + 1) * k / (2 * n_len))
                               for n, v in enumerate(x)))
    return out


def idct(coeffs: list[float]) -> list[float]:
    """Inverse of dct() (an orthonormal DCT-III)."""
    n_len = len(coeffs)
    out = []
    for n in range(n_len):
        total = 0.0
        for k, c in enumerate(coeffs):
            scale = math.sqrt(1 / n_len) if k == 0 else math.sqrt(2 / n_len)
            total += scale * c * math.cos(math.pi * (2 * n + 1) * k / (2 * n_len))
        out.append(total)
    return out


def basis(k: int, n_len: int = 8) -> list[float]:
    """The k-th cosine shape the DCT measures against."""
    scale = math.sqrt(1 / n_len) if k == 0 else math.sqrt(2 / n_len)
    return [scale * math.cos(math.pi * (2 * n + 1) * k / (2 * n_len)) for n in range(n_len)]


def dft(x: list[float]) -> list[complex]:
    """Unitary DFT, for comparison."""
    n_len = len(x)
    return [sum(v * cmath.exp(-2j * math.pi * k * n / n_len) for n, v in enumerate(x)) / math.sqrt(n_len)
            for k in range(n_len)]


def idft(coeffs: list[complex]) -> list[float]:
    n_len = len(coeffs)
    return [(sum(c * cmath.exp(2j * math.pi * k * n / n_len) for k, c in enumerate(coeffs))
             / math.sqrt(n_len)).real for n in range(n_len)]


def keep_largest(coeffs, count: int):
    """Zero all but the `count` largest-magnitude coefficients."""
    order = sorted(range(len(coeffs)), key=lambda i: -abs(coeffs[i]))
    kept = set(order[:count])
    return [c if i in kept else 0 for i, c in enumerate(coeffs)]


def keep_lowest(coeffs, count: int):
    """Keep only the first `count` coefficients (lowest frequencies)."""
    return [c if i < count else 0 for i, c in enumerate(coeffs)]


def keep_lowest_dft(coeffs, count: int):
    """Keep the lowest DFT frequencies, taking conjugate pairs together so the result stays real."""
    n_len = len(coeffs)
    order = [0]
    for f in range(1, n_len // 2 + 1):
        order += [f] if f == n_len - f else [f, n_len - f]
    kept = set(order[:count])
    return [c if i in kept else 0 for i, c in enumerate(coeffs)]


def energy_share(coeffs, count: int) -> float:
    """Fraction of total energy in the `count` largest coefficients."""
    energies = sorted((abs(c) ** 2 for c in coeffs), reverse=True)
    return sum(energies[:count]) / sum(energies)


def max_error(a, b) -> float:
    return max(abs(u - v) for u, v in zip(a, b))


# ---------------------------------------------------------------------------
# 2-D (8x8) transforms and JPEG-style quantisation
# ---------------------------------------------------------------------------

def dct2(block):
    rows = [dct(r) for r in block]
    cols = [dct([rows[i][j] for i in range(len(rows))]) for j in range(len(rows[0]))]
    return [[cols[j][i] for j in range(len(cols))] for i in range(len(cols[0]))]


def idct2(coeffs):
    cols = [idct([coeffs[i][j] for i in range(len(coeffs))]) for j in range(len(coeffs[0]))]
    rows = [[cols[j][i] for j in range(len(cols))] for i in range(len(cols[0]))]
    return [idct(r) for r in rows]


# Example luminance quantisation table from ITU-T T.81 (JPEG), Annex K, Table K.1.
JPEG_LUMA_Q = [
    [16, 11, 10, 16, 24, 40, 51, 61],
    [12, 12, 14, 19, 26, 58, 60, 55],
    [14, 13, 16, 24, 40, 57, 69, 56],
    [14, 17, 22, 29, 51, 87, 80, 62],
    [18, 22, 37, 56, 68, 109, 103, 77],
    [24, 35, 55, 64, 81, 104, 113, 92],
    [49, 64, 78, 87, 103, 121, 120, 101],
    [72, 92, 95, 98, 112, 100, 103, 99],
]


def sample_block() -> list[list[int]]:
    """A smooth 8x8 patch: a gentle diagonal gradient with a soft bright blob."""
    block = []
    for i in range(8):
        row = []
        for j in range(8):
            v = 90 + 6 * i + 4 * j + 60 * math.exp(-((i - 3.5) ** 2 + (j - 4.5) ** 2) / 6)
            row.append(int(round(v)))
        block.append(row)
    return block


def jpeg_quantise(block):
    """Level-shift by 128, DCT, divide by the table and round."""
    shifted = [[v - 128 for v in row] for row in block]
    coeffs = dct2(shifted)
    return [[round(coeffs[i][j] / JPEG_LUMA_Q[i][j]) for j in range(8)] for i in range(8)]


def jpeg_reconstruct(levels):
    coeffs = [[levels[i][j] * JPEG_LUMA_Q[i][j] for j in range(8)] for i in range(8)]
    return [[min(255, max(0, round(v + 128))) for v in row] for row in idct2(coeffs)]


def psnr(a, b) -> float:
    mse = sum((x - y) ** 2 for ra, rb in zip(a, b) for x, y in zip(ra, rb)) / 64
    return float('inf') if mse == 0 else 10 * math.log10(255 ** 2 / mse)


# ---------------------------------------------------------------------------

SIGNAL = [52, 58, 66, 75, 83, 90, 95, 99]   # one smooth row of brightness values


def main() -> None:
    print("=" * 64)
    print("  Discrete cosine transform (Ahmed, Natarajan & Rao, 1974)")
    print("=" * 64)
    c = dct(SIGNAL)
    print(f"\nSignal (8 samples):     {SIGNAL}")
    print("DCT weights:            [" + ", ".join(f"{v:7.2f}" for v in c) + "]")
    back = idct(c)
    print(f"Inverse DCT max error:  {max_error(SIGNAL, back):.1e}  (the transform itself loses nothing)")

    f = dft(SIGNAL)
    print("\nKeep only the 3 lowest-frequency numbers and rebuild")
    print("(DFT: the average plus one conjugate pair, also 3 real numbers):")
    dct_approx = idct(keep_lowest(c, 3))
    dft_approx = idft(keep_lowest_dft(f, 3))
    print("  DCT  -> [" + ", ".join(f"{v:5.1f}" for v in dct_approx) + f"]  max error {max_error(SIGNAL, dct_approx):5.1f}")
    print("  DFT  -> [" + ", ".join(f"{v:5.1f}" for v in dft_approx) + f"]  max error {max_error(SIGNAL, dft_approx):5.1f}")
    print(f"Energy outside the average and first frequency: DCT {1 - energy_share(c, 2):.5f}, DFT {1 - energy_share(f, 3):.5f}")
    print("The DFT treats the row as repeating, so it has to model a jump from 99 back to 52.")

    block = sample_block()
    levels = jpeg_quantise(block)
    zeros = sum(v == 0 for row in levels for v in row)
    rebuilt = jpeg_reconstruct(levels)
    print("\n8x8 block, JPEG-style quantisation (ITU-T T.81 Annex K luminance table):")
    for row in levels:
        print("  " + " ".join(f"{v:4d}" for v in row))
    print(f"Zero coefficients: {zeros} of 64")
    print(f"Largest pixel error after rebuilding: {max_error(sum(block, []), sum(rebuilt, []))}")
    print(f"PSNR: {psnr(block, rebuilt):.1f} dB")


if __name__ == "__main__":
    main()
