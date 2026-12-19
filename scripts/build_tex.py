"""Generate paper/main.tex with exact table cells and counts drawn from certs/manifest.json and certs/hp_manifest.json."""
from __future__ import annotations

import json
import pathlib


def fmt_eps(eps: list[int]) -> str:
    return "(" + ",".join(str(x) for x in eps) + ")"


def main() -> None:
    root = pathlib.Path("/srv/work/lenovo-ym/gem178-classic-r1/repo")
    m = json.loads((root / "certs" / "manifest.json").read_text())
    hp = json.loads((root / "certs" / "hp_manifest.json").read_text())
    hp_by_r = {row["r"]: row for row in hp["finite_r_comparison"]}
    lg_by_r = {row["r"]: row for row in hp["large_r_pnt_c_eff"]}

    # Table 1 rows (r = 1..12)
    tab1_rows = []
    for row in m["small_nr_table"]:
        tab1_rows.append(
            f"        {row['r']} & {row['n_r']} & {row['gpx_table4']} & {row['m_ge_3']} & {row['m_eq_2']} & {row['m_eq_1']} \\\\"
        )
    tab1_body = "\n".join(tab1_rows)

    # Table 2 rows (extended r)
    tab2_rows = []
    for row in m["extended_nr_table"]:
        r = row["r"]
        hr = hp_by_r[r]
        norm = f"{float(hr['norm_nr']):.4f}"
        ceff = f"{float(hr['c_eff_pnt']):.4f}"
        tab2_rows.append(
            f"        {r} & {row['n_r']} & {row['m_ge_3']} & {row['m_eq_2']} & {row['m_eq_1']} & {norm} & {ceff} \\\\"
        )
    tab2_body = "\n".join(tab2_rows)

    # Table 3 rows (decoder verification)
    tab3_rows = []
    for row in m["decoder_verification"]:
        tab3_rows.append(
            f"        {row['r']} & {row['good']} & {row['decoded_ok']} & {row['errors']} & {row['skip_bdry']} & {row['m1_m2_nonps_overlap']} \\\\"
        )
    tab3_body = "\n".join(tab3_rows)

    # Table 4 rows (all 27 witnesses for r = 6)
    tab4_rows = []
    for w in m["r6_witnesses"]:
        tab4_rows.append(
            f"        {w['p']} & {w['m']} & {w['s0']} & {w['s_verified']} & \\texttt{{{w['z']}}} & ${fmt_eps(w['eps'])}$ \\\\"
        )
    tab4_body = "\n".join(tab4_rows)

    C_50 = hp["C_exact_50dps"]
    C_short = f"{float(C_50):.12f}"
    C_m2_short = f"{float(hp['C_m2_raw_50dps']):.10f}"
    C_loss_short = f"{float(hp['C_loss_50dps']):.10f}"
    C_m2_net_short = f"{float(hp['C_m2_raw_50dps']) - float(hp['C_loss_50dps']):.10f}"

    ceff_1e3 = f"{float(lg_by_r[1000]['c_eff_pnt']):.4f}"
    ceff_1e4 = f"{float(lg_by_r[10000]['c_eff_pnt']):.4f}"
    ceff_1e5 = f"{float(lg_by_r[100000]['c_eff_pnt']):.4f}"
    ceff_1e6 = f"{float(lg_by_r[1000000]['c_eff_pnt']):.4f}"

    det_n = str(m["det_formula_checks"])
    lvl_n = str(m["level_theorem_checks"])
    bij_n = str(m["bijection_checks"])
    p1_n = str(m["p1_two_arc_and_sym_checks"])
    tab_n = str(m["type_ab_checks"])
    sc_n = str(m["shortcut_injectivity_checks"])
    ser_n = str(m["series_identity_checks"])
    bf_n = str(m["bruteforce_fp_checks"])
    m2_pairs_n = str(m["m2_exact_formula_pairs"])

    tex = r"""\documentclass[11pt,a4paper]{article}

\usepackage[utf8]{inputenc}
\usepackage[T1]{fontenc}
\usepackage{lmodern}
\usepackage[a4paper,margin=23mm]{geometry}
\usepackage{amsmath,amssymb,amsthm}
\usepackage{booktabs}
\usepackage{graphicx}
\usepackage{xcolor}
\usepackage{hyperref}
\usepackage{microtype}

\hypersetup{
  colorlinks=true,
  linkcolor=blue!60!black,
  citecolor=blue!60!black,
  urlcolor=blue!60!black,
  pdftitle={Exact Asymptotics of the Number of Jordan Deviation Vectors},
  pdfauthor={Lluis Eriksson}
}

\newtheorem{theorem}{Theorem}[section]
\newtheorem{lemma}[theorem]{Lemma}
\newtheorem{proposition}[theorem]{Proposition}
\newtheorem{corollary}[theorem]{Corollary}
\theoremstyle{definition}
\newtheorem{definition}[theorem]{Definition}
\newtheorem{remark}[theorem]{Remark}

\newcommand{\F}{\mathbb{F}}
\newcommand{\Z}{\mathbb{Z}}
\newcommand{\N}{\mathbb{N}}
\newcommand{\R}{\mathbb{R}}
\newcommand{\eps}{\varepsilon}
\newcommand{\lpf}{\operatorname{lpf}}

\title{Exact Asymptotics of the Number of Jordan Deviation Vectors\\
\large Resolution of the Glasby-Praeger-Xia Open Problem}
\author{Lluis Eriksson\\
\small Independent Researcher, \href{mailto:editor@airr.science}{editor@airr.science}}
\date{December 19, 2026}

\emergencystretch=2em
\begin{document}
\maketitle

\begin{abstract}
Let $J_r$ denote an $r \times r$ unipotent Jordan block over a field of prime characteristic $p > 0$. For $1 \le r \le s$, the Jordan canonical form of the Kronecker product $J_r \otimes J_s$ decomposes as $J_{\lambda_1} \oplus \cdots \oplus J_{\lambda_r}$, defining the Jordan partition $\lambda(r,s,p) = (\lambda_1, \dots, \lambda_r)$ and its deviation vector $\eps(r,s,p) = (\lambda_1 - s, \dots, \lambda_r - s)$. Glasby, Praeger, and Xia (\emph{J. Algebra} 450, 2016, pp.~570-587; arXiv:1401.2748v3) proved that the number $n_r$ of distinct deviation vectors $\eps(r,s,p)$ as $s \ge r$ and the prime $p$ vary satisfies $n_r \le 2^{r-1}$, and posed Problem~16: determine the asymptotic size of $n_r$ as $r \to \infty$, and in particular whether $\lim_{r \to \infty} n_r / 2^{r-1}$ exists.

We resolve this problem unconditionally by proving the exact asymptotic law
\[
  \lim_{r \to \infty} \frac{n_r \log r}{r^2}
  \;=\; \frac{\pi^2}{6} + 4 \ln 2 - 2
  \;\approx\; 2.417522789088.
\]
In particular, $\lim_{r \to \infty} n_r / 2^{r-1} = 0$, and $n_r = \Theta(r^2 / \log r)$ is strictly sub-quadratic in $r$. The proof rests on: (i) an exact level-$k$ cyclic-interval characterization of the $p$-adic non-vanishing of the Iima-Iwamatsu determinants $\delta_i(r,s)$ (which also yields a short proof of Glasby-Praeger-Xia periodicity and duality, conditional only on the imported determinant recurrence); (ii) an explicit two-arc description of the residue mask $P_1(r_1,s_1,p)$; (iii) a Type~A/B upper bound showing that all primes $p \le \sqrt{r}$ contribute $O(r^{3/2}/\log r)$ vectors; (iv) a direct exact enumeration of the dominant $m = 2$ band ($\sqrt{2r} < p < r$), including same-prime cross-residue injectivity and realization of the unrestricted mask for every residue class; (v) an explicit partial prime-recovery decoder establishing pairwise disjointness across the dominant $m = 1$ ($r < p \le 2r-2$) and $m = 2$ ($\sqrt{2r} < p < r$) bands outside trivial supports and a negligible boundary set; and (vi) a Riemann-sum sandwich using the classical Prime Number Theorem.

In addition, we report a finite correction to Table~4 (page~15) of arXiv:1401.2748v3: $n_6 = 27$ rather than $24$, with all 27 deviation vectors realized by explicit pairs $(p, s)$ with $s \ge 6$ and verified via exact row reduction of $(J_6 \otimes J_s - I)^k$ over $\F_p$. Evidence is labeled strictly by layer: (a) external results imported from the literature are the Iima-Iwamatsu determinant identity and recurrence (quoted as Equations~(4)-(6) and Theorem~15 of arXiv:1401.2748v3) and the classical Prime Number Theorem; (b) Theorem~\ref{thm:main} and all supporting structural results (Proposition~\ref{prop:bij}, Theorems~\ref{thm:level}, \ref{thm:m1}, \ref{thm:m2}, \ref{thm:decoder}, Lemma~\ref{lem:typeab}, and Lemma~\ref{lem:pnt}) are proved analytically in this paper; (c) exact finite computations (not asymptotic proofs) are carried out in an AST-audited zero-float Python script over explicit finite ranges, including the exact index set $r \in \{1,\dots,12\} \cup \{15,20,25,30,40,50,60,80,100,120,150,200,250,300,400,500\}$; (d) 50-digit \texttt{mpmath} evaluations serve solely as supplementary numerical illustration; and (e) 25 combinatorial, algebraic, and finite-mask theorems are formalized in Pure-\texttt{Init} Lean~4.36.0 using no axioms outside $\{\mathrm{propext}, \mathrm{Quot.sound}\}$.
\end{abstract}

\section{Introduction}

Let $F$ be a field of prime characteristic $p > 0$, and let $J_r \in \mathrm{GL}_r(F)$ denote a single unipotent Jordan block of size $r \ge 1$ with eigenvalue $1$. In the modular representation theory of a cyclic $p$-group $C_{p^a}$ (with $p^a \ge s$), $J_r$ and $J_s$ represent the unique indecomposable $FC_{p^a}$-modules of dimensions $r$ and $s$, respectively. For $1 \le r \le s$, the Kronecker product $J_r \otimes J_s$ decomposes into a direct sum of exactly $r$ unipotent Jordan blocks,
\[
  J_r \otimes J_s \;\cong\; J_{\lambda_1} \oplus J_{\lambda_2} \oplus \cdots \oplus J_{\lambda_r},
  \qquad \lambda_1 \ge \lambda_2 \ge \cdots \ge \lambda_r \ge 1,
\]
with $\sum_{i=1}^r \lambda_i = rs$. The partition $\lambda(r,s,p) = (\lambda_1, \dots, \lambda_r)$ is called the \emph{Jordan partition} (see Glasby, Praeger, and Xia~\cite{GPX2016}, following work of Green~\cite{Green1962}, Srinivasan~\cite{Srinivasan1964}, Renaud~\cite{Renaud1979}, Norman~\cite{Norman2008}, Iima and Iwamatsu~\cite{II2009}, and Barry~\cite{Barry2011,Barry2019}).

Following~\cite{GPX2016}, define the \emph{deviation vector}
\[
  \eps(r,s,p) \;=\; (\lambda_1 - s, \lambda_2 - s, \dots, \lambda_r - s) \in \Z^r,
\]
and let
\[
  n_r \;:=\; \bigl|\{\eps(r,s,p) : s \ge r,\; p \text{ prime}\}\bigr|
\]
be the number of distinct deviation vectors for fixed $r$ as both $s \ge r$ and the prime $p$ vary. In~\cite{GPX2016} (Theorem~6, labeled \texttt{T:nr}, of arXiv:1401.2748v3), Glasby, Praeger, and Xia proved the upper bound $n_r \le 2^{r-1}$, observed that equality holds for $r \le 4$, and tabulated $n_r$ for $1 \le r \le 12$ in Table~4 (page~15) as $1, 2, 4, 8, 14, 24, 28, 45, 61, 78, 94, 118$. At the close of~\cite{GPX2016}, they stated Problem~16:

\begin{quote}
\emph{Determine the asymptotic size as $r \to \infty$ of the number $n_r$ of different vectors $\eps(r,s,p)$ where $s \ge r$ and $p$ vary. (Does the $\lim_{r \to \infty} n_r / 2^{r-1}$ exist?)}
\end{quote}

\subsection{Main Results}

We resolve Problem~16 unconditionally.

\begin{theorem}[Exact Asymptotic Law]\label{thm:main}
Let $n_r$ be the number of distinct deviation vectors $\eps(r,s,p)$ as $s \ge r$ and the prime $p$ vary. Then
\[
  \lim_{r \to \infty} \frac{n_r \log r}{r^2}
  \;=\; C \;:=\; \frac{\pi^2}{6} + 4 \ln 2 - 2
  \;\approx\; """ + C_short + r""".
\]
In particular, $\lim_{r \to \infty} n_r / 2^{r-1} = 0$, and $n_r = \Theta(r^2 / \log r)$ is strictly sub-quadratic in $r$.
\end{theorem}

The explicit closed-form constant $C$ arises as the sum of three geometric contributions:
\begin{equation}\label{eq:C-decomp}
  C \;=\;
  \underbrace{\frac{1}{2}}_{m=1:\; r < p \le 2r-2}
  \;+\;
  \underbrace{\left(\frac{1}{2} + \frac{\pi^2}{6}\right)}_{m=2:\; \text{raw } \sqrt{r} < p < r}
  \;-\;
  \underbrace{\bigl(3 - 4 \ln 2\bigr)}_{m=2:\; \text{prefix/suffix loss}},
\end{equation}
where $m = m(r,p) := \lceil \log_p r \rceil$ is the unique integer with $p^{m-1} < r \le p^m$ (for $r = 1$, $m(1,p) = 0$ for every prime $p$). Numerically (to 50 digits, supplementary check),
\[
  \begin{aligned}
  C_{\mathrm{m2,raw}} &= \frac{1}{2} + \frac{\pi^2}{6} \approx """ + C_m2_short + r""",\\
  C_{\mathrm{loss}} &= 3 - 4 \ln 2 \approx """ + C_loss_short + r""",
  \qquad C_{\mathrm{m2,net}} \approx """ + C_m2_net_short + r""".
\end{aligned}
\]
For $k = 1$ ($r/2 < p < r$), the net contribution of the band is $\frac{9}{8} - \frac{1}{6} = \frac{23}{24}$, which is exactly $\frac{23}{27}$ of the raw band weight $\frac{9}{8}$.

We also establish a finite correction to Table~4 (page~15) of arXiv:1401.2748v3.

\begin{proposition}[Correction to Table~4 of arXiv:1401.2748v3]\label{prop:n6}
For $r = 6$, the exact number of distinct deviation vectors is $n_6 = 27$ (rather than $24$ as printed in Table~4, page~15, of arXiv:1401.2748v3). For all $r \in \{1, 2, 3, 4, 5, 7, 8, 9, 10, 11, 12\}$, the values in Table~4 of arXiv:1401.2748v3 are exact.
\end{proposition}

\subsection{Explicit Verification and Scope Statement}

To distinguish clearly among imported literature, analytical proof, exact finite computation, supplementary numerical illustration, and formal proof checking:
\begin{enumerate}
  \item \textbf{External results imported from the literature:} We import the Iima-Iwamatsu determinant formulas and downward recurrence~\cite[Theorem~2.2.9]{II2009} (quoted as Equations~(4)-(6) and Theorem~15 of~\cite{GPX2016}) and the classical Prime Number Theorem ($\pi(x) \sim x / \log x$).
  \item \textbf{Analytical proofs in this paper (all $r, s, p$):} Conditional only on item~(1), Sections~\ref{sec:level} through~\ref{sec:mainproof} prove unconditionally: the injectivity of $z \mapsto \eps$ (Proposition~\ref{prop:bij}), the exact level-$k$ cyclic-interval characterization (Theorem~\ref{thm:level}), periodicity and mirror duality (Corollary~\ref{cor:period-dual}), the two-arc formula and symmetries of $P_1$ (Proposition~\ref{prop:p1}), the Type~A/B upper bound for all $p < r$ (Lemma~\ref{lem:typeab}), the exact $m = 1$ count (Theorem~\ref{thm:m1}), the exact $m = 2$ per-prime count including same-prime cross-residue injectivity and $M_y$ realization (Theorem~\ref{thm:m2}), the explicit partial prime-recovery decoder establishing pairwise disjointness (Theorem~\ref{thm:decoder}), and the asymptotic limit (Theorem~\ref{thm:main}).
  \item \textbf{Exact zero-float finite computations (supporting checks only):} The script \texttt{scripts/verify\_zero\_float.py} (AST audit $(0,0,0)$ for float/complex constants, calls, and \texttt{pi}/\texttt{e} attributes) executes exact integer and \texttt{Fraction} arithmetic on explicit finite domains: $\det(A_i)$ vs.\ product formula ($2 \le r \le 8$, $r \le s \le r+5$, $1 \le i \le r-1$; """ + det_n + r""" checks); level-$k$ formula vs.\ superfactorial $p$-adic valuation and round-trip recovery $z \mapsto \eps \mapsto z$ ($1 \le r \le 20$, $m(1,p)=0$; """ + lvl_n + r""" checks each); $P_1$ two-arc formula, symmetry, and duality (primes $p \le 29$, all $0 \le r_1, s_1 < p$; """ + p1_n + r""" pairs); direct $\F_p$ Jordan canonical form via row reduction of $(J_r \otimes J_s - I)^k$ for $1 \le r \le 6$ (including all 27 witnesses for $r = 6$, Proposition~\ref{prop:n6}); exact $n_r$ and band counts for the finite index set $r \in \{1,\dots,12\} \cup \{15,20,25,30,40,50,60,80,100,120,150,200,250,300,400,500\}$ (including an explicit prime $p \ge 2r-1$ realizing all $2r-2$ trivial supports, cross-checked against brute-force $s_0 \in [0, p^m)$ for """ + bf_n + r""" values); the exact Theorem~\ref{thm:m2} formula, 3-case $M_y$ realization, and cross-residue injectivity for $2 \le r \le 100$ (""" + m2_pairs_n + r""" eligible pairs); Type~A/B bound ($2 \le r \le 40$; """ + tab_n + r""" pairs); zero-error decoding on $r \in \{40, 60, 100, 150, 200, 300\}$ plus the regression case $(r,p,s)=(30,11,137)$; exact \texttt{Fraction} identities for $I_{\mathrm{raw}}(K)$ and $I_{\mathrm{loss}}(K)$ ($2 \le K \le 21$; """ + ser_n + r""" checks); and short-cut injectivity ($10 \le r \le 200$; """ + sc_n + r""" pairs). These finite computations do \emph{not} prove the Prime Number Theorem, the general injectivity in Theorem~\ref{thm:m2}, or the asymptotic limit.
  \item \textbf{Supplementary high-precision numerical check:} The script \texttt{scripts/hp\_check.py} evaluates $C$, $C_{\mathrm{m2,raw}}$, $C_{\mathrm{loss}}$, partial sums, and the clipped integral $C_{\mathrm{eff}}(r)$ to 50 digits using \texttt{mpmath}. These evaluations are purely illustrative and are not used in any proof.
  \item \textbf{Pure-\texttt{Init} Lean~4.36.0 formalization:} The module \texttt{lean/JordanAsymptotics.lean} (compiled with \texttt{warningAsError = true}, zero Mathlib, and checked by \texttt{leanchecker --fresh}) proves 25 theorems using no axioms outside $\{\mathrm{propext}, \mathrm{Quot.sound}\}$ (no \texttt{Classical.choice}, no \texttt{sorryAx}, no \texttt{Lean.ofReduceBool}). A theorem-by-theorem statement summary appears in Appendix~\ref{app:referee}. Note that Lean formalizes finite-mask checks for \texttt{zMaskAt} (not direct $\F_p$ matrix ranks), elementary algebraic numerator identities (not the full harmonic/telescoping sums or limits), and does \emph{not} formalize the determinant identity~\eqref{eq:delta-prod}, the Prime Number Theorem, Lemma~\ref{lem:pnt}, or the full run-counting proofs of Theorems~\ref{thm:m2} and~\ref{thm:decoder}.
\end{enumerate}

\section{Reduction to Zero-Indicator Vectors and Level-\texorpdfstring{$k$}{k} Cyclic Intervals}\label{sec:level}

Recall from Iima and Iwamatsu~\cite[Section~2]{II2009} and Glasby, Praeger, and Xia~\cite[Equations~(4)-(6), labeled \texttt{E:delta1}-\texttt{E:delta3}]{GPX2016} the family of $i \times i$ integer matrices
\[
  A_i(r,s) \;:=\; \left(\binom{s + r - 2i}{s - i + j - k}\right)_{0 \le j, k \le i-1}
  \qquad (1 \le i \le r),
\]
with the standard convention $\binom{n}{k} = 0$ whenever $k < 0$ or $k > n$. Put $\delta_i(r,s) := \det A_i(r,s) \in \Z$, $\delta_0(r,s) = \delta_r(r,s) = 1$, and recall the closed product formula
\begin{equation}\label{eq:delta-prod}
  \delta_i(r,s)
  \;=\; \prod_{j=0}^{i-1} \frac{\binom{r+s-2i+j}{r-i}}{\binom{r-i+j}{j}}
  \;=\; \prod_{a=0}^{r-i-1} \prod_{b=0}^{i-1} \frac{s - i + 1 + a + b}{1 + a + b}.
\end{equation}
By~\cite[Theorem~2.2.9]{II2009} (quoted as Theorem~15, labeled \texttt{T:II}, in~\cite{GPX2016}), for $1 \le r \le s$ and prime $p$, the deviation vector entries $\eps_i = \lambda_i - s$ satisfy the downward recurrence (for $i = r, r-1, \dots, 1$, with $\delta_0 = \delta_r = 1$):
\begin{equation}\label{eq:eps-rec}
  \eps_i \;=\;
  \begin{cases}
    r - 2i + d(i) & \text{if } p \nmid \delta_i,\; p \mid \delta_{i-1}, \dots, p \mid \delta_{i-d(i)+1},\; p \nmid \delta_{i-d(i)}, \\
    \eps_{i+1} & \text{if } p \mid \delta_i.
  \end{cases}
\end{equation}

Define the non-vanishing indicator vector $z(r,s,p) = (z_1, \dots, z_{r-1}) \in \{0,1\}^{r-1}$ by $z_i = 1$ if $p \nmid \delta_i(r,s)$ and $z_i = 0$ if $p \mid \delta_i(r,s)$, and extend by $z_0 = z_r = 1$. Equivalently, define its support set
\[
  S(r,s,p) \;:=\; \{i \in \{1, \dots, r-1\} : z_i(r,s,p) = 1\}.
\]
For $r = 1$, there are no internal indices, so $z$ is the empty tuple, $S(1,s,p) = \emptyset$, and $\eps(1,s,p) = (0)$, giving $n_1 = 1$.

\begin{proposition}[Injectivity of $z \mapsto \eps$ and Bijection onto Realized Vectors]\label{prop:bij}
For every $r \ge 1$ and every binary vector $z \in \{0,1\}^{r-1}$ (extended by $z_0 = z_r = 1$), the sequence $\eps = (\eps_1, \dots, \eps_r)$ generated by~\eqref{eq:eps-rec} satisfies, for every $1 \le i \le r-1$,
\[
  \eps_i > \eps_{i+1} \;\Longleftrightarrow\; z_i = 1.
\]
Consequently, the map $z \mapsto \eps$ is injective on the full cube $\{0,1\}^{r-1}$, its restriction to the subset $\mathcal{Z}_r := \{z(r,s,p) : s \ge r,\; p \text{ prime}\} \subseteq \{0,1\}^{r-1}$ of realized masks is a bijection onto the set of realized deviation vectors, and
\[
  n_r \;=\; |\mathcal{Z}_r| \;=\; \bigl|\{S(r,s,p) : s \ge r,\; p \text{ prime}\}\bigr|.
\]
\end{proposition}

\begin{proof}
If $z_i = 0$, then~\eqref{eq:eps-rec} gives $\eps_i = \eps_{i+1}$. If $z_i = 1$ with $1 \le i \le r-1$, let $b \in \{i+1, \dots, r\}$ be the smallest index strictly above $i$ with $z_b = 1$. By downward induction, $\eps_{i+1} = \eps_b$, and the distance from $b$ back to the previous $1$ is exactly $b - i$, so $\eps_b = r - 2b + (b - i) = r - b - i$. Meanwhile $\eps_i = r - 2i + d(i)$ with $d(i) \ge 1$. Therefore $\eps_i - \eps_{i+1} = (b - i) + d(i) \ge 2 > 0$. Thus $z_i$ is uniquely recovered from $\eps$ for every $1 \le i \le r-1$, proving injectivity on $\{0,1\}^{r-1}$ and hence a bijection from the realized subset $\mathcal{Z}_r$ onto realized deviation vectors. (Note that $\mathcal{Z}_r$ is in general a proper subset of $\{0,1\}^{r-1}$: for $r = 5$, $|\{0,1\}^4| = 16$ while $n_5 = 14$, with unrealized masks $1101$ and $1011$. The injectivity argument is formalized in Lean~4.36.0 as \texttt{epsAt\_gt\_iff\_true} and \texttt{z\_eq\_of\_eps\_eq}.)
\end{proof}

We now give the exact arithmetic characterization of $S(r,s,p)$ at every prime-power level $M = p^k$.

\begin{definition}[Level-$k$ allowed set]\label{def:Pk}
For integers $M \ge 1$ and $0 \le r_0, s_0 < M$, define $P(M; r_0, s_0) \subseteq \{0, 1, \dots, M-1\}$ to be the set of all $i_0 \in \{0, \dots, M-1\}$ satisfying at least one of:
\begin{enumerate}
  \item $i_0 = 0$ or $i_0 = r_0$;
  \item $0 < i_0 < r_0$, $s_0 + r_0 \le i_0 + M$, and $i_0 \le s_0$;
  \item $r_0 < i_0 < M$, $s_0 \le i_0$, and $i_0 \le s_0 + r_0$.
\end{enumerate}
\end{definition}

\begin{theorem}[Exact Level-$k$ Cyclic-Interval Characterization]\label{thm:level}
Let $1 \le r \le s$, $p$ be a prime, and $m = \lceil \log_p r \rceil$ (so $m = 0$ when $r = 1$, and $p^{m-1} < r \le p^m$ when $r \ge 2$). For every $1 \le i \le r-1$,
\[
  p \nmid \delta_i(r,s)
  \;\Longleftrightarrow\;
  \forall\, k \in \{1, \dots, m\},\quad
  (i \bmod p^k) \in P\bigl(p^k;\; r \bmod p^k,\; s \bmod p^k\bigr).
\]
Consequently, writing $S_k(r,s,p) := \{i \in \{1,\dots,r-1\} : (i \bmod p^k) \in P(p^k; r \bmod p^k, s \bmod p^k)\}$, we have
\[
  S(r,s,p) \;=\; \bigcap_{k=1}^{m} S_k(r,s,p)
\]
(with the empty intersection for $r = 1$, $m = 0$ yielding $S(1,s,p) = \emptyset$).
\end{theorem}

\begin{proof}
For $r = 1$ there are no indices $1 \le i \le r-1$, so the statement is vacuous. Assume $r \ge 2$ (hence $m \ge 1$). Taking the $p$-adic valuation of~\eqref{eq:delta-prod} gives
\[
  v_p(\delta_i(r,s)) \;=\; \sum_{k=1}^{\infty} \bigl(N_k - D_k\bigr),
\]
where
\begin{align*}
  N_k &= \bigl|\{(a,b) \in \{0,\dots,r-i-1\} \times \{0,\dots,i-1\} : p^k \mid (s - i + 1 + a + b)\}\bigr|, \\
  D_k &= \bigl|\{(a,b) \in \{0,\dots,r-i-1\} \times \{0,\dots,i-1\} : p^k \mid (1 + a + b)\}\bigr|.
\end{align*}
Write $M = p^k$, $i_0 = a_0 = i \bmod M$, $b_0 = (r - i) \bmod M$, $r_0 = r \bmod M$, and $s_0 = s \bmod M$. Write $i = q_2 M + a_0$ and $r - i = q_1 M + b_0$. Every complete block of $M$ consecutive values of $a$ (for any fixed $b$) contains exactly one solution to $a + b + c \equiv 0 \pmod M$, independent of $c$; similarly for every complete block of $M$ consecutive values of $b$. Therefore the quotient contributions cancel identically in $N_k - D_k$, leaving
\[
  N_k - D_k \;=\; \widetilde{N}_k - \widetilde{D}_k,
\]
where
\begin{align*}
  \widetilde{N}_k &= \bigl|\{(t,u) \in [0, a_0-1] \times [0, b_0-1] : t + u + 1 \equiv i_0 - s_0 \pmod M\}\bigr|, \\
  \widetilde{D}_k &= \bigl|\{(t,u) \in [0, a_0-1] \times [0, b_0-1] : t + u + 1 \equiv 0 \pmod M\}\bigr|.
\end{align*}
Let $A = \{0, \dots, a_0 - 1\} \subseteq \Z/M\Z$ and $B = \{(i_0 - s_0 - 1 - u) \bmod M : 0 \le u < b_0\} \subseteq \Z/M\Z$. Then $|A| = a_0$, $|B| = b_0$, and $\widetilde{N}_k = |A \cap B|$. By the pigeonhole principle in $\Z/M\Z$ (formalized as \texttt{cyclic\_pigeonhole} in Lean),
\[
  \widetilde{N}_k \;=\; |A \cap B| \;=\; |A| + |B| - |A \cup B| \;\ge\; \max(0, a_0 + b_0 - M).
\]
On the other hand, for $0 \le t < a_0 < M$ and $0 \le u < b_0 < M$, we have $1 \le t + u + 1 \le a_0 + b_0 - 1 < 2M$, so $t + u + 1 \equiv 0 \pmod M$ is equivalent to $t + u + 1 = M$, which has exactly $\max(0, a_0 + b_0 - M)$ solutions. Hence $\widetilde{D}_k = \max(0, a_0 + b_0 - M)$ and therefore $N_k \ge D_k$ for \emph{every} $k \ge 1$.

Consequently, $v_p(\delta_i(r,s)) = 0$ (i.e., $p \nmid \delta_i(r,s)$) if and only if $\widetilde{N}_k = \widetilde{D}_k$ for every $k \ge 1$. For $k > m$, we have $M = p^k > p^m \ge r$, so $a_0 = i$, $b_0 = r - i$, and $a_0 + b_0 = r < M$, whence $\widetilde{D}_k = 0$. Moreover, $p^k \mid x$ implies $p^m \mid x$ for every integer $x$, so $\widetilde{N}_m = 0$ forces $\widetilde{N}_k = 0 = \widetilde{D}_k$ for all $k > m$ (including the boundary case $r = p^m$, where $\widetilde{D}_m = 0$ as well since $a_0 = i$, $b_0 = r - i$, and $a_0 + b_0 = r = M$ give $\max(0, M - M) = 0$). It therefore suffices to check $1 \le k \le m$.

Fix $1 \le k \le m$:
\begin{itemize}
  \item If $i_0 = 0$ or $i_0 = r_0$, then $a_0 = 0$ or $b_0 = 0$, so $\widetilde{N}_k = \widetilde{D}_k = 0$ unconditionally.
  \item If $0 < i_0 < r_0$, then $b_0 = r_0 - i_0$ and $a_0 + b_0 = r_0 < M$, so $\widetilde{D}_k = 0$. As $(t,u)$ ranges over $[0, i_0-1] \times [0, r_0-i_0-1]$, the sum $t + u + 1$ covers exactly $[1, r_0 - 1]$. Hence $\widetilde{N}_k = 0$ iff $(i_0 - s_0) \bmod M \notin [1, r_0 - 1]$. Since $0 \le i_0 < r_0 < M$ and $0 \le s_0 < M$:
  \begin{itemize}
    \item when $i_0 \ge s_0$, we have $0 \le i_0 - s_0 < r_0$, so $(i_0 - s_0) \bmod M \notin [1, r_0-1]$ iff $i_0 = s_0$;
    \item when $i_0 < s_0$, we have $(i_0 - s_0) \bmod M = M + i_0 - s_0 \in [1, M-1]$, which avoids $[1, r_0-1]$ iff $M + i_0 - s_0 \ge r_0$, i.e., $s_0 + r_0 \le i_0 + M$.
  \end{itemize}
  Together these are precisely condition~(2) of Definition~\ref{def:Pk}.
  \item If $r_0 < i_0 < M$, then $b_0 = M + r_0 - i_0$ and $a_0 + b_0 = M + r_0 \ge M$ (with equality when $r_0 = 0$), so $\widetilde{D}_k = r_0$. Using $|A \cap B| = a_0 + b_0 - M + |A^c \cap B^c|$, equality $\widetilde{N}_k = r_0$ holds iff $A^c \cap B^c = \emptyset$. Here $A^c = \{i_0 + t' : 0 \le t' < M - i_0\}$ and $B^c = \{(i_0 - s_0 - 1 - b_0 - u') \bmod M : 0 \le u' < i_0 - r_0\}$. Disjointness holds iff $t' + u' + 1 \not\equiv i_0 - s_0 - r_0 \pmod M$ for all such $(t', u')$. Since $t' + u' + 1$ covers exactly $[1, M - r_0 - 1]$, this is equivalent to $(s_0 + r_0 - i_0) \bmod M \in [0, r_0]$. Because $r_0 < i_0 < M$ and $0 \le s_0 < M$, we have $-M < s_0 + r_0 - i_0 < M + r_0$: if $s_0 + r_0 - i_0 < 0$ then its representative $(s_0 + r_0 - i_0) + M \in [1, M-1]$ cannot lie in $[0, r_0]$, because $(s_0 + r_0 - i_0) + M \le r_0$ would imply $s_0 + M \le i_0$, impossible for $s_0 \ge 0$ and $i_0 < M$. Hence $(s_0 + r_0 - i_0) \bmod M \in [0, r_0]$ iff $0 \le s_0 + r_0 - i_0 \le r_0$, which is $s_0 \le i_0 \le s_0 + r_0$, precisely condition~(3) of Definition~\ref{def:Pk}. \qedhere
\end{itemize}
\end{proof}

\begin{corollary}[Periodicity and Mirror Duality]\label{cor:period-dual}
Let $r \ge 1$, $p$ be a prime, and $m = \lceil \log_p r \rceil$ (with $m = 0$ for $r = 1$). Given any $s \ge r$, let $s' := r + ((-s - r) \bmod p^m) \ge r$, so that $s' \equiv -s \pmod{p^m}$ is an admissible representative. Then:
\begin{enumerate}
  \item $S(r,s,p)$ depends only on $s \bmod p^m$ (giving a short derivation of Theorem~4, labeled \texttt{T:p}, of~\cite{GPX2016} from the imported Iima-Iwamatsu determinant identity~\eqref{eq:delta-prod} and recurrence~\eqref{eq:eps-rec}).
  \item For every $1 \le i \le r-1$, $i \in S(r,s,p) \iff r - i \in S(r, s', p)$ (mirror duality reversing the indicator vector $z$).
\end{enumerate}
\end{corollary}

\begin{proof}
\sloppy Part~(1) is immediate from Theorem~\ref{thm:level} because $k \le m$ implies $p^k \mid p^m$ (the congruence step is formalized in Lean as \texttt{allowed\_level\_periodic}). For part~(2), let $M = p^k$ ($1 \le k \le m$), $r_0 = r \bmod M$, $s_0 = s \bmod M$, and $i_0 = i \bmod M$. Then $s' \bmod M = (M - s_0) \bmod M$ and $(r - i) \bmod M = (r_0 + M - i_0) \bmod M$. A direct case verification (formalized in Lean as \texttt{inAllowedSet\_duality}) shows that
\[i_0 \in P(M; r_0, s_0) \iff (r_0 + M - i_0) \bmod M \in P(M; r_0, (M - s_0) \bmod M). \qedhere\]
\end{proof}

\begin{proposition}[Two-Arc Formula and Symmetries of $P_1$]\label{prop:p1}
For any $p \ge 2$ and $0 \le r_1, s_1 < p$, write $a = \min(r_1, s_1)$ and $b = \max(r_1, s_1)$. Then $P(p; r_1, s_1) \subseteq \Z/p\Z$ is the union of two closed cyclic arcs modulo $p$:
\[
  P(p; r_1, s_1) \;=\;
  \begin{cases}
    [0, a] \cup [b, r_1 + s_1] \pmod p & \text{if } r_1 + s_1 \le p, \\
    [b, p] \cup [r_1 + s_1 - p, a] \pmod p & \text{if } r_1 + s_1 > p.
  \end{cases}
\]
In particular, $P(p; r_1, s_1) = P(p; s_1, r_1)$, and whenever $1 \le r_1, s_1 \le p - 1$ with $|r_1 - s_1| \ge 2$ and $|r_1 + s_1 - p| \ge 2$, the set $P(p; r_1, s_1)$ consists of exactly two disjoint non-empty cyclic arcs of equal length
\[
  L_{\mathrm{arc}} \;=\; \min(r_1, s_1, p - r_1, p - s_1) + 1 \;\ge\; 2,
\]
separated by two disjoint non-empty cyclic gaps of lengths $g_1, g_2 \ge 1$.
\end{proposition}

\begin{proof}
The equality with the two-arc formula follows by comparing Definition~\ref{def:Pk} in the four cases ($r_1 + s_1 \le p$ vs.\ $r_1 + s_1 > p$, and $r_1 \le s_1$ vs.\ $r_1 > s_1$); this is formalized verbatim in Lean as \texttt{inAllowedSet\_iff\_twoArc} and \texttt{inAllowedSet\_symm}. When $r_1 + s_1 < p$, the arcs $[0, a]$ and $[b, a+b]$ both have length $a + 1 \ge 2$, with gaps $(a, b)$ of length $b - a - 1 \ge 1$ and $(a+b, p)$ of length $p - a - b - 1 \ge 1$. When $r_1 + s_1 > p$, the arcs $[r_1+s_1-p, a]$ and $[b, p]$ both have length $p - b + 1 \ge 2$, with gaps $(a, b)$ of length $b - a - 1 \ge 1$ and $(0, r_1+s_1-p)$ of length $r_1 + s_1 - p - 1 \ge 1$.
\end{proof}

\section{Exact Structure by Prime-Exponent Band}\label{sec:bands}

Call a subset $S \subseteq \{1, \dots, r-1\}$ \emph{trivial} if it is empty, full ($\{1,\dots,r-1\}$), a prefix ($\{1,\dots,u\}$), or a suffix ($\{\ell,\dots,r-1\}$). There are exactly $2r - 2$ trivial subsets (for $r \ge 2$); write $\mathcal{T}_r$ for this set, and write $\mathcal{N}_r(p)$ for the set of all non-trivial subsets $S(r,s,p)$ realized by prime $p$ as $s \ge r$ varies. For each integer $r \ge 2$, define the prime-exponent band sets
\begin{align*}
  B_{m=1}(r) &:= \bigcup_{p \ge r} \{S(r,s,p) : s \ge r\},\\
  B_{m=2}(r) &:= \bigcup_{\sqrt{r} \le p < r} \{S(r,s,p) : s \ge r\}, &
  B_{m \ge 3}(r) &:= \bigcup_{p < \sqrt{r}} \{S(r,s,p) : s \ge r\}.
\end{align*}
(Note $m(r,p) = 2 \iff p < r \le p^2 \iff \sqrt{r} \le p < r$.) For $r = 1$, we have $m(1,p) = 0$ for all primes and $S(1,s,p) = \emptyset$; in Table~\ref{tab:small-nr}, this unique empty support is placed in the $m \le 1$ column with an explicit note.

\subsection{The \texorpdfstring{$m = 1$}{m = 1} Band (\texorpdfstring{$p \ge r$}{p >= r})}

\begin{theorem}[Exact $m = 1$ Classification]\label{thm:m1}
Let $r \ge 2$ and let $p \ge r$ be a prime.
\begin{enumerate}
  \item If $p > 2r - 2$, then $\mathcal{N}_r(p) = \emptyset$ (every $S(r,s,p)$ is trivial). Moreover, every prime $p \ge 2r - 1$ realizes the entire trivial family $\mathcal{T}_r$.
  \item If $p = r$, then $|\mathcal{N}_r(r)| \le \max(0, r - 3)$ (and at most $r$ distinct vectors total).
  \item If $r < p \le 2r - 2$, writing $s_1 = s \bmod p$, we have
  \[
    S(r,s,p) \;=\; [1, r-1] \cap [s_1 + r - p,\; s_1].
  \]
  Hence $\mathcal{N}_r(p)$ consists of precisely the $\max(0, 2r - 3 - p)$ contiguous intervals $[u, u + d - 1]$ of fixed length $d = p - r + 1$ with $2 \le u \le r - d - 1$. In particular, the sets $\mathcal{N}_r(p)$ for distinct primes $p \in (r, 2r - 2]$ are pairwise disjoint, and every $S \in \mathcal{N}_r(p)$ satisfies $r + |S| - 1 = p$.
\end{enumerate}
Therefore, for every $r \ge 2$,
\[
  |B_{m=1}(r)| \;=\; 2r - 2 \;+\; \mathbf{1}_{\{r \text{ prime}\}}\max(0, r - 3) \;+\; \sum_{r < p \le 2r - 2} (2r - 3 - p).
\]
\end{theorem}

\begin{proof}
For $p > r$, we have $m = 1$ and $r \bmod p = r$, so every $i \in \{1, \dots, r-1\}$ falls in case~(2) of Definition~\ref{def:Pk}. Thus $S(r,s,p) = [1, r-1] \cap [s_1 + r - p, s_1]$ as $s_1 = s \bmod p$ runs over $\{0, \dots, p-1\}$ (all realized by $s = r + ((s_1 - r) \bmod p) \ge r$).
\begin{itemize}
  \item If $p > 2r - 2$, then for every $s_1 \in \{0, \dots, p-1\}$ we cannot simultaneously have $s_1 + r - p \ge 2$ and $s_1 \le r - 2$ (adding yields $r \ge p - r + 4$, contradicting $p > 2r - 2$). Hence $S(r,s,p) \in \mathcal{T}_r$. For $p \ge 2r - 1$: $s_1 = 0$ gives $\emptyset$; $s_1 = r - 1$ gives $[1, r-1]$ (since $2r - 1 - p \le 0$); $s_1 = u \in [1, r-2]$ gives the prefix $[1, u]$ (since $u + r - p \le 2r - 2 - p \le -1 < 1$); and $s_1 = p - r + \ell$ with $\ell \in [2, r-1]$ gives the suffix $[\ell, r-1]$ (since $p - r + \ell \ge r - 1 + \ell > r - 1$). Thus every prime $p \ge 2r - 1$ realizes all $2r - 2$ elements of $\mathcal{T}_r$.
  \item If $p = r$ (so $r$ is prime and $m = 1$), $r_0 = 0$, so every $i \in [1, r-1]$ falls in case~(3) of Definition~\ref{def:Pk}, giving $S(r,s,r) = \{s_1\}$ when $1 \le s_1 \le r-1$ and $\emptyset$ when $s_1 = 0$. The non-trivial supports are precisely the singletons $\{2\}, \dots, \{r-2\}$, of count $\max(0, r - 3)$, and all are disjoint from $\mathcal{N}_r(p)$ for $p > r$ because $d = p - r + 1 \ge 2$ for $p > r$.
  \item If $r < p \le 2r - 2$, notice $r \ge 3$ (the interval is empty for $r = 2$) and $2r - 2$ is even and $> 2$, hence composite, so in fact $r < p \le 2r - 3$. Then $S(r,s,p)$ is non-trivial iff $s_1 + r - p \ge 2$ and $s_1 \le r - 2$, i.e., $p - r + 2 \le s_1 \le r - 2$. There are exactly $(r - 2) - (p - r + 2) + 1 = 2r - 3 - p \ge 0$ such values of $s_1$. Each gives a distinct interval of length $d = s_1 - (s_1 + r - p) + 1 = p - r + 1 \ge 2$, so $r + |S| - 1 = p$ (formalized as \texttt{m1\_recovers\_prime}), which uniquely determines $p$.
\end{itemize}
Summing the disjoint sets $\mathcal{T}_r$, $\mathcal{N}_r(r)$ (if $r$ is prime), and $\mathcal{N}_r(p)$ ($r < p \le 2r - 2$) gives the exact formula for $|B_{m=1}(r)|$. \qedhere
\end{proof}

\subsection{Type A / Type B Bound for All Primes \texorpdfstring{$p < r$}{p < r}}

\begin{lemma}[Type~A/B Bound]\label{lem:typeab}
Let $r \ge 2$, let $p < r$ be a prime, and let $m = \lceil \log_p r \rceil \ge 2$. Then
\[
  \bigl|\{S(r,s,p) : s \ge r\}\bigr| \;\le\; p^{m-1} + 2r - 3 \;\le\; 3r - 4.
\]
\end{lemma}

\begin{proof}
By Corollary~\ref{cor:period-dual}(1), $S(r,s,p)$ depends only on $s_0 = s \bmod p^m$. From the product formula~\eqref{eq:delta-prod}, the offsets $d = a + b - (i - 1)$ appearing in the numerator factors $s + d$ across all $1 \le i \le r-1$ lie in the interval $[-(r - 2),\, r - 2]$ of cardinality $2r - 3$. Partition the residues $s_0 \in \{0, \dots, p^m - 1\}$ into two classes:
\begin{itemize}
  \item \emph{Type~A:} $s_0 + d \not\equiv 0 \pmod{p^m}$ for all $d \in [-(r-2), r-2]$. For every such $s_0$ and every offset $d$, we have $v_p(s_0 + d) \le m - 1$, so $v_p(s_0 + d)$ is completely determined by $s_0 \bmod p^{m-1}$. Therefore Type~A residues produce at most $p^{m-1}$ distinct vectors $S(r,s,p)$.
  \item \emph{Type~B:} $s_0 + d \equiv 0 \pmod{p^m}$ for at least one $d \in [-(r-2), r-2]$. Since there are only $2r - 3$ choices for $d$, there are at most $2r - 3$ Type~B residues $s_0 \bmod p^m$.
\end{itemize}
Combining both classes gives at most $p^{m-1} + 2r - 3$ distinct vectors. Since $p^{m-1} \le r - 1$, this is at most $3r - 4$ (the final arithmetic step is formalized as \texttt{type\_ab\_bound}).
\end{proof}

\begin{corollary}[Negligibility of Small Primes]\label{cor:small-primes}
For every fixed integer $K \ge 2$ and all $r \ge 4$:
\begin{enumerate}
  \item The total number of distinct vectors contributed by all primes $p \le \sqrt{r}$ (which includes all $m \ge 3$ primes) is at most
  \[
    \sum_{p \le \sqrt{r}} (3r - 4) \;=\; (3r - 4)\,\pi(\sqrt{r}) \;=\; O\!\left(\frac{r^{3/2}}{\log r}\right) \;=\; o\!\left(\frac{r^2}{\log r}\right).
  \]
  \item The total number of distinct vectors contributed by all primes $\sqrt{r} < p \le r / K$ (where $m = 2$, so $p^{m-1} = p$) is at most
  \[
    \sum_{\sqrt{r} < p \le r/K} (p + 2r - 3)
    \;\le\; \left(\frac{2}{K} + \frac{1}{2K^2} + o_K(1)\right) \frac{r^2}{\log r}.
  \]
\end{enumerate}
\end{corollary}

\begin{proof}
Immediate from Lemma~\ref{lem:typeab}, Abel summation, and the Prime Number Theorem: $\pi(r/K) = (1 + o_K(1)) r / (K \log r)$ and $\sum_{p \le r/K} p = (1 + o_K(1)) r^2 / (2 K^2 \log r)$.
\end{proof}

\subsection{The Dominant \texorpdfstring{$m = 2$}{m = 2} Band (\texorpdfstring{$\sqrt{2r} < p < r$}{sqrt(2r) < p < r})}

Fix a prime $p$ with $\sqrt{2r} < p < r$ (so $r \ge 5$, $p$ is odd, $m = 2$, and $p^2 > 2r$). Write $r = k p + x$ with $k = \lfloor r/p \rfloor \ge 1$ and $0 \le x < p$. Note that $2kp \le 2r < p^2$ implies $2k < p$, so $p \ge 2k + 1$ and $k + 1 \le 2k < p$.

By Theorem~\ref{thm:level} with $m = 2$, since $r \bmod p^2 = r$, every admissible $s \ge r$ with $s_2 = s \bmod p^2$ and $y = s_1 = s \bmod p$ satisfies
\begin{equation}\label{eq:m2-master}
  S(r,s,p) \;=\; I_2(s_2) \;\cap\; M_y,
\end{equation}
where
\[
  I_2(s_2) := [1, r-1] \cap [s_2 + r - p^2,\; s_2], \qquad
  M_y := \bigl\{i \in \{1,\dots,r-1\} : (i \bmod p) \in P(p; x, y)\bigr\}.
\]
Because $p^2 > 2r$, every residue $s_2 \in [0, p^2 - 1]$ (realized by the admissible integer $s = r + ((s_2 - r) \bmod p^2) \ge r$) falls into one of three pairwise disjoint regimes:
\begin{itemize}
  \item \emph{Right cut (R):} $0 \le s_2 \le r - 2$, where $I_2(s_2) = [1, s_2]$.
  \item \emph{Middle / no cut (M):} $r - 1 \le s_2 \le p^2 - r + 1$, where $I_2(s_2) = [1, r - 1]$.
  \item \emph{Left cut (L):} $p^2 - r + 2 \le s_2 \le p^2 - 1$, where $I_2(s_2) = [s_2 + r - p^2, r - 1]$.
\end{itemize}

For a prime $p \in (\sqrt{2r}, r)$ with $2 \le x \le p - 2$, define the \emph{boundary residue set}
\[
  B(r, p) \;:=\; \{0, 1, p - 1,\; x - 1, x, x + 1,\; p - x - 1, p - x, p - x + 1\} \bmod p,
\]
so $|B(r, p)| \le 9$. Call a residue $y \in \{0, \dots, p-1\} \setminus B(r, p)$ \emph{good}. Every good $y$ satisfies $2 \le x, y \le p - 2$, $|x - y| \ge 2$, and $|x + y - p| \ge 2$, so by Proposition~\ref{prop:p1}, $P(p; x, y)$ consists of two disjoint cyclic arcs of length $L_{\mathrm{arc}} \ge 3$ separated by two disjoint cyclic gaps of lengths $g_1, g_2 \ge 1$.

Let $\mathcal{G}(r, p) \subseteq \mathcal{N}_r(p)$ denote the set of all non-trivial vectors $S(r,s,p)$ with $y = s \bmod p \notin B(r, p)$.

\begin{theorem}[Exact Per-Prime Count for $m = 2$]\label{thm:m2}
Let $p$ be a prime with $\sqrt{2r} < p < r$, and write $r = k p + x$ with $k = \lfloor r/p \rfloor \ge 1$ and $2 \le x \le p - 2$. Set $h := \min(x, p - x)$.
\begin{enumerate}
  \item \emph{Realization and per-residue upper bound.} For every residue $y \in \{0, \dots, p-1\}$, the unrestricted mask $M_y$ is realized by an admissible $s \ge r$, and as $s_2 \equiv y \pmod p$ varies over $[0, p^2 - 1]$, at most $2k + 1$ distinct sets $S(r,s,p)$ arise.
  \item \emph{Exact good-residue count and cross-residue injectivity.} For every good residue $y \notin B(r, p)$, the $2k + 1$ sets
  \[
    R_q := M_y \cap [1, qp + y]\;\; (0 \le q \le k - 1), \qquad
    M_y, \qquad
    L_j := M_y \cap [L(j), r - 1]\;\; (1 \le j \le k),
  \]
  where $L(j) := (k - j)p + x + y$ if $x + y < p$ and $L(j) := (k + 1 - j)p + (x + y - p)$ if $x + y > p$, exhaust all sets $S(r,s,p)$ with $s \equiv y \pmod p$ and are pairwise distinct. Moreover, two sets arising from \emph{different} good residues $y \neq y'$ are never equal.
  \item \emph{Exact formula and bounds.} Among the $2k + 1$ sets for a good residue $y \notin B(r, p)$, exactly one is trivial (a prefix when $y < h$, namely $R_0$; a suffix when $p - y < h$, namely $L_1$), and zero are trivial otherwise. Consequently,
  \[
    |\mathcal{G}(r, p)| \;=\; (2k + 1)\bigl(p - |B(r, p)|\bigr) - 2\max(0, h - 3),
  \]
  and therefore
  \[
    (2k + 1)p - 2h - 9(2k + 1)
    \;\le\; |\mathcal{G}(r, p)|
    \;\le\; |\mathcal{N}_r(p)|
    \;\le\; (2k + 1)p - 2h + 6.
  \]
\end{enumerate}
\end{theorem}

\begin{proof}
We analyze all residue regimes directly without invoking mirror duality to switch between $x + y < p$ and $x + y > p$. Throughout, $P_1 := P(p; x, y)$, and for any $s_2 \in [0, p^2 - 1]$ we write $L(s_2) := s_2 + r - p^2$.

\medskip
\noindent\textbf{Step 1: Realization of $M_y$ for every $y \in \{0, \dots, p-1\}$.}
Because $p^2 > 2r \ge 2kp$ and $p$ is odd, we have $p - 2k \ge 1$. Consider the following explicit choice of $s_2 \in [0, p^2 - 1]$ with $s_2 \equiv y \pmod p$ (and corresponding admissible $s = r + ((s_2 - r) \bmod p^2) \ge r$):
\begin{itemize}
  \item If $y < x$, take $s_2 = kp + y \in [kp, r - 1]$. If $s_2 = r - 1$, then $s_2 \in \mathrm{M}$ and $I_2(s_2) = [1, r-1]$. If $s_2 \le r - 2$, then $s_2 \in \mathrm{R}$, and the removed tail $[kp + y + 1, r - 1]$ reduces mod $p$ to $[y + 1, x - 1]$. By Proposition~\ref{prop:p1}, $(y, x)$ is disjoint from $P_1$ in all cases (whether $x + y \le p$ or $x + y > p$). Thus $S(r,s,p) = M_y \cap [1, kp + y] = M_y$.
  \item If $y \ge x$ and $x + y \le p$, take $s_2 = kp + y$. Then $s_2 \ge kp + x = r > r - 1$, and
  \[
    p^2 - r - s_2 \;=\; p^2 - 2kp - (x + y) \;\ge\; p(p - 2k) - p \;=\; p(p - 2k - 1) \;\ge\; 0,
  \]
  so $s_2 \le p^2 - r < p^2 - r + 1$. Thus $s_2 \in \mathrm{M}$ and $S(r,s,p) = M_y$.
  \item If $y \ge x$ and $x + y > p$, set $u := x + y - p \in [1, x - 1]$ (since $y < p$), and take $s_2 = p^2 - (k + 1)p + y = p^2 - r + u$. Since $k \ge 1$ and $y < p$, we have $s_2 \le p^2 - 2p + (p - 1) < p^2 - 1$, and since $p^2 > 2r$, we have $s_2 - (r - 1) = (p^2 - 2r) + u + 1 \ge 3 > 0$. Thus $s_2 \in \mathrm{M} \cup \mathrm{L}$, and $I_2(s_2) = [u, r - 1]$ (as $s_2 > r - 1$). By Proposition~\ref{prop:p1}, $P_1 = [u, \min(x,y)] \cup [\max(x,y), p]$, so $[1, u - 1]$ is disjoint from $P_1$ and $S(r,s,p) = M_y \cap [u, r - 1] = M_y$.
\end{itemize}
This realizes $M_y$ for every $y \in \{0, \dots, p-1\}$, including the cases where regime~M itself contains no representative congruent to $y \pmod p$.

\medskip
\noindent\textbf{Step 2: Cut collapse and the upper bound of $2k + 1$ per residue.}
Fix any $y \in \{0, \dots, p-1\}$ and let $s_2 \equiv y \pmod p$ lie in $[0, p^2 - 1]$.
\begin{itemize}
  \item In regime~R ($s_2 = qp + y \le r - 2$): necessarily $q \ge 0$, and $q \le k$. The values $q \in \{0, \dots, k-1\}$ give at most $k$ sets $R_q = M_y \cap [1, qp + y]$ (all valid since $qp + y \le kp - 1 \le r - 3$). If $q = k$ lies in regime~R, then $y \le x - 2 < x$, so as shown in Step~1 the set collapses to $M_y$.
  \item In regime~M: every $s_2$ gives $M_y$ ($1$ set).
  \item In regime~L ($s_2 = p^2 - q' p + y \in [p^2 - r + 2, p^2 - 1]$): necessarily $q' \ge 1$ (as $y \ge 0$), and $L(s_2) = (k - q')p + x + y \ge 2$.
  \begin{itemize}
    \item If $x + y \le p$, then $L(s_2) \ge 2$ forces $q' \le k$ (since $q' \ge k + 1$ gives $L(s_2) \le x + y - p \le 0$). This yields at most $k$ left cuts $q' \in \{1, \dots, k\}$.
    \item If $x + y > p$, write $u = x + y - p \in [1, x - 1]$, so $L(s_2) = (k + 1 - q')p + u$. The values $q' \in \{1, \dots, k\}$ give at most $k$ left cuts (all valid since $q' = 1$ gives $L = kp + u \le r - 1$). If $q' = k + 1$ lies in regime~L, then $L = u$, and $[1, u - 1]$ is disjoint from $P_1$, so it collapses to $M_y$. Any $q' \ge k + 2$ gives $L < 0$.
  \end{itemize}
\end{itemize}
Hence every residue $y \in \{0, \dots, p-1\}$ (good or boundary) produces at most $k + 1 + k = 2k + 1$ distinct sets $S(r,s,p)$.

\medskip
\noindent\textbf{Step 3: Exact distinctness and same-prime cross-residue injectivity for good $y$.}
Now let $y \notin B(r, p)$ be good, set $a = \min(x, y)$ and $b = \max(x, y)$, and define $u := 0$ if $x + y < p$ and $u := x + y - p \ge 2$ if $x + y > p$. By Proposition~\ref{prop:p1}, $P_1 = [0, a] \cup [b, x+y]$ if $x + y < p$, and $P_1 = [u, a] \cup [b, p]$ if $x + y > p$. In both regimes, all four points $0 \equiv p$, $u$, $x$, $y$ (with $u$ replaced by $x + y$ when $x + y < p$) belong to $P_1$ and form four distinct elements of $\Z/p\Z$ (because $2 \le x, y \le p-2$, $|x - y| \ge 2$, and $|x + y - p| \ge 2$). Note also that $u \le x - 2 < x$ and $u < y$ whenever $x + y > p$, and $1 \le kp \le r - 2 < r - 1$ with $kp \equiv 0 \in P_1$, so $kp \in M_y$ and $\max(M_y) \ge kp$.

Consider the extremal statistics $(\min S, \max S)$ of the three families for good $y$:
\begin{itemize}
  \item For $R_q = M_y \cap [1, qp + y]$ ($0 \le q \le k - 1$): since $y \in P_1$ and $qp + y \le kp - 2 < r - 1$, we have $\max(R_q) = qp + y < kp$. Moreover, $\min(M_y) \in \{1, u\}$ satisfies $\min(M_y) \le \min(x - 1, y)$, so $\min(R_q) = \min(M_y) < x$.
  \item For $M_y$: $\min(M_y) \in \{1, u\} < x$ and $\max(M_y) \ge kp$.
  \item For $L_j = M_y \cap [L(j), r - 1]$ ($1 \le j \le k$): in both regimes $L(j) \equiv x + y \pmod p$ lies in $P_1$ and satisfies $x < L(j) \le r - 2 < r - 1$ (for $x + y < p$, $L(j) \ge x + y \ge x + 2$ and $L(1) = (k-1)p + x + y < kp < r - 1$; for $x + y > p$, $L(j) \ge p + u > p > x$ and $L(1) = kp + u \le kp + x - 2 = r - 2$). Hence $\min(L_j) = L(j) > x$. Also $\max(L_j) \ge kp$: if $x + y < p$ then $L(j) < kp \in M_y$ so $kp \in L_j$, while if $x + y > p$ then $\max(L_j) \ge L(j) \ge p + u$ and in fact for $j = 1$, $L(1) = kp + u > kp$, and for $j \ge 2$, $L(j) < kp \in M_y$.
\end{itemize}
The three regions $\{(\min < x, \max < kp)\}$, $\{(\min < x, \max \ge kp)\}$, and $\{(\min > x, \max \ge kp)\}$ are pairwise disjoint and independent of $y$! Therefore, suppose $S = S'$ for two sets coming from good residues $y, y' \notin B(r, p)$:
\begin{enumerate}
  \item Both sets must lie in the same family ($R$, $M$, or $L$).
  \item If both are in $R$: $\max(R_q) = qp + y = q' p + y' = \max(R'_{q'})$, so $y = y'$ and $q = q'$ (since $0 \le y, y' < p$).
  \item If both are in $L$: $\min(L_j) = L(j) = L'(j') = \min(L'_{j'})$. Reducing modulo $p$ gives $x + y \equiv x + y' \pmod p$, so $y = y'$; once $y = y'$, the strictly decreasing values $L(1) > \cdots > L(k)$ force $j = j'$.
  \item If both are in $M$: since $p \le kp < r - 1$ and $0 \equiv p \in P_1$, the intersection $M_y \cap [1, p]$ uniquely determines the subset $P(p; x, y) \subseteq \Z/p\Z$. Because both cyclic arcs of $P(p; x, y)$ have length $\ge 3$ and both gaps have length $\ge 1$, the set of arc boundary points
  \[
    E(y) := \{c \in P_1 : c - 1 \notin P_1 \text{ or } c + 1 \notin P_1\} = \{0, x, y, (x + y) \bmod p\} \subseteq \Z/p\Z
  \]
  consists of four distinct elements and is uniquely determined by $M_y$. Summing them modulo $p$ gives
  \[
    \sum_{c \in E(y)} c \;\equiv\; 2(x + y) \pmod p.
  \]
  Since $p$ is odd, $2$ is invertible modulo $p$, so $y$ is uniquely recovered from $M_y$.
\end{enumerate}
This proves both that each good residue yields exactly $2k + 1$ distinct sets and that sets from distinct good residues never collide.

\medskip
\noindent\textbf{Step 4: Trivial supports and exact bounds.}
Let $y \notin B(r, p)$ be good.
\begin{itemize}
  \item \emph{$M_y$ and $R_q$ ($q \ge 1$):} inside $[1, p]$, $M_y$ and $R_q$ agree with $P_1 \cap [1, p]$. If $x + y < p$, then $1 \in P_1$, $a + 1 \notin P_1$, and $b \in P_1$ (with $1 < a + 1 < b < p$), so neither is a prefix or suffix. If $x + y > p$, then $1 \notin P_1$ (not a prefix), and $u \in P_1$, $a + 1 \notin P_1$, $b \in P_1$ (not a suffix).
  \item \emph{$R_0 = M_y \cap [1, y]$:} since $\max(R_0) = y \le p - 2 < r - 1$, $R_0$ is never a suffix. If $x + y > p$, then $1 \notin P_1$, so $R_0$ is not a prefix. If $x + y < p$ and $y > x$, then $x + 1 \in (x, y)$ is missing while $y \in R_0$, so $R_0$ is not a prefix. If $x + y < p$ and $y < x$, then $[1, y] \subseteq [0, y] \subseteq P_1$, so $R_0 = [1, y]$ \emph{is} a prefix.
  \item \emph{$L_j$ ($j \ge 1$):} since $\min(L_j) > x \ge 2$, $L_j$ is never a prefix. If $x + y < p$, then $L(j) < kp - 1 < kp$ with $L(j), kp \in L_j$ and $kp - 1 \equiv p - 1 \notin P_1$, so $L_j$ is not a suffix. If $x + y > p$ and $j \ge 2$, then $L(j) \le (k-1)p + u < (k-1)p + a + 1 < kp$ with $L(j), kp \in L_j$ and $(k-1)p + a + 1 \notin P_1$, so $L_j$ is not a suffix. If $x + y > p$ and $j = 1$, then $L_1 = M_y \cap [kp + u, kp + x - 1]$: when $y < x$, we have $kp + x - 1 \equiv x - 1 \in (y, x) \notin P_1$, so $r - 1 \notin L_1$ (not a suffix); when $y > x$, we have $[u, x - 1] \subseteq [u, x] \subseteq P_1$, so $L_1 = [kp + u, r - 1]$ \emph{is} a suffix.
\end{itemize}
For good $y$, the prefix condition ($x + y < p$ and $y < x$) is equivalent to $y < \min(x, p - x) = h$, i.e., $y \in [2, h - 2]$ (of cardinality $\max(0, h - 3)$, since $0, 1, x-1, p-x-1 \in B(r,p)$). The suffix condition ($x + y > p$ and $y > x$) is equivalent to $p - y < \min(x, p - x) = h$, i.e., $y \in [p - h + 2, p - 2]$ (also of cardinality $\max(0, h - 3)$, since $p-1, p-x+1, x+1 \in B(r,p)$). These two intervals are disjoint since $h \le (p - 1)/2$.

Summing over all good residues $y \notin B(r, p)$ and applying cross-residue injectivity gives the exact formula
\[
  |\mathcal{G}(r, p)| \;=\; (2k + 1)\bigl(p - |B(r, p)|\bigr) - 2\max(0, h - 3).
\]
Using $|B(r, p)| \le 9$ and $\max(0, h - 3) \le h$ yields the lower bound $|\mathcal{G}(r, p)| \ge (2k + 1)p - 2h - 9(2k + 1)$. Adding at most $|B(r, p)|(2k + 1)$ supports from boundary residues (Step~2) and using $\max(0, h - 3) \ge h - 3$ yields the upper bound $|\mathcal{N}_r(p)| \le (2k + 1)p - 2\max(0, h - 3) \le (2k + 1)p - 2h + 6$. \qedhere
\end{proof}

\section{Explicit Prime Recovery and Disjointness}\label{sec:decoder}

We now show that the sets $\mathcal{G}(r, p)$ for $p \in (\sqrt{2r}, r)$ (with $2 \le r_1 \le p - 2$) and $\mathcal{N}_r(p)$ for $p \in (r, 2r - 2]$ are \emph{pairwise disjoint} for all $r \ge 2$, by exhibiting an explicit partial deterministic function $\mathcal{D}_r$ recovering $p$ from any set $S$ in their union.

For any non-empty subset $S \subseteq \{1, \dots, r-1\}$, decompose $S$ into its maximal contiguous intervals ($1$-runs) ordered from left to right:
\[
  S \;=\; [a_0, b_0] \sqcup [a_1, b_1] \sqcup \cdots \sqcup [a_{t-1}, b_{t-1}],
  \qquad a_{j+1} \ge b_j + 2,
\]
with run lengths $L_j := b_j - a_j + 1 \ge 1$. Let $\lpf(n)$ denote the largest prime factor of $n$. On the union appearing in Theorem~\ref{thm:decoder} (where the branches below are mutually exclusive), define the partial decoder $\mathcal{D}_r(S)$ by:
\begin{equation}\label{eq:decoder}
  \mathcal{D}_r(S) \;:=\;
  \begin{cases}
    \lpf(r + L_0 - 1) & \text{if } t = 1, \\
    \lpf(r - b_0) & \text{if } t = 2,\; L_1 = 1,\; b_1 < r-1,\; a_0 = 1, \\
    (a_1 - a_0) + b_0 & \text{if } t = 2,\; L_1 = 1,\; b_1 < r-1,\; a_0 \ge 2, \\
    \lpf(a_1) & \text{if } t = 2,\; L_0 = 1,\; a_0 > 1,\; b_1 = r-1, \\
    (b_1 - b_0) + (r - a_1) & \text{if } t = 2,\; L_0 = 1,\; a_0 > 1,\; b_1 < r-1, \\
    a_2 - a_0 & \text{if } t = 3,\; a_0 > 1, \\
    b_2 - b_0 & \text{if } t = 3,\; a_0 = 1,\; b_2 < r-1, \\
    a_2 & \text{if } t = 3,\; a_0 = 1,\; b_2 = r-1, \\
    a_3 - a_1 & \text{if } t \ge 4.
  \end{cases}
\end{equation}
(On subsets outside the union of Theorem~\ref{thm:decoder}, $\mathcal{D}_r(S)$ is left undefined; for instance, for $r = 8$ and $S = \{2, 5\}$, two branches would overlap, and other two-run patterns match no branch.)

\begin{theorem}[Zero-Error Prime Recovery and Pairwise Disjointness]\label{thm:decoder}
Let $r \ge 2$. Let $p$ be either a prime in $(r, 2r - 2]$ with $S \in \mathcal{N}_r(p)$, or a prime in $(\sqrt{2r}, r)$ with $2 \le r \bmod p \le p - 2$ and $S \in \mathcal{G}(r, p)$. Then $S$ lies in a unique branch of~\eqref{eq:decoder} and $\mathcal{D}_r(S) = p$. Consequently, all these sets $\mathcal{N}_r(p)$ and $\mathcal{G}(r, p)$ are pairwise disjoint.
\end{theorem}

\begin{proof}
First observe that for any prime $p \in (\sqrt{2r}, r)$ and $k = \lfloor r/p \rfloor \ge 1$ (so $r \ge 5$ and $p$ is odd), we have $2kp \le 2r < p^2$, hence $2k < p$ and therefore $k + 1 \le 2k < p$ (allowing $p \mid r$, where $k = r/p$). Thus $\lpf((k+1)p) = p$ and $\lpf(kp) = p$ (related short-cut arithmetic is formalized in Lean as \texttt{shortcut\_mul\_distinct} and \texttt{quotient\_bound\_mid\_primes}).

\medskip
\noindent\textbf{Case 0: $p \in (r, 2r - 2]$ and $S \in \mathcal{N}_r(p)$.}
By Theorem~\ref{thm:m1}(3), $t = 1$ and $r + L_0 - 1 = p$ (prime), so $\mathcal{D}_r(S) = \lpf(p) = p$.

\medskip
Now assume $p \in (\sqrt{2r}, r)$, write $r = kp + x$ with $2 \le x \le p - 2$, let $y \notin B(r, p)$ be a good residue, and let $S \in \mathcal{G}(r, p)$ arise from $y$. Set $a = \min(x, y)$, $b = \max(x, y)$, and $u = 0$ if $x + y < p$ and $u = x + y - p \ge 2$ if $x + y > p$. By Theorem~\ref{thm:m2}(2), $S$ is one of $R_q$ ($0 \le q \le k-1$), $M_y$, or $L_j$ ($1 \le j \le k$), and is non-trivial. We record the run structure of every candidate.

\medskip
\noindent\textbf{1. Unrestricted mask $M_y$ and right cuts $R_q$ ($q \ge 1$).}
Since $p \le kp \le r - 2$ and $qp + y \ge p + y > p + u$ (when $x + y > p$), the underlying interval $I_2$ contains $[1, p]$ when $x + y < p$ (giving the three runs $[1, a] \sqcup [b, x+y] \sqcup \{p\}$ inside $[1, p]$) and contains $[1, p + u]$ when $x + y > p$ (giving the three runs $[u, a] \sqcup [b, p] \sqcup \{p + u\}$ inside $[1, p + u]$). Thus $t \ge 3$ for $M_y$ and for every $R_q$ with $q \ge 1$.

\medskip
\noindent\textbf{2. Left cuts $L_j$ ($1 \le j \le k$).}
\begin{itemize}
  \item If $x + y < p$, then $L(j) = (k - j)p + x + y$.
  \begin{itemize}
    \item For $j = 1$: $L_1 = \{L(1)\} \sqcup [kp, \min(kp + a, r - 1)]$ (since $kp + b \ge kp + x = r$). Because $a \ge 2$ and $x \ge 2$, we have $\min(kp + a, r - 1) \ge kp + 1$, so $t = 2$, $L_0 = 1$, $L_1 \ge 2$, $a_0 = L(1) > 1$, and $a_1 = kp$.
    \item For $j \ge 2$: $I_2$ contains $\{L(j)\}$, $[(k-j+1)p, (k-j+1)p + a]$, $[(k-j+1)p + b, (k-j+1)p + x + y]$, and $[kp, kp + 1]$ (as $(k-j+1)p \le (k-1)p$), so $t \ge 4$.
  \end{itemize}
  \item If $x + y > p$, then $L(j) = (k + 1 - j)p + u$.
  \begin{itemize}
    \item For $j = 1$: $L_1 = M_y \cap [kp + u, kp + x - 1]$. Since $S$ is non-trivial, Theorem~\ref{thm:m2}(3) forces $y < x$ (if $y > x$, $L_1$ is a suffix). Thus $L_1 = [kp + u, kp + y]$ (since $y + 1 \le x - 1$ lies in the gap $(y, x)$), giving $t = 1$ with $L_0 = y - u + 1 = p - x + 1 = (k + 1)p - r + 1$.
    \item For $j \ge 2$: $I_2$ contains $[(k+1-j)p + u, (k+1-j)p + a]$, $[(k+1-j)p + b, (k+2-j)p]$, and $[(k+2-j)p + u, \min((k+2-j)p + a, r - 1)]$ (all non-empty since $k + 2 - j \le k$ and $u \le x - 2$), so $t \ge 3$.
  \end{itemize}
\end{itemize}

\medskip
\noindent\textbf{3. Short right cut $R_0 = M_y \cap [1, y]$.}
Since $y \le p - 2 < r - 1$, $b_{t-1} = y < r - 1$.
\begin{itemize}
  \item If $x + y < p$: non-triviality forces $y > x$ (otherwise $R_0$ is a prefix), so $R_0 = [1, x] \sqcup \{y\}$ ($t = 2$, $a_0 = 1$, $b_0 = x \ge 2$, $L_0 \ge 2$, $L_1 = 1$, $b_1 = y < r - 1$).
  \item If $x + y > p$ and $y < x$: $R_0 = [u, y]$ ($t = 1$, $L_0 = y - u + 1 = p - x + 1 = (k + 1)p - r + 1$).
  \item If $x + y > p$ and $y > x$: $R_0 = [u, x] \sqcup \{y\}$ ($t = 2$, $a_0 = u \ge 2$, $b_0 = x$, $L_0 = x - u + 1 = p - y + 1 \ge 3$, $L_1 = 1$, $a_1 = b_1 = y < r - 1$).
\end{itemize}

\medskip
We now verify every value of $t$ in~\eqref{eq:decoder}:
\begin{itemize}
  \item \textbf{$t = 1$:} Only $L_1$ (with $x+y>p, y<x$) and $R_0$ (with $x+y>p, y<x$) occur. Both satisfy $r + L_0 - 1 = (k + 1)p$, so $\mathcal{D}_r(S) = \lpf((k+1)p) = p$.
  \item \textbf{$t = 2$:} Only three non-trivial configurations occur, and they fall in disjoint branches of~\eqref{eq:decoder} (since $L_0 \ge 2, L_1 = 1$ for $R_0$ and $L_0 = 1, L_1 \ge 2$ for $L_1$):
  \begin{itemize}
    \item $R_0$ with $x + y < p, y > x$: $a_0 = 1$, $b_0 = x$, $L_1 = 1$, $b_1 < r - 1$, giving $\lpf(r - b_0) = \lpf(kp) = p$.
    \item $R_0$ with $x + y > p, y > x$: $a_0 = u \ge 2$, $b_0 = x$, $a_1 = y$, $L_1 = 1$, $b_1 < r - 1$, giving $(a_1 - a_0) + b_0 = (y - (x + y - p)) + x = p$.
    \item $L_1$ with $x + y < p$: $L_0 = 1$, $a_0 = b_0 = (k-1)p + x + y > 1$, $a_1 = kp$, $b_1 = \min(kp + a, r - 1)$. If $y > x$ then $a = x$ and $b_1 = r - 1$, giving $\lpf(a_1) = \lpf(kp) = p$. If $y < x$ then $a = y \le x - 2$ and $b_1 = kp + y \le r - 2 < r - 1$, giving $(b_1 - b_0) + (r - a_1) = ((kp + y) - ((k-1)p + x + y)) + x = p$.
  \end{itemize}
  \item \textbf{$t = 3$:} The only candidates are $M_y$, $R_q$ ($q \ge 1$), and $L_j$ ($j \ge 2$ with $x + y > p$).
  \begin{itemize}
    \item If $a_0 > 1$: then $1 \notin P_1$, forcing $x + y > p$ (since $1 \in [0, a] \subseteq P_1$ whenever $x + y < p$, and all $L_j$ with $j \ge 2$ in $x + y < p$ have $t \ge 4$). In $x + y > p$, every candidate ($M_y$, $R_q$ with $q \ge 1$, and $L_j$ with $j \ge 2$) starts at the true left endpoint of a copy of the arc $[u, a]$: $a_0 = u$ for $M_y$ and $R_q$, and $a_0 = (k + 1 - j)p + u$ for $L_j$. (For instance, the good right cut $r = 30, p = 11, s = 137$ gives $S = [2,5] \sqcup [8,11] \sqcup [13,16]$, which is $R_1$ with $x+y>p$ and $a_0 = 2 > 1$.) Since each period contains two disjoint cyclic arcs separated by non-empty gaps, run $R_1$ is the immediately following copy of $[b, p]$, and run $R_2$ starts at the left endpoint of the next copy of $[u, a]$, giving $a_2 - a_0 = p$.
    \item If $a_0 = 1$ and $b_2 < r - 1$: since $a_0 = 1$, we must have $x + y < p$, so $S$ is either $M_y$ or $R_q$ ($q \ge 1$). Thus $R_0 = [1, a]$ (true right endpoint $b_0 = a$), $R_1 = [b, x + y]$, and $R_2 = [p, \min(p + a, r_R)]$, where $r_R$ is the right endpoint of $I_2$. If $S = M_y$, then $r_R = r - 1$, and $b_2 < r - 1$ forces $b_2 = p + a$. If $S = R_q$ ($q \ge 1$), then $t = 3$ forces $q = 1$ (since $q \ge 2$ gives $t \ge 4$), so $r_R = p + y$; moreover $y < x$ (if $y > x$, then $a = x < y$ and $I_2 = [1, p + y]$ includes $p + y \in P_1$ as a fourth run), so $r_R = p + a$ and $b_2 = p + a$. In either case, $b_2 - b_0 = (p + a) - a = p$.
    \item If $a_0 = 1$ and $b_2 = r - 1$: again $x + y < p$, and $S$ cannot be $R_q$ (since $b_2 \le qp + y \le kp - 2 < r - 1$). Thus $S = M_y$, and $t = 3$ forces $k = 1$ (since $k \ge 2$ gives $r - 1 \ge 2p + 1$, so $M_y$ has at least four runs). Therefore $r = p + x$, $R_2 = [p, r - 1]$, and $\mathcal{D}_r(S) = a_2 = p$.
  \end{itemize}
  \item \textbf{$t \ge 4$:} Runs $R_1$ and $R_2$ are strictly interior to $I_2$, and run $R_3$ has its true left endpoint $a_3$ inside $I_2$ (separated from $b_2$ by a full gap of $P_1$). Because each period of $P_1$ contains exactly two disjoint cyclic arcs, advancing by two runs advances by exactly one full period $p$, so $\mathcal{D}_r(S) = a_3 - a_1 = p$.
\end{itemize}
In every case $\mathcal{D}_r(S) = p$, so sets belonging to distinct primes are pairwise disjoint. \qedhere
\end{proof}

\section{Proof of Theorem~\texorpdfstring{\ref{thm:main}}{1.1}}\label{sec:mainproof}

\begin{lemma}[Riemann-Sum Asymptotics via the Prime Number Theorem]\label{lem:pnt}
For any fixed $0 < \alpha < \beta$ and any continuous function $g : [\alpha, \beta] \to \R$,
\[
  \lim_{r \to \infty} \frac{\log r}{r^2} \sum_{\alpha r < p \le \beta r} r\, g(p/r)
  \;=\; \int_{\alpha}^{\beta} g(t)\,dt.
\]
\end{lemma}

\begin{proof}
Let $\eta > 0$. By uniform continuity of $g$ on $[\alpha, \beta]$, choose a partition $\alpha = t_0 < t_1 < \cdots < t_N = \beta$ such that $|g(t) - g(t')| \le \eta$ whenever $t, t' \in [t_{j-1}, t_j]$. For each $j$, let $m_j = \min_{[t_{j-1}, t_j]} g$ and $M_j = \max_{[t_{j-1}, t_j]} g$. Then
\[
  \sum_{j=1}^N m_j \bigl(\pi(t_j r) - \pi(t_{j-1} r)\bigr)
  \;\le\; \sum_{\alpha r < p \le \beta r} g(p/r)
  \;\le\; \sum_{j=1}^N M_j \bigl(\pi(t_j r) - \pi(t_{j-1} r)\bigr).
\]
By the Prime Number Theorem, for each fixed $j$, $\log(t_j r) = (1 + o(1)) \log r$, so
\[
  \lim_{r \to \infty} \frac{\log r}{r}\bigl(\pi(t_j r) - \pi(t_{j-1} r)\bigr) \;=\; t_j - t_{j-1}.
\]
Multiplying by $(\log r)/r$ and letting $r \to \infty$ sandwiches the $\liminf$ and $\limsup$ between $\sum_{j=1}^N m_j (t_j - t_{j-1})$ and $\sum_{j=1}^N M_j (t_j - t_{j-1})$, both of which lie within $\eta(\beta - \alpha)$ of $\int_{\alpha}^{\beta} g(t)\,dt$. Since $\eta > 0$ was arbitrary, the limit equals $\int_{\alpha}^{\beta} g(t)\,dt$.
\end{proof}

\begin{proof}[Proof of Theorem~\ref{thm:main}]
Fix any integer $K \ge 2$. For each $k \in \{1, \dots, K-1\}$, define the continuous piecewise-linear function $f_k : [\frac{1}{k+1}, \frac{1}{k}] \to \R$ by
\[
  f_k(t) \;:=\; (2k + 1) t - 2 \min\bigl(1 - kt,\; (k+1)t - 1\bigr).
\]
Note that for any prime $p \in (\frac{r}{k+1}, \frac{r}{k})$, we have $r = kp + x$ with $x/r = 1 - kt$ and $(p - x)/r = (k+1)t - 1$ (where $t = p/r$), so
\[
  r\, f_k(p/r) \;=\; (2k + 1) p - 2 \min(x, p - x).
\]
We evaluate $\int_{1/(k+1)}^{1/k} f_k(t)\,dt$ explicitly:
\begin{enumerate}
  \item First term:
  \[
    \int_{1/(k+1)}^{1/k} (2k + 1) t \, dt
    \;=\; \frac{2k + 1}{2}\left(\frac{1}{k^2} - \frac{1}{(k+1)^2}\right)
    \;=\; \frac{1}{2}\left(\frac{2k+1}{k^2} - \frac{2k+3}{(k+1)^2} + \frac{2}{(k+1)^2}\right).
  \]
  Summing from $k = 1$ to $K - 1$ telescopes to
  \begin{align*}
    I_{\mathrm{raw}}(K)
    &\;=\; \frac{1}{2}\left(3 - \frac{2K+1}{K^2} + 2 \sum_{j=2}^{K} \frac{1}{j^2}\right)
    \;=\; \frac{1}{2}\left(3 - \frac{2K-1}{K^2} + 2 \sum_{j=2}^{K-1} \frac{1}{j^2}\right) \\
    &\;\xrightarrow{K \to \infty}\; \frac{1}{2}\left(3 + 2\Bigl(\frac{\pi^2}{6} - 1\Bigr)\right)
    \;=\; \frac{1}{2} + \frac{\pi^2}{6}.
  \end{align*}
  (Only the elementary numerator identity $(2k+1)((k+1)^2 - k^2) = (2k+1)^2$ is formalized in Lean as \texttt{raw\_band\_numerator}.)
  \item Second term: the piecewise-linear function $\min(1 - kt, (k+1)t - 1)$ vanishes at $t = \frac{1}{k+1}$ and $t = \frac{1}{k}$ and peaks at $t = \frac{2}{2k+1}$ with value $\frac{1}{2k+1}$. Hence $2\min(1-kt, (k+1)t-1)$ encloses a triangle of base $\frac{1}{k} - \frac{1}{k+1} = \frac{1}{k(k+1)}$ and height $\frac{2}{2k+1}$, so its integral is
  \[
    \int_{1/(k+1)}^{1/k} 2\min\bigl(1 - kt,\; (k+1)t - 1\bigr)\,dt
    \;=\; \frac{1}{k(k+1)(2k+1)}.
  \]
  By partial fractions (numerator identity in Lean: \texttt{loss\_partial\_fraction\_num}),
  \[
    \frac{1}{k(k+1)(2k+1)} \;=\; \frac{1}{k} + \frac{1}{k+1} - \frac{4}{2k+1}.
  \]
  Using harmonic numbers $H_N = \sum_{j=1}^N 1/j$, the partial sum telescopes to
  \[
    I_{\mathrm{loss}}(K) \;:=\; \sum_{k=1}^{K-1} \frac{1}{k(k+1)(2k+1)}
    \;=\; 3 + 4(H_{K-1} - H_{2K-2}) - \frac{4}{2K-1} + \frac{1}{K}.
  \]
  Since $H_{2M} - H_M \to \ln 2$ as $M \to \infty$, we obtain
  \[
    I_{\mathrm{loss}}(K) \;\xrightarrow{K \to \infty}\; 3 - 4 \ln 2.
  \]
\end{enumerate}

Let $S_K := \frac{1}{2} + I_{\mathrm{raw}}(K) - I_{\mathrm{loss}}(K)$, so $\lim_{K \to \infty} S_K = \frac{\pi^2}{6} + 4 \ln 2 - 2 = C$.

Now assume $r \ge 2 K^2$ so that every prime $p > r / K$ satisfies $p > \sqrt{2r}$. Observe that the number of primes $p \in (r/K, r)$ with $r \bmod p \in \{0, 1, p-1\}$ is at most $3 \log_2(r+1)$ (since $p$ must divide $r - 1$, $r$, or $r + 1$), and by Lemma~\ref{lem:typeab} each such prime contributes at most $3r - 4$ vectors, for a total of $O(r \log r) = o(r^2/\log r)$. Similarly, the $9(2k+1)$ and $6$ error terms in Theorem~\ref{thm:m2} summed over all $p \in (r/K, r)$ are at most $9(2K-1)\pi(r) = O_K(r/\log r) = o(r^2/\log r)$, the trivial sets $\mathcal{T}_r$ contribute $2r - 2 = o(r^2/\log r)$, and $p = r$ contributes at most $r = o(r^2/\log r)$. Moreover, replacing $2r - 3 - p$ by $2r - p$ on $r < p \le 2r - 2$ changes the sum by at most $3\pi(2r) = O(r/\log r) = o(r^2/\log r)$, and the finitely many band endpoints $r/k$ ($1 \le k \le K$) contribute at most $O_K(r) = o(r^2/\log r)$.

\emph{Lower bound.} By Theorem~\ref{thm:decoder}, the sets $\mathcal{N}_r(p)$ ($r < p \le 2r - 2$) and $\mathcal{G}(r, p)$ ($r/K < p < r$, $2 \le r \bmod p \le p - 2$) are pairwise disjoint. Using Theorems~\ref{thm:m1}(3) and~\ref{thm:m2}(3), together with Lemma~\ref{lem:pnt} applied to $f_0(t) = 2 - t$ on $[1, 2]$ (giving integral $\frac{1}{2}$) and to each $f_k$ on $[\frac{1}{k+1}, \frac{1}{k}]$ ($1 \le k \le K-1$), we obtain
\[
  \liminf_{r \to \infty} \frac{n_r \log r}{r^2} \;\ge\; S_K.
\]

\emph{Upper bound.} Partition all primes into five classes: $p > 2r - 2$ (contributing only $\mathcal{T}_r$), $r < p \le 2r - 2$, $p = r$ (contributing at most $r = o(r^2/\log r)$), $r/K < p < r$, and $p \le r/K$. Applying Theorems~\ref{thm:m1}(1)-(3), \ref{thm:m2}(1),(3), Corollary~\ref{cor:small-primes}, and Lemma~\ref{lem:pnt}, we obtain
\[
  \limsup_{r \to \infty} \frac{n_r \log r}{r^2} \;\le\; S_K + \frac{2}{K} + \frac{1}{2K^2}.
\]

Letting $K \to \infty$ gives $\lim_{r \to \infty} \frac{n_r \log r}{r^2} = C = \frac{\pi^2}{6} + 4 \ln 2 - 2$, completing the proof.
\end{proof}

\section{Exact Finite Data, Correction of \texorpdfstring{$n_6$}{n6}, and Verification}\label{sec:data}

Table~\ref{tab:small-nr} compares our exact counts $n_r$ for $1 \le r \le 12$ against Table~4 (page~15) of Glasby, Praeger, and Xia~\cite[arXiv:1401.2748v3]{GPX2016}. Every entry agrees except $r = 6$, where the true count is $n_6 = 27$ rather than $24$. All 27 witnesses for $r = 6$ (Table~\ref{tab:r6-witnesses}) were verified in three independent ways: (i) via direct computation of the Jordan canonical form of $J_6 \otimes J_s$ over $\F_p$ by exact row reduction of $(J_6 \otimes J_s - I)^k$ in \texttt{scripts/verify\_zero\_float.py} (zero mismatches across all $1 \le r \le 6$); (ii) via the exact determinant valuation using $F_p(n) = \sum_{j=0}^{n-1} v_p(j!)$; and (iii) inside the Lean~4.36.0 kernel via \texttt{n6\_eq\_27} and \texttt{r6\_witnesses\_27\_distinct\_masks} (which verify distinctness and count for the level-$k$ mask function \texttt{zMaskAt} over $\{2,3,5,7,11\}$). At $r = 6$, $12$ vectors are unique to the $m = 2$ band ($9$ unique to $p = 5$, and $3$ unique to $p = 3$, namely masks \texttt{00100}, \texttt{10110}, and \texttt{01101}); because Table~4 of arXiv:1401.2748v3 records only the cardinality $n_6 = 24$ and not the underlying list of masks, we make no claim as to which three vectors were omitted in the original calculation.

\begin{table}[htbp]
\centering
\caption{Exact values of $n_r$ for $1 \le r \le 12$, compared with Table~4 (page~15) of arXiv:1401.2748v3, with band cardinalities ($m \ge 3$, $m = 2$, $m = 1$; bands may overlap on trivial and small-$r$ vectors). For $r = 1$, $m(1,p) = 0$ for every prime, and the unique empty support is recorded in the $|B_{m=1}|$ column. Verified by \texttt{scripts/verify\_zero\_float.py} (including a prime $p \ge 2r - 1$ for every $r \ge 2$); $n_1,\dots,n_6$ also checked for \texttt{zMaskAt} in Lean~4.36.0.}\label{tab:small-nr}
\begin{tabular}{rrrrrr}
\toprule
$r$ & Exact $n_r$ & Table~4 (v3) & $|B_{m \ge 3}|$ & $|B_{m = 2}|$ & $|B_{m = 1}|$ \\
\midrule
""" + tab1_body + r"""
\bottomrule
\end{tabular}
\end{table}

To compare finite values of $n_r$ with the asymptotic law, define the global limiting density $f : (0, 2] \to \R$ piecewise by setting $f(v) := 2 - v$ for $v \in [1, 2]$, and for each integer $k \ge 1$ and $v \in [\frac{1}{k+1}, \frac{1}{k})$, setting
\[
  f(v) := f_k(v) = (2k + 1)v - 2\min\bigl(1 - kv,\; (k+1)v - 1\bigr)
  = \begin{cases}
    2 - v & \text{if } \frac{1}{k+1} \le v \le \frac{2}{2k+1}, \\
    (4k + 1)v - 2 & \text{if } \frac{2}{2k+1} \le v < \frac{1}{k}.
  \end{cases}
\]
(Choosing left- vs.\ right-continuous values at the discrete endpoints $1/k$ does not affect the integral.) Define the clipped PNT-corrected integral
\[
  C_{\mathrm{eff}}(r) \;:=\; \frac{\log r}{r^2} \int_{\sqrt{r}}^{2r} \frac{r f(t/r)}{\log t}\,dt,
\]
integrated over the exact interval $[\sqrt{r}, 2r]$ (so the lowest active $m = 2$ band $k = \lfloor \sqrt{r} \rfloor$ is clipped at $t = \sqrt{r}$). Table~\ref{tab:ext-nr} reports the exact values of $n_r$ and band cardinalities for the finite set $r \in \{15, 20, 25, 30, 40, 50, 60, 80, 100, 120, 150, 200, 250, 300, 400, 500\}$, alongside $n_r \log r / r^2$ and $C_{\mathrm{eff}}(r)$ (50-digit \texttt{mpmath}, supplementary numerical check). For each fixed $k$, $\log(r/k) = \log r - \log k$ differs relatively from $\log r$ by $O_k(1/\log r)$, and expanding $1/\log(rv) = (\log r)^{-1}(1 - \frac{\log v}{\log r} + O((\frac{\log v}{\log r})^2))$ on fixed bands explains the slow approach of $C_{\mathrm{eff}}(r)$ to $C \approx 2.4175$ from above: supplementary 50-digit evaluations give $C_{\mathrm{eff}}(10^3) \approx """ + ceff_1e3 + r"""$, $C_{\mathrm{eff}}(10^4) \approx """ + ceff_1e4 + r"""$, $C_{\mathrm{eff}}(10^5) \approx """ + ceff_1e5 + r"""$, and $C_{\mathrm{eff}}(10^6) \approx """ + ceff_1e6 + r"""$. Figures~\ref{fig:conv}, \ref{fig:bands}, and~\ref{fig:density} visualize these exact and supplementary data.

\begin{table}[htbp]
\centering
\caption{Exact values of $n_r$ and band decomposition for $r \in \{15, 20, \dots, 500\}$ (from \texttt{certs/manifest.json}, including a prime $p \ge 2r - 1$ to capture all $2r - 2$ trivial supports in $|B_{m=1}|$), alongside normalized counts $n_r \log r / r^2$ and clipped PNT-corrected $C_{\mathrm{eff}}(r)$ (supplementary \texttt{mpmath} check).}\label{tab:ext-nr}
\begin{tabular}{rrrrrrr}
\toprule
$r$ & Exact $n_r$ & $|B_{m \ge 3}|$ & $|B_{m = 2}|$ & $|B_{m = 1}|$ & $n_r \log r / r^2$ & $C_{\mathrm{eff}}(r)$ \\
\midrule
""" + tab2_body + r"""
\bottomrule
\end{tabular}
\end{table}

\begin{figure}[htbp]
\centering
\includegraphics[width=0.86\textwidth]{figures/fig1_nr_convergence.png}
\caption{Exact normalized count $n_r \log r / r^2$ compared with the clipped PNT-corrected integral $C_{\mathrm{eff}}(r)$ and the limiting constant $C = \pi^2/6 + 4\ln 2 - 2 \approx 2.4175$.}\label{fig:conv}
\end{figure}

\begin{figure}[htbp]
\centering
\includegraphics[width=0.86\textwidth]{figures/fig2_band_decomposition.png}
\caption{Normalized sizes of the three prime-exponent bands $m \ge 3$, $m = 2$, and $m = 1$. Dotted horizontal lines indicate the limiting values $0$, $0.5$, and $C_{\mathrm{m2,net}} \approx 1.9175$.}\label{fig:bands}
\end{figure}

\begin{figure}[htbp]
\centering
\includegraphics[width=0.86\textwidth]{figures/fig3_p1_two_arc.png}
\caption{Exact limiting density profile $f(t)$ for $t = p/r \in (0, 2)$. The shaded region is the prefix/suffix loss $2\min(1 - kt, (k+1)t - 1)$ whose total area equals $3 - 4\ln 2$.}\label{fig:density}
\end{figure}

Table~\ref{tab:decoder} summarizes the exact test of the partial decoder~\eqref{eq:decoder} across $r \in \{40, 60, 100, 150, 200, 300\}$: every good non-trivial vector decodes to its exact generating prime $p$ with zero errors, and the non-trivial $m = 1$ vs.\ $m = 2$ overlap is zero in every tested case. (As noted in Section~1.2, this finite table supplements the general proof of Theorem~\ref{thm:decoder}.)

\begin{table}[htbp]
\centering
\caption{Exact zero-error verification of the partial prime decoder $\mathcal{D}_r$ in~\eqref{eq:decoder} and non-trivial $m = 1$ vs.\ $m = 2$ overlap (from \texttt{certs/manifest.json}).}\label{tab:decoder}
\begin{tabular}{rrrrrr}
\toprule
$r$ & Good vectors & Decoded OK & Errors & Skipped boundary & $m{=}1 \cap m{=}2$ (non-triv.) \\
\midrule
""" + tab3_body + r"""
\bottomrule
\end{tabular}
\end{table}

\begin{table}[htbp]
\centering
\caption{Complete list of all 27 distinct deviation vectors for $r = 6$ (correcting $n_6 = 24$ in Table~4, page~15, of arXiv:1401.2748v3). Every entry is verified by direct Jordan canonical form of $J_6 \otimes J_s$ over $\F_p$ in Python, and distinctness of the corresponding 27 \texttt{zMaskAt} values is checked in Lean~4.36.0. Here the $i$-th character of $z$ is \texttt{1} iff $p \nmid \delta_i(6,s)$.}\label{tab:r6-witnesses}
\small
\begin{tabular}{rrrrcl}
\toprule
$p$ & $m$ & $s_0$ & $s$ verified & $z = z_1 z_2 z_3 z_4 z_5$ & $\eps(6, s, p)$ \\
\midrule
""" + tab4_body + r"""
\bottomrule
\end{tabular}
\end{table}

\section{Conclusion}\label{sec:conclusion}

Conditional only on the imported Iima-Iwamatsu determinant recurrence and the classical Prime Number Theorem, we have resolved Problem~16 of Glasby, Praeger, and Xia~\cite{GPX2016} on the asymptotic growth of the number $n_r$ of distinct Jordan deviation vectors $\eps(r,s,p)$ as $s \ge r$ and the prime $p$ vary, proving
\[
  \lim_{r \to \infty} \frac{n_r \log r}{r^2}
  \;=\; \frac{\pi^2}{6} + 4 \ln 2 - 2.
\]
Consequently, $n_r / 2^{r-1} \to 0$ exponentially fast, and $n_r = \Theta(r^2 / \log r)$. The exact level-$k$ cyclic-interval characterization (Theorem~\ref{thm:level}) also explains the finite-range structure cleanly and certifies the correction $n_6 = 27$ to Table~4 (page~15) of arXiv:1401.2748v3.

\section*{Acknowledgments}
This work was produced by Lluis Eriksson with AI research and formalization assistance from Google Antigravity.

\appendix
\sloppy

\section{Verification Summary and Reproduction Protocol for Read-Only Referees}\label{app:referee}

This appendix records the exact verification layers, theorem statements, and scope boundaries. Full verification of the executable artifacts requires inspecting the accompanying repository files.

\subsection{Layer Summary}

\begin{itemize}
  \item \textbf{Layer 1 (Exact zero-float, \texttt{scripts/verify\_zero\_float.py}):} Pure \texttt{int}/\texttt{Fraction} arithmetic, AST audit $(0,0,0)$. Outputs \texttt{certs/manifest.json} with: $\det(A_i)$ vs.\ product formula (""" + det_n + r""" checks, $2 \le r \le 8$, $r \le s \le r+5$); level-$k$ vs.\ superfactorial $p$-adic valuation (""" + lvl_n + r""" checks, $1 \le r \le 20$, $m(1,p)=0$); round-trip $z \mapsto \eps \mapsto z$ (""" + bij_n + r""" checks); $P_1$ two-arc formula, symmetry, and duality (""" + p1_n + r""" pairs, primes $p \le 29$, all $0 \le r_1, s_1 < p$); direct $\F_p$ Jordan canonical form of $J_r \otimes J_s$ ($1 \le r \le 6$, $n_6 = 27$ with 27 distinct witnesses); exact $n_r$ and band cardinalities for $r \in \{1,\dots,12\} \cup \{15,20,25,30,40,50,60,80,100,120,150,200,250,300,400,500\}$ (including a prime $p \ge 2r - 1$ realizing $\mathcal{T}_r$, cross-checked against brute-force $s_0 \in [0, p^m)$ for """ + bf_n + r""" values (superfactorial $F_p$ for $r \in \{2,\dots,12,15,20,25,30\}$ and level-$k$ masks for $r = 60$) and against the closed $m = 1$ formula of Theorem~\ref{thm:m1}); Theorem~\ref{thm:m2} exact formula, 3-case $M_y$ realization, upper/lower bounds, and cross-residue injectivity (""" + m2_pairs_n + r""" eligible pairs, $2 \le r \le 100$); Type~A/B bound (""" + tab_n + r""" pairs, $2 \le r \le 40$); decoder zero-error check ($r \in \{40, 60, 100, 150, 200, 300\}$ plus regression $(30,11,137)$); exact \texttt{Fraction} identities for $I_{\mathrm{raw}}(K)$ and $I_{\mathrm{loss}}(K)$ (""" + ser_n + r""" checks, $2 \le K \le 21$); and short-cut injectivity (""" + sc_n + r""" pairs, $10 \le r \le 200$).
  \item \textbf{Layer 2 (Supplementary 50-digit \texttt{mpmath}, \texttt{scripts/hp\_check.py}):} Evaluates $C$, $C_{\mathrm{m2,raw}}$, $C_{\mathrm{loss}}$, partial sums, and the clipped integral $C_{\mathrm{eff}}(r)$ over $[\sqrt{r}, 2r]$ to 50 digits (\texttt{certs/hp\_manifest.json}). Supplementary numerical illustration only; not used in any proof.
  \item \textbf{Layer 3 (\texttt{pytest} and LaTeX parity):} \texttt{pytest -v -W error tests/test\_all.py} (6/6 passing) and \texttt{python scripts/check\_tex\_parity.py} (parses all table cells of Tables~\ref{tab:small-nr} to~\ref{tab:r6-witnesses} and prose $C_{\mathrm{eff}}(10^3\dots 10^6)$ values, checking exact parity with the JSON manifests).
  \item \textbf{Layer 4 (Pure-\texttt{Init} Lean~4.36.0, \texttt{lean/JordanAsymptotics.lean}):} Built with \texttt{warningAsError = true}, zero Mathlib dependencies, checked by \texttt{lean/AuditAxioms.lean} and \texttt{lake env leanchecker --fresh JordanAsymptotics}. Every theorem listed below uses no axioms outside $\{\mathrm{propext}, \mathrm{Quot.sound}\}$ (zero \texttt{Classical.choice}, zero \texttt{sorryAx}, zero \texttt{Lean.ofReduceBool}).
  \item \textbf{Integrity:} \texttt{SHA256SUMS} uses LF line endings (\texttt{.gitattributes}: \texttt{* text=auto eol=lf}) and is verified via \texttt{sha256sum -c SHA256SUMS}.
\end{itemize}

\subsection{Lean~4.36.0 Theorem Inventory (25 Theorems, Exact Scope)}

\begin{table}[htbp]
\centering
\scriptsize
\caption{Summary of all 25 theorems audited in \texttt{lean/AuditAxioms.lean} (Pure-\texttt{Init} Lean~4.36.0, using no axioms outside $\{\mathrm{propext}, \mathrm{Quot.sound}\}$). External source files are required to inspect the full helper definitions and proofs.}\label{tab:lean-inv}
\begin{tabular}{lp{10.6cm}}
\toprule
Theorem name & Summary of formal statement \\
\midrule
\texttt{prevOne\_lt\_of\_pos} & $\forall i > 0,\ \mathrm{prevOne}\ z\ i < i$. \\
\texttt{distPrev\_pos} & $\forall i \ge 1,\ 1 \le \mathrm{distPrev}\ z\ i$. \\
\texttt{epsAt\_of\_false} & $i < r \land z\ i = \mathrm{false} \implies \mathrm{epsAt}\ r\ z\ i = \mathrm{epsAt}\ r\ z\ (i+1)$. \\
\texttt{epsAt\_of\_true} & $1 \le i < r \land z\ i = \mathrm{true} \implies \mathrm{epsAt}\ r\ z\ i > \mathrm{epsAt}\ r\ z\ (i+1)$. \\
\texttt{epsAt\_gt\_iff\_true} & $1 \le i < r \implies (\mathrm{epsAt}\ r\ z\ i > \mathrm{epsAt}\ r\ z\ (i+1) \leftrightarrow z\ i = \mathrm{true})$. \\
\texttt{z\_eq\_of\_eps\_eq} & Equality of $\mathrm{epsAt}\ r\ z_1\ i$ and $\mathrm{epsAt}\ r\ z_2\ i$ on $[1, r]$ implies $z_1\ i = z_2\ i$ on $[1, r-1]$. \\
\texttt{inAllowedSet\_iff\_twoArc} & For $r_1, s_1, i_1 < p$ ($p > 0$), \texttt{inAllowedSet} equals \texttt{inTwoArc}. \\
\texttt{inAllowedSet\_symm} & For $r_0, s_0 < M$, symmetry of \texttt{inAllowedSet} under $r_0 \leftrightarrow s_0$. \\
\texttt{inAllowedSet\_duality} & For $r_0, s_0, i_0 < M$, duality under $s_0 \mapsto (M-s_0) \bmod M$, $i_0 \mapsto (r_0+M-i_0) \bmod M$. \\
\texttt{cyclic\_pigeonhole} & For $M > 0$ and $a, b \le M$, $a + b \le \mathrm{cyclicOverlap}\ M\ a\ b\ t + M$. \\
\texttt{mod\_pow\_eq\_of\_le} & $k \le m \land s_1 \bmod p^m = s_2 \bmod p^m \implies s_1 \bmod p^k = s_2 \bmod p^k$. \\
\texttt{allowed\_level\_periodic} & Periodicity of \texttt{inAllowedSet} at level $p^k$ ($k \le m$) under $s_1 \equiv s_2 \pmod{p^m}$. \\
\texttt{coprime\_of\_distinct\_primes} & Distinct primes $p_1 \neq p_2$ satisfy $\neg(p_1 \mid p_2)$. \\
\texttt{shortcut\_mul\_distinct} & For distinct primes $p_1 \neq p_2$ with $k_2 + 1 < p_1$, $(k_1+1)p_1 \neq (k_2+1)p_2$. \\
\texttt{quotient\_bound\_mid\_primes} & For $2r < p_1^2, p_2^2$ and $p_1, p_2 < r$, $(r-1)/p_2 + 1 < p_1$. \\
\texttt{m1\_recovers\_prime} & If $r < p \le s_1 + r$, $a = s_1 + r - p$, $b = s_1$, then $r + (b - a) = p$. \\
\texttt{type\_ab\_bound} & If $r \ge 2$ and $p^{m-1} < r$, then $p^{m-1} + (2r - 3) \le 3r - 4$. \\
\texttt{loss\_partial\_fraction\_num} & $(k+1)(2k+1) + k(2k+1) = 4k(k+1) + 1$ (elementary numerator identity). \\
\texttt{raw\_band\_numerator} & $(2k+1)((k+1)^2 - k^2) = (2k+1)^2$ (elementary numerator identity). \\
\texttt{k1\_constant\_cross\_mul} & $9\cdot 24 - 4\cdot 8 = 23\cdot 8 \land 23\cdot 8\cdot 27 = 24\cdot 9\cdot 23$ (cross-multiplication). \\
\texttt{r6\_witnesses\_count} & \texttt{r6Witnesses.length = 27} (explicit list length). \\
\texttt{r6\_witnesses\_all\_ge6} & Every pair $(p, s) \in \texttt{r6Witnesses}$ satisfies $6 \le s$. \\
\texttt{r6\_witnesses\_27\_distinct\_masks} & Distinctness (\texttt{Nodup}) of \texttt{zMaskAt 6 s p} over \texttt{r6Witnesses}. \\
\texttt{n6\_eq\_27} & Exhaustive \texttt{zMaskAt 6} count over explicit lists for $p \in \{2,3,5,7,11\}$ equals $27$. \\
\texttt{n1\_to\_n5\_exact} & Exhaustive \texttt{zMaskAt} counts over explicit finite prime lists for $r = 1,\dots,5$ equal $1,2,4,8,14$. \\
\bottomrule
\end{tabular}
\end{table}

\noindent\textbf{Explicit non-formalized scope:} Lean does not formalize the determinant identity~\eqref{eq:delta-prod}, the direct $\F_p$ matrix rank computation of $J_r \otimes J_s$, the Prime Number Theorem, Abel summation, Lemma~\ref{lem:pnt}, the full telescoping/harmonic-number formulas for $I_{\mathrm{raw}}(K)$ and $I_{\mathrm{loss}}(K)$ or their limits, the completeness argument linking \texttt{zMaskAt} over finite prime lists to all primes and Jordan partitions, or the run-counting proofs of Theorems~\ref{thm:m2} and~\ref{thm:decoder}.

\begin{thebibliography}{9}

\bibitem{Barry2011}
M.~J.~J. Barry, \emph{Generators for decompositions of tensor products of modules}, Arch. Math. (Basel) \textbf{97} (2011), 503-512.

\bibitem{Barry2019}
M.~J.~J. Barry, \emph{More on periodicity and duality associated with Jordan partitions}, arXiv:1907.06519 (2019).

\bibitem{GPX2016}
S.~P. Glasby, C.~E. Praeger, and B. Xia, \emph{Decomposing modular tensor products, and periodicity of `Jordan partitions'}, J. Algebra \textbf{450} (2016), 570-587; arXiv:1401.2748v3 (2015).

\bibitem{Green1962}
J.~A. Green, \emph{The modular representation algebra of a finite group}, Illinois J. Math. \textbf{6} (1962), 607-619.

\bibitem{II2009}
K.-i. Iima and R. Iwamatsu, \emph{On the Jordan decomposition of tensored matrices of Jordan canonical forms}, Math. J. Okayama Univ. \textbf{51} (2009), 133-148.

\bibitem{Norman2008}
C.~W. Norman, \emph{On Jordan bases for the tensor product and Kronecker sum and their elementary divisors over fields of prime characteristic}, Linear Multilinear Algebra \textbf{56} (2008), 415-451.

\bibitem{Renaud1979}
J.-C. Renaud, \emph{The decomposition of products in the modular representation ring of a cyclic group of prime power order}, J. Algebra \textbf{58} (1979), 1-11.

\bibitem{Srinivasan1964}
B. Srinivasan, \emph{The modular representation ring of a cyclic $p$-group}, Proc. London Math. Soc. (3) \textbf{14} (1964), 677-688.

\end{thebibliography}

\end{document}
"""
    (root / "paper" / "main.tex").write_text(tex)
    print(f"WROTE paper/main.tex ({len(tex)} bytes)")


if __name__ == "__main__":
    main()
