---
title: "The Transform a Reviewer Called Too Simple"
slug: "the-transform-a-reviewer-called-too-simple"
section: "unsung-bits"
seriesOrder: 8
description: "In 1972 the National Science Foundation declined to fund Nasir Ahmed's cosine transform. Two years later it was in print, and today it sits under every JPEG photo."
tags: ["signal-processing", "data-compression", "computer-science-history", "india", "unsung-bits", "mathematics", "jpeg"]
cover: "img/the-transform-a-reviewer-called-too-simple/dct-64-patterns.webp"
coverAlt: "The 64 two-dimensional cosine patterns of an 8×8 DCT, from a flat tile to a fine checkerboard."
datePublished: "2026-12-12T06:11:54.104Z"
---

## TL;DR

- Most of a photo is smooth. If you describe a small patch of it as a mix of gentle waves instead of pixel by pixel, a few numbers carry almost all of it.
- The discrete cosine transform (DCT), published by Nasir Ahmed, T. Natarajan and K. R. Rao in 1974, is the way of doing that which won. JPEG is built on it, video coding adopted it, and a close relative, the MDCT, runs inside AAC, Vorbis, Opus and MP3.
- The DCT itself throws nothing away. Compression comes afterwards, when the weights are rounded and most of the small ones become zero.
- Ahmed's 1972 grant proposal for the idea was turned down. He recalls one reviewer calling it "too simple".

Ahmed wrote a proposal to the National Science Foundation in early 1972. He wanted to study a "cosine transform". NSF didn't fund it. "I recall one reviewer's comment to the effect that the whole idea seemed 'too simple,'" he wrote in 1991. [Ahmed, *Digital Signal Processing* 1:4–5, 1991](https://www.cse.iitd.ac.in/~pkalra/siv864-2019/assignment/DCT-History.pdf)

The DCT *is* simple, which turned out to be the feature. 

## Three people and one summer

Nasir Ahmed was born in Bangalore in 1940. He took a bachelor's degree in electrical engineering from the University of Mysore in 1961, then a master's and a PhD from the University of New Mexico in 1963 and 1966. After two years at Honeywell's research centre in Minnesota, he joined Kansas State University in 1968, which is where the DCT happened. He moved to the University of New Mexico in 1983 and later chaired its electrical and computer engineering department. [Ahmed 1991, author note](https://www.cse.iitd.ac.in/~pkalra/siv864-2019/assignment/DCT-History.pdf)

When NSF said no, he didn't drop it. "Hence I decided to work on this problem with my Ph.D. student Mr. T. Natarajan and my friend Dr. Ram Mohan Rao at the University of Texas at Arlington. In fact, I remember dedicating the whole summer of 1973 to work on this problem." The paper's own footnote says it was received in January 1973 and revised in June, so the summer he remembers and the dates on the paper don't quite line up. [Ahmed, Natarajan & Rao 1974, p. 90](https://www.cse.iitd.ac.in/~pkalra/col783-2017/DCT-Paper.pdf) Rao, K. R. Rao on the paper, went on to spend decades on transform coding at UT Arlington. [Wikipedia, K. R. Rao](https://en.wikipedia.org/wiki/K._R._Rao) Natarajan was Ahmed's doctoral student.

