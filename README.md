# Exact Asymptotics of the Number of Jordan Deviation Vectors

Resolution of Problem 16 of S. P. Glasby, C. E. Praeger, and B. Xia (*J. Algebra* 450, 2016, pp. 570-587; arXiv:1401.2748v3) on the asymptotic size of the number $n_r$ of distinct deviation vectors $\varepsilon(r,s,p)$ of $J_r \otimes J_s$ over $\mathbb{F}_p$ as $s \ge r$ and the prime $p$ vary:

$$\lim_{r \to \infty} \frac{n_r \log r}{r^2} = \frac{\pi^2}{6} + 4 \ln 2 - 2 \approx 2.417522789088.$$

In particular, $\lim_{r \to \infty} n_r / 2^{r-1} = 0$, and $n_r = \Theta(r^2 / \log r)$. We also certify the finite correction $n_6 = 27$ (rather than $24$ in Table 4, page 15, of arXiv:1401.2748v3).

## Verification Layers

- **External literature imported:** Iima-Iwamatsu determinant formulas and downward recurrence (Theorem 2.2.9 of Iima-Iwamatsu 2009; Equations (4)-(6) and Theorem 15 of arXiv:1401.2748v3) and the classical Prime Number Theorem.
- **Analytical proofs (`paper/main.tex`, `paper/main.pdf`):** Unconditional proofs (conditional only on the imported results above) of injectivity of $z \mapsto \varepsilon$, the exact level-$k$ cyclic-interval characterization, periodicity and duality, the two-arc formula and symmetries of $P_1$, the Type A/B bound, exact $m = 1$ and $m = 2$ counts (including same-prime cross-residue injectivity and $M_y$ realization), the explicit partial prime decoder, and the asymptotic limit via a Riemann-sum sandwich.
- **Layer 1 (`scripts/verify_zero_float.py`):** AST-clean `(0,0,0)` zero-float exact `int`/`Fraction` verification generating `certs/manifest.json` on explicit finite domains (including direct $\mathbb{F}_p$ Jordan canonical form of $J_r \otimes J_s$ for $1 \le r \le 6$, all 27 witnesses for $r = 6$, exact $n_r$ for $r \in \{1,\dots,12\} \cup \{15,20,25,30,40,50,60,80,100,120,150,200,250,300,400,500\}$ with a prime $p \ge 2r-1$, Theorem `thm:m2` exact verification for $2 \le r \le 100$, and zero-error prime decoding on $r \in \{40, 60, 100, 150, 200, 300\}$).
- **Layer 2 (`scripts/hp_check.py`):** Supplementary 50-digit `mpmath` numerical check (with clipped integral over $[\sqrt{r}, 2r]$) generating `certs/hp_manifest.json`.
- **Layer 3 (`tests/test_all.py`, `scripts/check_tex_parity.py`):** `pytest -v -W error` (6/6 passing) and exact LaTeX table parity check against the JSON manifests.
- **Layer 4 (`lean/JordanAsymptotics.lean`):** Pure-`Init` Lean 4.36.0 (`warningAsError = true`, zero Mathlib, `leanchecker --fresh`) proving 25 combinatorial, algebraic, and finite-mask theorems using no axioms outside `{propext, Quot.sound}`.

## Author and License

Lluis Eriksson (`editor@airr.science`), with AI research and formalization assistance from Google Antigravity. Released under the MIT License (`LICENSE`).
