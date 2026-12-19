---
title: "The Man Who Walked Through Walls (of Polytopes)"
slug: "the-man-who-walked-through-walls-of-polytopes"
section: "unsung-bits"
description: "How Narendra Karmarkar's 1984 interior-point algorithm changed what we thought was possible in optimization, and sparked a patent fight that haunted the field for two decades."
tags: ["algorithms", "linear-programming", "optimization", "computer-science-history", "india", "unsung-bits", "mathematics"]
cover: "img/the-man-who-walked-through-walls-of-polytopes/cover.webp"
coverAlt: "A wireframe polytope. A gold path zigzags along its edges from corner to corner, while a blue curve cuts through the inside to the same optimal corner."
seriesOrder: 9
datePublished: "2026-12-19T07:02:14.140Z"
---

## TL;DR

- Khachiyan proved in 1979 that linear programming is polynomial-time; Karmarkar's 1984 breakthrough was a different polynomial-time method that was also computationally competitive.
- Karmarkar moved through the feasible region using projective transformations instead of walking vertices as simplex does.
- The runnable demo implements Karmarkar's own projective step on the normalized form used in his paper, then cross-checks the result with SciPy.
- AT&T's performance claims, specialized KORBX machine, and algorithm patent were consequential and contested.
- Modern solvers keep both simplex and interior-point families because their strengths differ by problem and workflow.

To me, linear programming was: the simplex method, the feasible region, the optimal vertex.

I had no idea that in 1984, a researcher at Bell Labs who had finished his Berkeley PhD the year before submitted a paper showing you could stop walking the edges entirely, that there was another way through the middle, and that this claim landed like a provocation, that people jeered at a symposium, that AT&T immediately filed for a patent, and that the whole thing ended with two million-dollar machines sold to the Pentagon and an earlier Soviet interior-point method that Western researchers had largely missed.

---


## A polynomial-time proof did not replace simplex

In November 1979, a front-page New York Times story announced that a Soviet mathematician named Leonid Khachiyan had proved linear programming could be solved in polynomial time.

"Polynomial time" bounds how work grows with the input's encoded length, including the bits needed to write its numbers. A fixed power of that length is polynomial; a bound like $2^n$ grows exponentially with $n$. "LP is in P" means that linear programming has a polynomial-time algorithm. That is a worst-case guarantee, not a promise to beat another solver on your instance.

The ellipsoid method did not become a competitive general-purpose LP solver as simplex remained much faster on the instances practitioners cared about. You had the theoretical certificate that LP is in P, but not a replacement for the working solver.

