# Exact Asymptotics of the Number of Jordan Deviation Vectors

Resolution of the open problem of S. P. Glasby, C. E. Praeger, and B. Xia (*J. Algebra* 450, 2016, pp. 570-587; arXiv:1401.2748v3) on the asymptotic size of the number $n_r$ of distinct deviation vectors $\varepsilon(r,s,p)$ of $J_r \otimes J_s$ over $\mathbb{F}_p$ as $s \ge r$ and the prime $p$ vary:

$$\lim_{r \to \infty} \frac{n_r \log r}{r^2} = \frac{\pi^2}{6} + 4 \ln 2 - 2 \approx 2.417522789088.$$

In particular, $\lim_{r \to \infty} n_r / 2^{r-1} = 0$, and $n_r = \Theta(r^2 / \log r)$. We also certify the finite correction $n_6 = 27$ (rather than $24$ in Table 1 of arXiv:1401.2748v3).

## Verification Layers

- **Analytical proofs (`paper/main.tex`, `paper/main.pdf`):** Complete unconditional proofs of the exact level-$k$ cyclic-interval characterization, two-arc formula and symmetries of $P_1$, Type A/B bound, exact $m = 1$ and $m = 2$ counts, explicit prime decoder, and Abel-summation limit via the Prime Number Theorem.
- **Layer 1 (`scripts/verify_zero_float.py`):** AST-clean `(0,0,0)` zero-float exact `int`/`Fraction` verification generating `certs/manifest.json` (including direct $\mathbb{F}_p$ Jordan canonical form of $J_r \otimes J_s$ for $1 \le r \le 6$, all 27 witnesses for $r = 6$, exact $n_r$ up to $r = 500$, and zero-error prime decoding up to $r = 300$).
- **Layer 2 (`scripts/hp_check.py`):** Supplementary 50-digit `mpmath` numerical check generating `certs/hp_manifest.json`.
- **Layer 3 (`tests/test_all.py`, `scripts/check_tex_parity.py`):** `pytest -v -W error` (6/6 passing) and exact LaTeX table parity check against the JSON manifests.
- **Layer 4 (`lean/JordanAsymptotics.lean`):** Pure-`Init` Lean 4.36.0 (`warningAsError = true`, zero Mathlib, `leanchecker --fresh`) formalizing 25 core combinatorial, algebraic, and finite-certificate theorems with axioms strictly contained in `{propext, Quot.sound}`.

## Author and License

Lluis Eriksson (`editor@airr.science`), with AI research and formalization assistance from Google Antigravity. Released under the MIT License (`LICENSE`).