They sent the result to *IEEE Transactions on Computers* as a short correspondence item, Ahmed says, "in order to get it published with minimum delay." It appeared in January 1974, four pages long. [Ahmed, Natarajan & Rao, IEEE Trans. Computers C-23(1):90–93, 1974](https://doi.org/10.1109/T-C.1974.223784)

"Little did we realize at that time that the resulting 'DCT' would be widely used in the future!"

## Why anyone wanted a new transform

In the late 1960s and early 1970s, image compression research was full of *orthogonal transforms*: ways of rewriting a block of pixel values as a different list of numbers, with nothing lost and nothing added. The hope is that in the new list, a few numbers are large and the rest are small enough to drop.

Researchers already knew which transform was best at that, at least on paper. For a standard model of image data, where neighbouring pixels are strongly correlated, the Karhunen–Loève transform (KLT) packs the most energy into the fewest numbers. The catch, in Ahmed's words: "the KLT was indeed the optimal transform on the basis of the mean-square-error criterion and the first-order Markov process model, and yet there was no efficient algorithm available to compute it." The KLT depends on the statistics of the data, so you have to work out its shapes for every kind of image, and there is no fast shortcut to apply them.

So the question Ahmed set himself was narrow and practical: is there a fixed transform, the same for every image and fast to compute, that does nearly as well as the KLT? He found his way in through Chebyshev interpolation, out of a numerical-analysis textbook, and the cosines that came out of it looked a lot like the KLT's shapes for exactly the correlations that real images have.

## Eight numbers, eight cosines

Take one row of eight brightness values from a smooth part of a photo. The demo uses this one:

```text
52  58  66  75  83  90  95  99
```

The DCT asks how much of each of eight cosine shapes is in that row. Shape 0 is flat. Shape 1 is half a cosine wave, falling from one end to the other. Shape 2 is a full wave, and so on, each one wigglier than the last. For N samples x₀ … x_{N−1}, the weight on shape k is

$$
X_k = a_k \sum_{n=0}^{N-1} x_n \cos\!\left(\frac{\pi (2n+1) k}{2N}\right),
\qquad a_0 = \sqrt{1/N},\; a_k = \sqrt{2/N}\ (k \ge 1).
$$

Read it in order. For shape k, sample the cosine at the eight sample positions, multiply each pixel by the matching sample, and add. The factor a_k scales things so the eight shapes are perpendicular, unit-length vectors. That makes the transform a pure rotation of the eight numbers: total energy (the sum of squares) is unchanged, and the inverse is just the same shapes added back up with their weights.

For the row above, the weights come out as

```text
218.50  -45.88  -3.81  -1.94  0.00  -0.58  0.05  -0.36
```

![Eight small plots of the cosine shapes 0 to 7, each sampled at eight points, labelled with the row's weight on that shape. Shapes 0 and 1 carry weights 218.50 and -45.88; the other six are all under 4 in size.](img/the-transform-a-reviewer-called-too-simple/cosine-shapes.webp "The eight cosine shapes and the row's weight on each. Only the flat shape and the half-wave carry anything much.")

The first number is the average brightness, scaled. The second says "falling to rising, quite a lot", which is the ramp. Everything after that is small. Run the inverse on all eight weights and you get the row back with an error of about 2 × 10⁻¹³, which is floating-point rounding. **The DCT itself loses nothing.** Compression is a separate step. Each weight is divided by a step size and rounded, which nudges the big ones and turns most small ones into zeros, and then what's left is coded compactly.

Keep only the first three weights and rebuild, and the worst pixel is off by 1.0 out of a range of 52 to 99.

## Why cosines and not Fourier

The obvious alternative was the discrete Fourier transform (DFT), which also rewrites a block as a mix of waves and had a famous fast algorithm. The difference is what each one assumes happens past the edge of the block.

The DFT treats the block as if it repeats forever: 52 … 99, then 52 … 99 again. Our row climbs smoothly to 99 and then, as far as the DFT is concerned, falls straight back to 52. Describing that cliff takes a lot of high-frequency waves. The DCT behaves as if the block is followed by its own mirror image: 52 … 99, then 99 … 52. No cliff, so no wasted waves. (The demo's tests check this exactly: the DCT can be read off the DFT of the block followed by its reverse, after a phase shift and rescaling.)

On the same row, give each method the same budget of three real numbers: the DCT's three lowest weights, or the DFT's average plus its lowest frequency pair. The DCT version is off by at most 1.0. The DFT version is off by 16.1, mostly at the ends, where it's trying to bend back towards the cliff.

![Left: the row continued past its edge, once as a repeat with a cliff from 99 down to 52 and once as a mirror image with no cliff. Right: the row rebuilt from three numbers, where the DCT version tracks it closely and the DFT version misses by up to 16.1 at the ends.](img/the-transform-a-reviewer-called-too-simple/dct-vs-dft-edges.webp "What each transform assumes past the edge, and what three numbers buy each of them.")

The cosines also land close to the KLT. In the standard model of image data, where each pixel is strongly correlated with its neighbour (a first-order Markov model with correlation near 1), the KLT's best shapes come out very close to these cosines. Ahmed had the same doubts you might: "The results that we got appeared too good to be true." He took them to Harry Andrews, one of the leading image-coding researchers, at a conference in New Orleans. Andrews suggested testing it with the rate-distortion criterion and sent him the program to do it. "The results again showed that this transform performed better than all the others, and its performance compared very closely with that of the KLT."

## From a transform to a JPEG

I met this in Image Processing, a third-year course that most people I studied with hated. It was one of my favourite courses in the entire degree.

I wrote up the rest of the image pipeline from that course, colour spaces and PNG included, in [How Images Work](/blog/how-images-work/). This post is about the one step in the middle.

Images are two-dimensional, so baseline JPEG cuts a picture into 8×8 blocks and applies the DCT along every row and then every column. That gives 64 weights per block, from flat in the top-left corner to a fine checkerboard in the bottom-right.

![An 8 by 8 grid of greyscale patterns. The top-left is flat grey; moving right adds vertical stripes, moving down adds horizontal stripes, and the bottom-right is a fine checkerboard.](img/the-transform-a-reviewer-called-too-simple/dct-64-patterns.webp "The 64 patterns an 8×8 block is rewritten in. Every 8×8 block of a JPEG is some mix of these.")

Then comes the step that actually throws information away. Each weight is divided by a number from a *quantisation table* and rounded. The table is gentle on the top-left weights, which matter most to the eye, and harsh on the fine-detail ones. The JPEG standard gives an example table in its Annex K, and notes that the tables there are examples, not requirements. [ITU-T T.81](https://www.digicamsoft.com/itu/itu-t81-147.html)

The demo runs this on a smooth 8×8 patch (a gentle gradient with a soft highlight) using that example table. Of the 64 weights, 54 round to exactly zero. Rebuild the block from what's left and the worst pixel is off by 7 on a 0–255 scale, a peak signal-to-noise ratio of 42.2 dB. Those 54 zeros are what the rest of JPEG then stores in a few bits, by reading the block in a zigzag and coding runs of zeros.

![Four panels: the smooth 8 by 8 test patch, a heat map of its 64 DCT weights with the large ones in the top-left, the quantised weights with only 10 non-zero numbers, and the rebuilt patch, which looks the same as the original.](img/the-transform-a-reviewer-called-too-simple/jpeg-block-pipeline.webp "The demo's patch through the DCT, the Annex K table and back. 54 of 64 weights round to zero; the worst pixel moves by 7.")

Real photos have edges, and an edge needs many weights. Quantising those weights is where JPEG's familiar ringing around sharp lines comes from. The DCT is excellent on smooth content, not magic on everything.

![A synthetic test image with a sky gradient, a soft sun, a dark hill and the text 8×8, saved as JPEG at qualities 75, 25 and 5. Magnified crops of the text show ringing around the strokes at 25 and visible 8 by 8 blocks at 5.](img/the-transform-a-reviewer-called-too-simple/jpeg-quality-ladder.webp "One test image at falling JPEG quality. The smooth sky survives longest; the hard edges of the text ring first, then break into blocks.")

In the animation, the row is built out of its cosine shapes one at a time, the DCT and DFT get the same three-number budget, and then 54 of the block's 64 weights go dark.

![A row of eight brightness values is built from cosine shapes one at a time, the DCT and DFT rebuild it from three numbers each, and 54 of an 8×8 block's 64 weights go dark.](/blog/assets/media/the-transform-a-reviewer-called-too-simple/dct-compaction.mp4 "The DCT on one row and one block. Press play to watch the animation.")

## Where it ended up

Baseline JPEG, standardised in 1992, uses the 8×8 DCT at its core. Video standards adopted DCT-based block coding too, [Wikipedia, DCT](https://en.wikipedia.org/wiki/Discrete_cosine_transform) and a lapped variant, the *modified* DCT, was developed for audio by John Princen, A. W. Johnson and Alan Bradley at the University of Surrey in 1987. The MDCT is in AAC, Vorbis and Opus, and MP3 applies it after a filter bank. [Wikipedia, MDCT](https://en.wikipedia.org/wiki/Modified_discrete_cosine_transform) Strictly, those are descendants with their own inventors, not the 1974 transform itself. The line from one to the other is direct, though.

The DCT is also one of the few results in this series where the credit has been comparatively visible. The Wikipedia articles name Ahmed, IEEE Spectrum has told the "too simple" story, and every textbook that derives JPEG derives the DCT.[IEEE Spectrum](https://spectrum.ieee.org/compression-algorithms)

## Too simple

A lot of this series is about results that needed deep machinery: algebraic geometry, proof checking, lattices. This one needed a good question and a cosine. The question was which fixed transform comes closest to the ideal one while staying cheap. 

---

Run `code/dct_demo.py`, then halve every entry of `JPEG_LUMA_Q` and run it again. The standard says that usually gives an image nearly indistinguishable from the original. Count how many zeros you lose for that.

## Sources & further reading

- Nasir Ahmed, "How I Came Up with the Discrete Cosine Transform," *Digital Signal Processing* 1:4–5, 1991. [PDF](https://www.cse.iitd.ac.in/~pkalra/siv864-2019/assignment/DCT-History.pdf)
- N. Ahmed, T. Natarajan, K. R. Rao, "Discrete Cosine Transform," *IEEE Transactions on Computers* C-23(1):90–93, January 1974. [DOI 10.1109/T-C.1974.223784](https://doi.org/10.1109/T-C.1974.223784)
- ITU-T Recommendation T.81 (1992) | ISO/IEC 10918-1, JPEG, Annex K example quantisation tables. [Scanned page](https://www.digicamsoft.com/itu/itu-t81-147.html)
- J. P. Princen, A. W. Johnson, A. B. Bradley, "Subband/transform coding using filter bank designs based on time domain aliasing cancellation," Proc. IEEE ICASSP 1987, pp. 2161–2164.
- Wikipedia: [Discrete cosine transform](https://en.wikipedia.org/wiki/Discrete_cosine_transform) · [Modified discrete cosine transform](https://en.wikipedia.org/wiki/Modified_discrete_cosine_transform) · [Nasir Ahmed](https://en.wikipedia.org/wiki/Nasir_Ahmed_(engineer)) · [K. R. Rao](https://en.wikipedia.org/wiki/K._R._Rao)
- IEEE Spectrum on the DCT's history. [spectrum.ieee.org](https://spectrum.ieee.org/compression-algorithms)
- Code demo: Python 3, standard library only, in `code/`. See `code/README.md`.

## Get the code

[Download the demo ZIP](/blog/assets/code/the-transform-a-reviewer-called-too-simple/the-transform-a-reviewer-called-too-simple.zip) · [View source on GitHub](https://github.com/Sukalyan2003/Sukalyan2003.github.io/tree/main/blog/assets/code/the-transform-a-reviewer-called-too-simple)

Extract the ZIP and open the `the-transform-a-reviewer-called-too-simple` folder, then run:

```bash
python3 code/dct_demo.py
```

It needs only the Python 3 standard library. The `code/README.md` includes the test command and expected output.