This gap between "proven polynomial" and "actually fast" is the whole setup for what happened five years later. ([Wikipedia, Karmarkar's algorithm](https://en.wikipedia.org/wiki/Karmarkar%27s_algorithm))

Karmarkar supplied another polynomial-time method and stimulated implementations that could compete in practice. The performance claims still needed testing.

---

## From IIT Bombay to Bell Labs in six years

Narendra Karmarkar was born in Gwalior, Madhya Pradesh, sources give 1956 or 1957, with Wikipedia's own article contradicting its category listing. He did his B.Tech at IIT Bombay in 1978, his M.S. at Caltech in 1979, and his PhD at UC Berkeley in 1983 under Richard Karp, one of the founding figures in computational complexity. After a postdoc at IBM, he joined AT&T Bell Laboratories in the fall of 1983, one year before the paper. ([Wikipedia, Narendra Karmarkar](https://en.wikipedia.org/wiki/Narendra_Karmarkar))

The standard telling of this story makes him American by the time the paper appears, because that is where it was written.

But note the trajectory: IIT Bombay undergraduate, then Berkeley for the PhD, then Bell Labs. This path, rigorous technical training in India, then graduate work abroad, then a US corporate research lab, is the same route that produced a lot of the work in this series.

Bell Labs in the early 1980s was the kind of place where you could work on something with no obvious product and get left alone. Karmarkar was in the Mathematical Sciences Research Center.

By spring 1984, he had something. He presented it at STOC, the ACM Symposium on the Theory of Computing, that April, and the paper appeared in *Combinatorica* later that year: ["A New Polynomial-Time Algorithm for Linear Programming,"](https://link.springer.com/article/10.1007/BF02579150) Volume 4, pages 373–395.

---

## Why thirty-seven years of simplex was hard to dislodge

Linear programming is how an airline decides which planes fly which routes to minimize fuel, how a factory schedules machines to hit production targets, how a power grid allocates load. Real, expensive decisions, hundreds of variables for a mid-sized scheduling problem, tens of thousands for anything serious.

The **objective** is the quantity to minimize, such as cost. The **constraints** are linear rules the answer must obey, such as limits on fuel, time, or materials. Every answer satisfying all constraints is **feasible**. Together they form a **polyhedron**, an intersection of flat-sided regions; if bounded, it is a **polytope**. A vertex is a corner. For example, $x,y\geq0$ and $x+y\leq1$ describe a triangle. Minimizing $2x+y$ picks its corner $(0,0)$: the cheapest feasible combination.

![A shaded triangle with corners (0, 0) at cost 0, (0, 1) at cost 1 and (1, 0) at cost 2. Dashed lines of equal cost 2x + y run diagonally across it; the corner (0, 0) is marked as the cheapest.](img/the-man-who-walked-through-walls-of-polytopes/lp-triangle.webp "The post's small example. Each dashed line is a set of points with the same cost, and the cheapest feasible point is a corner.")

The simplex method (George Dantzig, 1947) answers that by walking. It starts at a vertex, moves along edges to adjacent vertices, always improving the objective, until no improvement is possible. In practice, this works startlingly well. A **pivot** replaces one basic variable with another, moving to a neighbouring basic solution; degeneracy can leave the geometric point unchanged. Practical speed depends on the instance and pivot rule.

But in 1972, Klee and Minty built an LP with n variables that forced simplex, using the standard pivot rule, to visit all 2ⁿ vertices before finding the optimum. Exponential worst case. Later researchers found better pivot rules that avoid that particular trap, but no pivot rule has ever been proved polynomial on all inputs. The gap between excellent practice and exponential worst-case sat open for decades.

![A stretched three-dimensional box with eight numbered corners. A gold path starts at corner 1 at the origin and visits all eight corners in order before stopping at corner 8; the objective rises 0, 20, 30, 50, 75, 95, 105, 125.](img/the-man-who-walked-through-walls-of-polytopes/klee-minty-path.webp "A three-variable Klee–Minty cube, run through a simplex that always enters on the largest coefficient. It stops at every one of the 2³ corners before the optimum.")

Simplex can be excellent in practice despite exponential worst cases for familiar pivot rules. A universal claim about which family wins would need a defined benchmark.

---

## Change the coordinates before taking the step

Simplex hugs the surface of the polytope, hopping from corner to corner. The ellipsoid method maintains and shrinks an enclosing ellipsoid; its trial centres need not be feasible. Karmarkar's algorithm starts in the *interior* of the feasible region and stays there, moving through the middle toward the optimum.

```mermaid
flowchart TD
    P["Linear program<br/>objective plus constraints"]
    P --> S["Simplex family<br/>move between boundary vertices"]
    P --> K["Karmarkar 1984<br/>projective steps through the interior"]
    P --> A["Demo in this post<br/>Karmarkar's normalized form"]
    K --> G["Polynomial-<br/>time guarantee<br/>for Karmarkar's<br/>normalized method"]
    A --> C["Projectively recenter<br/>step, then map back"]
```

At each step, a **projective transformation** changes coordinates by rescaling and renormalizing them. It sends the current positive point to the equal-coordinate centre of the standard simplex, the region $\sum_i x_i=1$, $x_i\geq0$. It does not make the point equidistant from every original constraint.

Think of $(0.1,0.4,0.1,0.4)$. Dividing each coordinate by its current value gives $(1,1,1,1)$; normalizing gives $(1/4,1/4,1/4,1/4)$. Around that centre there is a known safe sphere. The algorithm projects the downhill cost direction onto the directions preserving the transformed equalities, then steps within that sphere. **Projection** removes movement that would break a constraint. The inverse map returns the step to the original coordinates. Repeat. [Karmarkar, 1984, sections 1.4 and 2](https://www.stat.uchicago.edu/~lekheng/courses/302/classics/karmarkar.pdf)


In the animation, one step starts from (0.1, 0.4, 0.1, 0.4), drawn in the plane of the first and third coordinates. The safe region around the point starts lopsided against two walls. The warp turns it into a round ball centred on the point, the step goes straight downhill inside it, and warping back leaves the point closer to the zero-cost corner. The demo's own run from the equal-coordinate start then heads for that corner. The simplex edge-walk drawn at the end is illustrative.

![A point in a square drawn in its first and third coordinates. Its safe region starts as a lopsided ellipse against two walls; after the projective warp the ellipse sits centred on the point, the point steps straight downhill, and warping back leaves it closer to the cheapest corner. The demo's run from the centre of the square then heads to that corner, beside a dashed simplex path along the edges.](/blog/assets/media/the-man-who-walked-through-walls-of-polytopes/projective-step.mp4 "One projective step, then the demo's full run. Press play to watch the animation.")

A **potential function** is a progress score used in the proof, combining the objective with logarithms of the coordinates. Karmarkar proves a guaranteed additive decrease in this potential per iteration under the paper's conditions. The proof then bounds how many such decreases are needed; this is not a fixed fractional decrease in the demo's raw objective. [Karmarkar, 1984, section 3](https://www.stat.uchicago.edu/~lekheng/courses/302/classics/karmarkar.pdf)

The resulting complexity was $O(n^{3.5}L)$ arithmetic operations, where $n$ is the number of variables and $L$ measures how many bits are required to write the input numbers. The notation suppresses constant factors and lower-order work; its point is how the cost scales. Compare that with the then-current bound for Khachiyan's ellipsoid method. ([Karmarkar 1984, *Combinatorica* 4(4): 373–395](https://link.springer.com/article/10.1007/BF02579150))


The catch is the starting format. Here $\mathbf{x}$ lists the $n$ decision variables, $\mathbf{c}$ their costs, and $\mathbf{c}^{\mathsf T}\mathbf{x}$ means their weighted sum. The matrix $A$ stores the equality constraints. The notation $\mathbf{x}\geq0$ means every coordinate is non-negative. Karmarkar writes the problem in a normalized **canonical form**:

$$
\begin{aligned}
\text{minimize}\quad & \mathbf{c}^{\mathsf T}\mathbf{x} \\
\text{subject to}\quad & A\mathbf{x}=0, \\
& \sum_i x_i=1, \\
& \mathbf{x}\geq 0
\end{aligned}
$$

The equal-coordinate point $(1/n,\ldots,1/n)$ must be feasible, and the optimum is normalized to zero. A general LP can be transformed into this form, but that conversion and the paper's exact termination machinery are substantial algorithms of their own.

The code in `code/` implements Karmarkar's actual projective loop on a four-variable canonical problem. At each iteration it places the current coordinates on the diagonal of a matrix $D$, uses the projective map to send the current point to the centre, removes the part of the cost direction that would violate the constraints, steps inside the simplex's safe inscribed sphere, and maps back. The objective falls from $0.5$ to about $10^{-10}$ while every iterate remains feasible. SciPy's HiGHS solver independently finds the same limiting solution. The returned trace can also stop at an iteration limit or a small projected direction; check the objective and residuals before interpreting an arbitrary run as converged.

![A line on a logarithmic scale falling from 0.50 at iteration 0 to 1.9 × 10⁻¹⁰ at iteration 77, curving at first and then nearly straight.](img/the-man-who-walked-through-walls-of-polytopes/demo-convergence.webp "The demo's own trace: the objective after each projective step.")


For this symmetric example, x1 = x3 = objective/2. The animation uses the actual demo trace, not a generic interior-point path. The second sequence is included in the same animation above.


---

## The performance claim needed a benchmark

The practical question was whether interior-point implementations could beat the simplex solvers engineers already trusted. A polynomial-time theorem does not answer that question. You need the same problem instances, stopping criteria, machine, and comparison code.

A [contemporary account by Matthew Saltzman, later archived by CMU](https://www.cs.cmu.edu/afs/cs/academic/class/15850c-s96/www/interiorpoint.txt), describes disputed performance claims and the effort to produce independent implementations. It also emphasizes the expensive linear algebra inside each iteration: fewer steps do not automatically mean less runtime.

AT&T built KORBX, a multiprocessor package running variants of the method. Saltzman reported two systems sold at the original $8.9 million price. That is his contemporary report, not a verified lifetime sales count. Comparing a specialized parallel package with a solver on a different machine would also mix hardware and algorithmic effects.

The commercial strategy failed. The mathematical work prompted both new interior-point implementations and improvements to simplex. Saltzman's account describes the two families trading places on different classes of problems, rather than one eliminating the other.

---

## AT&T patented an algorithm (US 4,744,028), and the field reacted badly

In April 1985, AT&T filed for a patent on Karmarkar's algorithm. [US Patent 4,744,028](https://patents.google.com/patent/US4744028A/en), "Methods and apparatus for efficient resource allocation", was filed April 19, 1985, and granted May 10, 1988.

The mathematical community reacted with alarm. RSA co-inventor Ronald Rivest argued that algorithms should not be patentable, that they are mathematical discoveries, not inventions. The granted document describes resource-allocation methods and apparatus. Its wording and grant do not by themselves explain which objections were considered or establish that any related algorithm was covered. Philip Gill and colleagues raised a prior art argument: under suitable parameter choices, they contended, Karmarkar's method reduces to a projected Newton barrier method with a logarithmic barrier function, techniques related to Fiacco–McCormick from the 1960s. The patent was maintained anyway. ([ESP Wiki, Karmarkar patent](https://wiki.endsoftwarepatents.org/wiki/Karmarkar_patent))

Here is the part that actually bothers me: Saltzman argued in the discussion archived by CMU that the ingredients of practical implementations were already in the open literature. Which makes the patent's contribution to disclosure essentially nil. Patents are supposed to trade secrets for publication; if there was nothing to trade, what was the bargain? Saltzman described XMP paying for a licence while doubting it could afford a court challenge.

AT&T's KORBX commercial strategy failed. The algorithm's theoretical influence succeeded on its own terms. The [patent record](https://patents.google.com/patent/US4744028A/en) now lists it as expired. ([Saltzman discussion, archived by CMU](https://www.cs.cmu.edu/afs/cs/academic/class/15850c-s96/www/interiorpoint.txt))

---

## The field didn't pick interior-point over simplex

Sanjay Mehrotra's 1992 **primal-dual predictor-corrector method** became an influential practical approach. The **primal** is the original allocation problem. Its **dual** attaches prices to the constraints and supplies a bound on the best achievable cost. Solving both lets you compare a candidate plan with a certificate of how much improvement is still possible.

For a standard-form LP with positive primal variables $x_i$, positive dual slacks $s_i$, and $n$ variables, define the average complementarity

$$
\mu=\frac{1}{n}\sum_{i=1}^{n}x_i s_i.
$$

A dual slack measures the remaining margin in a dual inequality. At an optimum the products $x_i s_i$ vanish. For feasible primal and dual points, their sum is the **duality gap**, the difference between the two objective values. The **central path** replaces zero products by $x_i s_i=\mu>0$, balancing progress with distance from the non-negativity boundary as $\mu$ decreases.

![A five-sided feasible region. A gold curve starts near its middle and bends up to the optimal corner at (4/3, 8/3); a dashed coral line reaches the same corner along the boundary through three other corners.](img/the-man-who-walked-through-walls-of-polytopes/central-path.webp "A two-variable example. The central path, computed for falling μ, stays inside the region until it reaches the optimum; the dashed edge walk is drawn for comparison.")

The **predictor** first computes an aggressive Newton direction toward the zero-product equations, without a centering term. Newton's method solves a local linear approximation. A trial step estimates how much complementarity can decrease while the variables stay positive.

The **corrector** uses that trial to choose a centering strength and account for the second-order product $\Delta x_i\Delta s_i$ omitted by the linear approximation. Combine the directions, choose a positivity-preserving step length, and update. The matrix factorization, the expensive decomposition used to solve the linear system, can be reused for the correction. The predictor is therefore a trial calculation, not a committed move that the corrector later undoes. [Mehrotra, 1992](https://doi.org/10.1137/0802028); [predictor-corrector derivation](https://plato.asu.edu/papers/paper97/node13.html)

This is a different mechanism from Karmarkar's projective recentering. Solver implementations add their own refinements, and interior-point does not universally beat simplex. A **warm start** reuses information from a nearby solved problem; a **cold start** begins without that information. Repeated related LPs often favour simplex warm starts, while large continuous problems may favour interior-point. The useful comparison is workload-specific. [HiGHS algorithms](https://highs.dev/); [Gurobi warm-start options](https://doc.gurobi.com/projects/optimizer/en/current/features/warmstart.html)

---

## An earlier interior-point method from 1967

Dikin's paper. Two pages in *Soviet Mathematics Doklady*. A complete interior-point method for LP, the ancestor of what Western researchers would rediscover nearly two decades later while trying to simplify Karmarkar's approach. I.I. Dikin published it in 1967. It went essentially unknown in the West for eighteen years. In 1988–1989, researchers traced the affine-scaling variant, which had been derived from Karmarkar's method as a simplification, back to this two-page paper. Dikin had been there the whole time. ([Shanno 2009, "Who invented the interior-point method?" *Documenta Mathematica*](https://webdiis.unizar.es/~jcampos/ab/restringido/Who%20invented%20the%20interior-point%20method.pdf))

![A timeline from 1947 to 1992: Dantzig's simplex 1947, Dikin 1967, Klee and Minty 1972, Khachiyan 1979, Karmarkar 1984, AT&T's patent filing 1985, the patent grant and the tracing of Dikin's paper 1988, and Mehrotra 1992.](img/the-man-who-walked-through-walls-of-polytopes/lp-timeline.webp "The dates in this post on one line. Dikin's method came seventeen years before Karmarkar's.")

Cold War literature barriers, language gaps, journals losing readers across borders, the combinatorics of credit are rarely clean.

Karmarkar did not know about Dikin. His projective-scaling method is also not the same as affine scaling, they arrived at "move through the interior" by different routes, and the projective transformation is genuinely Karmarkar's own work.


---


Change the canonical cost vector or constraint row in `code/karmarkar_demo.py`, while keeping the centre feasible and the optimum at zero. Watch how the projective path changes, and add the new case to the tests if it exposes a numerical edge.

## Sources & further reading

- Karmarkar, N. (1984). A new polynomial-time algorithm for linear programming. *Combinatorica* 4(4): 373–395. https://link.springer.com/article/10.1007/BF02579150

- Mehrotra, S. (1992). On the implementation of a primal-dual interior point method. *SIAM Journal on Optimization* 2(4): 575–601. https://doi.org/10.1137/0802028

- US Patent 4,744,028, "Methods and apparatus for efficient resource allocation." https://patents.google.com/patent/US4744028A/en

- Wikipedia, Karmarkar's algorithm. https://en.wikipedia.org/wiki/Karmarkar%27s_algorithm

- Wikipedia, Narendra Karmarkar. https://en.wikipedia.org/wiki/Narendra_Karmarkar

- ESP Wiki, Karmarkar patent. https://wiki.endsoftwarepatents.org/wiki/Karmarkar_patent

- Matthew Saltzman, early-1990s discussion of interior-point methods and patents, forwarded in 1994 and archived by CMU. https://www.cs.cmu.edu/afs/cs/academic/class/15850c-s96/www/interiorpoint.txt

- The AT&T KORBX System (IEEE / Bell Labs Tech Journal, 1989). https://ieeexplore.ieee.org/document/6771286

- Dikin, I.I. (1967). Iterative solution of problems of linear and quadratic programming. *Soviet Mathematics Doklady* 8: 674–675.

- Shanno, D. (2009). Who invented the interior-point method? *Documenta Mathematica* (extra vol.), pp. 55–64. https://webdiis.unizar.es/~jcampos/ab/restringido/Who%20invented%20the%20interior-point%20method.pdf

---

- [Karmarkar (1984), original paper, author text hosted by University of Chicago](https://www.stat.uchicago.edu/~lekheng/courses/302/classics/karmarkar.pdf).
- [Predictor-corrector research derivation, section 4.4](https://plato.asu.edu/papers/paper97/node13.html).
- [HiGHS project](https://highs.dev/).
- [Gurobi, Warm Start Options](https://doc.gurobi.com/projects/optimizer/en/current/features/warmstart.html).


## Get the code

[Download the demo ZIP](/blog/assets/code/the-man-who-walked-through-walls-of-polytopes/the-man-who-walked-through-walls-of-polytopes.zip) · [View source on GitHub](https://github.com/Sukalyan2003/Sukalyan2003.github.io/tree/main/blog/assets/code/the-man-who-walked-through-walls-of-polytopes)

Extract the ZIP and open the `the-man-who-walked-through-walls-of-polytopes` folder, then run:

```bash
pip install -r code/requirements.txt
python3 code/karmarkar_demo.py
python3 -m pytest code
```
