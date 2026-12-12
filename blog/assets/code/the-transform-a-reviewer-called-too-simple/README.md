# Discrete cosine transform demo

Educational Python 3 demonstration of the DCT-II (Ahmed, Natarajan & Rao, 1974),
standard library only. This is not a JPEG codec: there's no colour conversion,
zigzag ordering or entropy coding.

| File | Purpose |
|------|---------|
| `dct_demo.py` | DCT/IDCT from the definition; DCT vs DFT on a smooth row at an equal budget of three real numbers; JPEG-style quantisation of an 8×8 block with the ITU-T T.81 Annex K example luminance table |
| `test_dct.py` | Tests: DCT equals the DFT of the mirror-extended signal (independent route), orthonormality, exact inverse, energy preservation, compression figures |

## Run

```bash
python3 dct_demo.py
python3 -m pytest test_dct.py
```

## Actual output (Python 3.14.2)

```
================================================================
  Discrete cosine transform (Ahmed, Natarajan & Rao, 1974)
================================================================

Signal (8 samples):     [52, 58, 66, 75, 83, 90, 95, 99]
DCT weights:            [ 218.50,  -45.88,   -3.81,   -1.94,    0.00,   -0.58,    0.05,   -0.36]
Inverse DCT max error:  2.3e-13  (the transform itself loses nothing)

Keep only the 3 lowest-frequency numbers and rebuild
(DFT: the average plus one conjugate pair, also 3 real numbers):
  DCT  -> [ 53.0,  57.4,  65.2,  74.5,  83.5,  90.7,  95.6,  98.0]  max error   1.0
  DFT  -> [ 68.1,  58.6,  60.1,  71.6,  86.4,  95.9,  94.4,  82.9]  max error  16.1
Energy outside the average and first frequency: DCT 0.00038, DFT 0.01226
The DFT treats the row as repeating, so it has to model a jump from 99 back to 52.

8x8 block, JPEG-style quantisation (ITU-T T.81 Annex K luminance table):
     7  -11   -6    1    0    0    0    0
    -9    0    0    0    0    0    0    0
    -6    2    2   -1    0    0    0    0
    -1    0    0    0    0    0    0    0
     0    0    0    0    0    0    0    0
     0    0    0    0    0    0    0    0
     0    0    0    0    0    0    0    0
     0    0    0    0    0    0    0    0
Zero coefficients: 54 of 64
Largest pixel error after rebuilding: 7
PSNR: 42.2 dB
```
