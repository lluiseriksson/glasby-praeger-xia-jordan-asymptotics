"""Generate paper/main.tex with exact table cells drawn from certs/manifest.json and certs/hp_manifest.json."""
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

    # Table 1 rows (r = 1..12)
    tab1_rows = []
    for row in m["small_nr_table"]:
        note = " (erratum)" if row["r"] == 6 else ""
        tab1_rows.append(
            f"        {row['r']} & {row['n_r']} & {row['gpx_table1']} & {row['m_ge_3']} & {row['m_eq_2']} & {row['m_eq_1']} \\\\"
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
Let $J_r$ denote an $r \times r$ unipotent Jordan block over a field of prime characteristic $p > 0$. For $1 \le r \le s$, the Jordan canonical form of the Kronecker product $J_r \otimes J_s$ decomposes as $J_{\lambda_1} \oplus \cdots \oplus J_{\lambda_r}$, defining the Jordan partition $\lambda(r,s,p) = (\lambda_1, \dots, \lambda_r)$ and its deviation vector $\eps(r,s,p) = (\lambda_1 - s, \dots, \lambda_r - s)$. Glasby, Praeger, and Xia (\emph{J. Algebra} 450, 2016, pp.~570-587; arXiv:1401.2748v3) proved that the number $n_r$ of distinct deviation vectors $\eps(r,s,p)$ as $s \ge r$ and the prime $p$ vary satisfies $n_r \le 2^{r-1}$, and posed the open problem of determining the asymptotic size of $n_r$ as $r \to \infty$, and in particular whether $\lim_{r \to \infty} n_r / 2^{r-1}$ exists.

We resolve this problem completely and unconditionally by proving the exact asymptotic law
\[
  \lim_{r \to \infty} \frac{n_r \log r}{r^2}
  \;=\; \frac{\pi^2}{6} + 4 \ln 2 - 2
  \;\approx\; 2.417522789088.
\]
In particular, $\lim_{r \to \infty} n_r / 2^{r-1} = 0$, and $n_r$ is strictly sub-quadratic in $r$. The proof rests on an exact level-$k$ cyclic-interval characterization of the $p$-adic non-vanishing of the Iima-Iwamatsu determinants $\delta_i(r,s)$ (which also yields a short self-contained proof of Glasby-Praeger-Xia periodicity and duality), an explicit two-arc description of the residue mask $P_1(r_1,s_1,p)$, a three-line Type~A/B upper bound showing that all primes $p \le \sqrt{r}$ contribute only $O(r^{3/2}/\log r)$ vectors, an explicit prime-recovery decoder establishing pairwise disjointness across the dominant $m = 1$ ($r < p \le 2r-2$) and $m = 2$ ($\sqrt{2r} < p < r$) bands outside prefixes, suffixes, and a negligible boundary set, and Abel summation with the classical Prime Number Theorem.

In addition, we report and certify a finite correction to Table~1 of arXiv:1401.2748v3: $n_6 = 27$ rather than $24$, with all 27 deviation vectors realized by explicit pairs $(p, s)$ with $s \ge 6$ and directly verified via the Jordan canonical form of $J_6 \otimes J_s$ over $\F_p$. Verification scope is labeled strictly by layer: (a) the main asymptotic theorem (Theorem~\ref{thm:main}) and supporting structural results (Theorems~\ref{thm:level}, \ref{thm:m1}, \ref{thm:m2}, and \ref{thm:decoder}) are proved analytically using elementary combinatorics, $p$-adic valuations, and the classical Prime Number Theorem; (b) exact finite cases, including $\det(A_i)$, direct $\F_p$ Jordan forms for $1 \le r \le 6$, the level-$k$ check for $1 \le r \le 20$, the exact values of $n_r$ up to $r = 500$, and zero-error decoding on $r \in \{40, 60, 100, 150, 200, 300\}$, are verified by an AST-audited zero-float Python script; (c) 50-digit \texttt{mpmath} calculations are provided solely as supplementary numerical illustration; and (d) 25 core combinatorial, algebraic, and finite-certificate theorems are formalized in Pure-\texttt{Init} Lean~4.36.0 with axioms strictly contained in $\{\mathrm{propext}, \mathrm{Quot.sound}\}$.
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
be the number of distinct deviation vectors for fixed $r$ as both $s \ge r$ and the prime $p$ vary. In~\cite{GPX2016} (Theorem~1.2 / Theorem~\texttt{T:nr} of arXiv:1401.2748v3), Glasby, Praeger, and Xia proved the upper bound $n_r \le 2^{r-1}$, observed that equality holds for $r \le 4$, and tabulated $n_r$ for $1 \le r \le 12$ as $1, 2, 4, 8, 14, 24, 28, 45, 61, 78, 94, 118$. At the close of~\cite{GPX2016}, they stated the following open problem:

\begin{quote}
\emph{Determine the asymptotic size as $r \to \infty$ of the number $n_r$ of different vectors $\eps(r,s,p)$ where $s \ge r$ and $p$ vary. (Does the $\lim_{r \to \infty} n_r / 2^{r-1}$ exist?)}
\end{quote}

\subsection{Main Results}

We resolve this problem completely and unconditionally.

\begin{theorem}[Exact Asymptotic Law]\label{thm:main}
Let $n_r$ be the number of distinct deviation vectors $\eps(r,s,p)$ as $s \ge r$ and the prime $p$ vary. Then
\[
  \lim_{r \to \infty} \frac{n_r \log r}{r^2}
  \;=\; C \;:=\; \frac{\pi^2}{6} + 4 \ln 2 - 2
  \;\approx\; """ + C_short + r""".
\]
In particular, $\lim_{r \to \infty} n_r / 2^{r-1} = 0$, and $n_r = \Theta(r^2 / \log r)$ is strictly sub-quadratic in $r$.
\end{theorem}

The transcendental constant $C$ arises as the exact sum of three transparent geometric contributions:
\begin{equation}\label{eq:C-decomp}
  C \;=\;
  \underbrace{\frac{1}{2}}_{m=1:\; r < p \le 2r-2}
  \;+\;
  \underbrace{\left(\frac{1}{2} + \frac{\pi^2}{6}\right)}_{m=2:\; \text{raw } \sqrt{r} < p < r}
  \;-\;
  \underbrace{\bigl(3 - 4 \ln 2\bigr)}_{m=2:\; \text{prefix/suffix loss}},
\end{equation}
where $m = m(r,p) := \lceil \log_p r \rceil$ is the unique integer with $p^{m-1} < r \le p^m$. Numerically (to 50 digits, supplementary check),
\[
  \begin{aligned}
  C_{\mathrm{m2,raw}} &= \frac{1}{2} + \frac{\pi^2}{6} \approx """ + C_m2_short + r""",\\
  C_{\mathrm{loss}} &= 3 - 4 \ln 2 \approx """ + C_loss_short + r""",
  \qquad C_{\mathrm{m2,net}} \approx """ + C_m2_net_short + r""".
\end{aligned}
\]
For $k = 1$ ($r/2 < p < r$), the net contribution of the band is $\frac{9}{8} - \frac{1}{6} = \frac{23}{24}$, which is exactly $\frac{23}{27}$ of the raw band weight $\frac{9}{8}$.

We also establish a finite correction to the published table in arXiv:1401.2748v3.

\begin{proposition}[Correction to Table~1 of arXiv:1401.2748v3]\label{prop:n6}
For $r = 6$, the exact number of distinct deviation vectors is $n_6 = 27$ (rather than $24$ as printed in Table~1 of arXiv:1401.2748v3). For all $r \in \{1, 2, 3, 4, 5, 7, 8, 9, 10, 11, 12\}$, the values in Table~1 of arXiv:1401.2748v3 are exact.
\end{proposition}

\subsection{Explicit Verification and Scope Statement}

To maintain complete transparency between analytical proof, exact finite computation, supplementary numerical verification, and Lean formalization:
\begin{enumerate}
  \item \textbf{Purely analytical proofs (all $r, s, p$):} Sections~\ref{sec:level} through~\ref{sec:mainproof} prove unconditionally, without computer assistance, the bijection $z \leftrightarrow \eps$ (Proposition~\ref{prop:bij}), the exact level-$k$ cyclic-interval characterization (Theorem~\ref{thm:level}), the two-arc formula and symmetries of $P_1$ (Proposition~\ref{prop:p1}), the Type~A/B upper bound for all $p < r$ (Lemma~\ref{lem:typeab}), the exact $m = 1$ count (Theorem~\ref{thm:m1}), the exact $m = 2$ per-prime count and prefix/suffix classification (Theorem~\ref{thm:m2}), the explicit prime-recovery decoder establishing zero non-prefix/non-suffix collisions outside the negligible boundary set (Theorem~\ref{thm:decoder}), and the full asymptotic limit (Theorem~\ref{thm:main}) using only Abel summation and the classical Prime Number Theorem.
  \item \textbf{Exact zero-float computations:} The script \texttt{scripts/verify\_zero\_float.py} (AST audit $(0,0,0)$ for float/complex constants, calls, and transcendental attributes) certifies finite instances using exact integer and \texttt{Fraction} arithmetic: the determinant product identity $\det(A_i)$ for $2 \le r \le 8$, $r \le s \le r+5$, $1 \le i \le r-1$ (168 checks); the level-$k$ formula versus the superfactorial $p$-adic valuation and the bijection $z \leftrightarrow \eps$ for $1 \le r \le 20$ (6322 checks each); the $P_1$ two-arc formula, $(r_1, s_1)$ symmetry, and duality for primes $p \le 29$ (2268 checks); direct $\F_p$ Jordan canonical form computation of $J_r \otimes J_s$ for $1 \le r \le 6$ including all 27 witnesses for $r = 6$ (Proposition~\ref{prop:n6}); exact $n_r$ and band counts for $r \in \{1,\dots,12\}$ and extended values up to $r = 500$; the Type~A/B bound for $2 \le r \le 40$ (283 checks); exact zero-error prime decoding for $r \in \{40, 60, 100, 150, 200, 300\}$; exact \texttt{Fraction} partial-sum identities for $1 \le N \le 20$; and short-cut product injectivity for $10 \le r \le 200$ (3876 checks).
  \item \textbf{Supplementary high-precision numerical check:} The script \texttt{scripts/hp\_check.py} evaluates $C$, $C_{\mathrm{m2,raw}}$, $C_{\mathrm{loss}}$, partial sums, and the PNT-corrected integral $C_{\mathrm{eff}}(r)$ to 50 digits using \texttt{mpmath}. These evaluations are purely illustrative and are not used in any proof.
  \item \textbf{Pure-\texttt{Init} Lean~4.36.0 formalization:} The module \texttt{lean/JordanAsymptotics.lean} (compiled with \texttt{warningAsError = true}, zero Mathlib, and verified by \texttt{leanchecker --fresh}) formally proves 25 theorems, all with axioms strictly contained in $\{\mathrm{propext}, \mathrm{Quot.sound}\}$ (zero \texttt{Classical.choice}, zero \texttt{sorryAx}, zero \texttt{Lean.ofReduceBool}). A complete theorem-by-theorem inventory appears in Appendix~\ref{app:referee}. Lean does \emph{not} formalize the Prime Number Theorem, Abel summation, the direct $\F_p$ matrix rank computation of $J_r \otimes J_s$, or the multi-case decoder proof for general $r$; those steps are proved analytically in Sections~\ref{sec:decoder} to~\ref{sec:mainproof} and cross-checked by the exact Python suite.
\end{enumerate}

\section{Reduction to Zero-Indicator Vectors and Level-\texorpdfstring{$k$}{k} Cyclic Intervals}\label{sec:level}

Recall from Iima and Iwamatsu~\cite[Section~2]{II2009} and Glasby, Praeger, and Xia~\cite[Equations~(E:delta1) to (E:delta3)]{GPX2016} the family of $i \times i$ integer matrices
\[
  A_i(r,s) \;:=\; \left(\binom{s + r - 2i}{s - i + j - k}\right)_{0 \le j, k \le i-1}
  \qquad (1 \le i \le r),
\]
with $\delta_i(r,s) := \det A_i(r,s) \in \Z$, $\delta_0(r,s) = \delta_r(r,s) = 1$, and the closed product formula
\begin{equation}\label{eq:delta-prod}
  \delta_i(r,s)
  \;=\; \prod_{j=0}^{i-1} \frac{\binom{r+s-2i+j}{r-i}}{\binom{r-i+j}{j}}
  \;=\; \prod_{a=0}^{r-i-1} \prod_{b=0}^{i-1} \frac{s - i + 1 + a + b}{1 + a + b}.
\end{equation}
By~\cite[Theorem~2.2.9]{II2009} (quoted as Theorem~\texttt{T:II} in~\cite{GPX2016}), for $1 \le r \le s$ and prime $p$, the deviation vector entries $\eps_i = \lambda_i - s$ satisfy the downward recurrence (for $i = r, r-1, \dots, 1$, with $\delta_0 = \delta_r = 1$):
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

\begin{proposition}[Bijection $z \leftrightarrow \eps$]\label{prop:bij}
For every $r \ge 1$ and every indicator vector $z \in \{0,1\}^{r-1}$ (with $z_0 = z_r = 1$), the sequence $\eps = (\eps_1, \dots, \eps_r)$ generated by~\eqref{eq:eps-rec} satisfies, for every $1 \le i \le r-1$,
\[
  \eps_i > \eps_{i+1} \;\Longleftrightarrow\; z_i = 1.
\]
Consequently, the map $z \mapsto \eps$ is a bijection onto the set of realized deviation vectors, and
\[
  n_r \;=\; \bigl|\{S(r,s,p) : s \ge r,\; p \text{ prime}\}\bigr|.
\]
\end{proposition}

\begin{proof}
If $z_i = 0$, then~\eqref{eq:eps-rec} gives $\eps_i = \eps_{i+1}$. If $z_i = 1$ with $1 \le i \le r-1$, let $b \in \{i+1, \dots, r\}$ be the smallest index strictly above $i$ with $z_b = 1$. By downward induction, $\eps_{i+1} = \eps_b$, and the distance from $b$ back to the previous $1$ is exactly $b - i$, so $\eps_b = r - 2b + (b - i) = r - b - i$. Meanwhile $\eps_i = r - 2i + d(i)$ with $d(i) \ge 1$. Therefore $\eps_i - \eps_{i+1} = (b - i) + d(i) \ge 2 > 0$. Thus $z_i$ is uniquely recovered from $\eps$ for every $1 \le i \le r-1$. (This argument is also formalized in full generality in Lean~4.36.0 as \texttt{epsAt\_gt\_iff\_true} and \texttt{z\_eq\_of\_eps\_eq}.)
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
Let $1 \le r \le s$, $p$ be a prime, and $m = \lceil \log_p r \rceil$ (so $p^{m-1} < r \le p^m$). For every $1 \le i \le r-1$,
\[
  p \nmid \delta_i(r,s)
  \;\Longleftrightarrow\;
  \forall\, k \in \{1, \dots, m\},\quad
  (i \bmod p^k) \in P\bigl(p^k;\; r \bmod p^k,\; s \bmod p^k\bigr).
\]
Consequently, writing $S_k(r,s,p) := \{i \in \{1,\dots,r-1\} : (i \bmod p^k) \in P(p^k; r \bmod p^k, s \bmod p^k)\}$, we have
\[
  S(r,s,p) \;=\; \bigcap_{k=1}^{m} S_k(r,s,p).
\]
\end{theorem}

\begin{proof}
Taking the $p$-adic valuation of~\eqref{eq:delta-prod} gives
\[
  v_p(\delta_i(r,s)) \;=\; \sum_{k=1}^{\infty} \bigl(N_k - D_k\bigr),
\]
where
\begin{align*}
  N_k &= \bigl|\{(a,b) \in \{0,\dots,r-i-1\} \times \{0,\dots,i-1\} : p^k \mid (s - i + 1 + a + b)\}\bigr|, \\
  D_k &= \bigl|\{(a,b) \in \{0,\dots,r-i-1\} \times \{0,\dots,i-1\} : p^k \mid (1 + a + b)\}\bigr|.
\end{align*}
Write $M = p^k$, $a_0 = i \bmod M$, $b_0 = (r - i) \bmod M$, $r_0 = r \bmod M$, and $s_0 = s \bmod M$. Write $i = q_2 M + a_0$ and $r - i = q_1 M + b_0$. Every complete block of $M$ consecutive values of $a$ (for any fixed $b$) contains exactly one solution to $a + b + c \equiv 0 \pmod M$, independent of $c$; similarly for every complete block of $M$ consecutive values of $b$. Therefore the quotient contributions cancel identically in $N_k - D_k$, leaving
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

Consequently, $v_p(\delta_i(r,s)) = 0$ (i.e., $p \nmid \delta_i(r,s)$) if and only if $\widetilde{N}_k = \widetilde{D}_k$ for every $k \ge 1$. For $k > m$, we have $M = p^k > p^m \ge r$, so $a_0 = i$, $b_0 = r - i$, and $a_0 + b_0 = r < M$, whence $\widetilde{D}_k = 0$. Moreover, $p^k \mid x$ implies $p^m \mid x$ for every integer $x$, so $\widetilde{N}_m = 0$ forces $\widetilde{N}_k = 0 = \widetilde{D}_k$ for all $k > m$. It therefore suffices to check $1 \le k \le m$.

Fix $1 \le k \le m$ and set $i_0 = a_0 = i \bmod M$.
\begin{itemize}
  \item If $i_0 = 0$ or $i_0 = r_0$, then $a_0 = 0$ or $b_0 = 0$, so $\widetilde{N}_k = \widetilde{D}_k = 0$ unconditionally.
  \item If $0 < i_0 < r_0$, then $b_0 = r_0 - i_0$ and $a_0 + b_0 = r_0 < M$, so $\widetilde{D}_k = 0$. As $(t,u)$ ranges over $[0, i_0-1] \times [0, r_0-i_0-1]$, the sum $t + u + 1$ covers exactly the interval $[1, r_0 - 1]$. Hence $\widetilde{N}_k = 0$ if and only if $(i_0 - s_0) \bmod M \notin [1, r_0 - 1]$. Since $0 \le i_0 < r_0 < M$ and $0 \le s_0 < M$:
  \begin{itemize}
    \item when $i_0 \ge s_0$, we have $0 \le i_0 - s_0 < r_0$, so $(i_0 - s_0) \bmod M \notin [1, r_0-1]$ iff $i_0 = s_0$;
    \item when $i_0 < s_0$, we have $(i_0 - s_0) \bmod M = M + i_0 - s_0 \in [1, M-1]$, which avoids $[1, r_0-1]$ iff $M + i_0 - s_0 \ge r_0$, i.e., $s_0 + r_0 \le i_0 + M$.
  \end{itemize}
  Together these are precisely condition~(2) of Definition~\ref{def:Pk}.
  \item If $r_0 < i_0 < M$, then $b_0 = M + r_0 - i_0$ and $a_0 + b_0 = M + r_0 > M$, so $\widetilde{D}_k = r_0$. Using $|A \cap B| = a_0 + b_0 - M + |A^c \cap B^c|$, equality $\widetilde{N}_k = r_0$ holds iff $A^c \cap B^c = \emptyset$. Here $A^c = \{i_0 + t' : 0 \le t' < M - i_0\}$ and $B^c = \{(i_0 - s_0 - 1 - b_0 - u') \bmod M : 0 \le u' < i_0 - r_0\}$. Disjointness holds iff $t' + u' + 1 \not\equiv i_0 - s_0 - r_0 \pmod M$ for all such $(t', u')$. Since $t' + u' + 1$ covers exactly $[1, M - r_0 - 1]$, this is equivalent to $(s_0 + r_0 - i_0) \bmod M \in [0, r_0]$. Because $r_0 < i_0 < M$ and $0 \le s_0 < M$, we have $-M < s_0 + r_0 - i_0 < M + r_0$: if $s_0 + r_0 - i_0 < 0$ then $(s_0 + r_0 - i_0) + M \in [1, M-1]$ cannot lie in $[0, r_0]$ because $s_0 + M < i_0$ is impossible for $s_0 \ge 0$ and $i_0 < M$. Hence $(s_0 + r_0 - i_0) \bmod M \in [0, r_0]$ iff $0 \le s_0 + r_0 - i_0 \le r_0$, which is $s_0 \le i_0 \le s_0 + r_0$, precisely condition~(3) of Definition~\ref{def:Pk}. \qedhere
\end{itemize}
\end{proof}

\begin{corollary}[Periodicity and Mirror Duality]\label{cor:period-dual}
For $m = \lceil \log_p r \rceil$:
\begin{enumerate}
  \item $S(r,s,p)$ depends only on $s \bmod p^m$ (giving an independent short proof of the periodicity theorem of~\cite{GPX2016}).
  \item Writing $s' = (-s) \bmod p^m$, we have $i \in S(r,s,p) \iff r - i \in S(r, s', p)$ for every $1 \le i \le r-1$ (mirror duality reversing $z$).
\end{enumerate}
\end{corollary}

\begin{proof}
\sloppy Part~(1) is immediate because $k \le m$ implies $p^k \mid p^m$ (formalized in Lean as \texttt{allowed\_level\_periodic}). For part~(2), let $M = p^k$ ($1 \le k \le m$), $r_0 = r \bmod M$, $s_0 = s \bmod M$, and $i_0 = i \bmod M$. Then $s' \bmod M = (M - s_0) \bmod M$ and $(r - i) \bmod M = (r_0 + M - i_0) \bmod M$. A direct case verification (formalized in Lean as \texttt{inAllowedSet\_duality}) shows that
\[i_0 \in P(M; r_0, s_0) \iff (r_0 + M - i_0) \bmod M \in P(M; r_0, (M - s_0) \bmod M).\]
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

Call a subset $S \subseteq \{1, \dots, r-1\}$ \emph{trivial} if it is empty, full ($\{1,\dots,r-1\}$), a prefix ($\{1,\dots,u\}$), or a suffix ($\{\ell,\dots,r-1\}$). There are exactly $2r - 2$ trivial subsets (for $r \ge 2$); write $\mathcal{T}_r$ for this set, and write $\mathcal{N}_r(p)$ for the set of all non-trivial subsets $S(r,s,p)$ realized by prime $p$ as $s \ge r$ varies.

\subsection{The \texorpdfstring{$m = 1$}{m = 1} Band (\texorpdfstring{$p \ge r$}{p >= r})}

\begin{theorem}[Exact $m = 1$ Classification]\label{thm:m1}
Let $r \ge 2$ and let $p \ge r$ be a prime.
\begin{enumerate}
  \item If $p > 2r - 2$, then $\mathcal{N}_r(p) = \emptyset$ (every $S(r,s,p)$ is trivial).
  \item If $p = r$, then $|\mathcal{N}_r(r)| \le r$.
  \item If $r < p \le 2r - 2$, writing $s_1 = s \bmod p$, we have
  \[
    S(r,s,p) \;=\; [1, r-1] \cap [s_1 + r - p,\; s_1].
  \]
  Hence $\mathcal{N}_r(p)$ consists of precisely the $2r - 3 - p$ contiguous intervals $[u, u + d - 1]$ of fixed length $d = p - r + 1$ with $2 \le u \le r - d - 1$. In particular, the sets $\mathcal{N}_r(p)$ for distinct primes $p \in (r, 2r - 2]$ are pairwise disjoint, and every $S \in \mathcal{N}_r(p)$ satisfies $r + |S| - 1 = p$.
\end{enumerate}
\end{theorem}

\begin{proof}
For $p > r$, we have $m = 1$ and $r \bmod p = r$, so every $i \in \{1, \dots, r-1\}$ falls in case~(2) of Definition~\ref{def:Pk}. Thus $S(r,s,p) = [1, r-1] \cap [s_1 + r - p, s_1]$.
\begin{itemize}
  \item If $p > 2r - 2$, then for every $s_1 \in \{0, \dots, p-1\}$ we cannot simultaneously have $s_1 + r - p \ge 2$ and $s_1 \le r - 2$ (adding yields $r \ge p - r + 4$, contradicting $p > 2r - 2$). Hence $S(r,s,p)$ is always trivial.
  \item If $p = r$, periodicity mod $r$ implies at most $r$ vectors total.
  \item If $r < p \le 2r - 2$, then $S(r,s,p)$ is non-trivial iff $s_1 + r - p \ge 2$ and $s_1 \le r - 2$, i.e., $p - r + 2 \le s_1 \le r - 2$. There are exactly $(r - 2) - (p - r + 2) + 1 = 2r - 3 - p$ such values of $s_1$ (if $p = 2r - 2$, this count is $-1$, meaning $\emptyset$ and $0$ vectors). Each gives a distinct interval of length $d = s_1 - (s_1 + r - p) + 1 = p - r + 1$, so $r + |S| - 1 = p$ (formalized as \texttt{m1\_recovers\_prime}), which uniquely determines $p$. \qedhere
\end{itemize}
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
Combining both classes gives at most $p^{m-1} + 2r - 3$ distinct vectors. Since $p^{m-1} \le r - 1$, this is at most $3r - 4$ (formalized as \texttt{type\_ab\_bound}).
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
Immediate from Lemma~\ref{lem:typeab} and the Prime Number Theorem: $\pi(r/K) = (1 + o_K(1)) r / (K \log r)$ and $\sum_{p \le r/K} p = (1 + o_K(1)) r^2 / (2 K^2 \log r)$.
\end{proof}

\subsection{The Dominant \texorpdfstring{$m = 2$}{m = 2} Band (\texorpdfstring{$\sqrt{2r} < p < r$}{sqrt(2r) < p < r})}

Fix a prime $p$ with $\sqrt{2r} < p < r$ (so $m = 2$ and $p^2 > 2r$). Write $r = k p + r_1$ with $k = \lfloor r/p \rfloor \ge 1$ and $0 \le r_1 < p$. By Theorem~\ref{thm:level} with $m = 2$, since $r \bmod p^2 = r$, every $s \ge r$ with $s_2 = s \bmod p^2$ and $s_1 = s \bmod p$ satisfies
\begin{equation}\label{eq:m2-master}
  S(r,s,p) \;=\; I_2(s_2) \;\cap\; \bigl\{i \in \{1,\dots,r-1\} : (i \bmod p) \in P(p; r_1, s_1)\bigr\},
\end{equation}
where $I_2(s_2) := [1, r-1] \cap [s_2 + r - p^2,\; s_2]$. Because $p^2 > 2r$, the three regimes of $s_2 \in [0, p^2 - 1]$ are pairwise disjoint:
\begin{itemize}
  \item \emph{Right cut (R):} $0 \le s_2 \le r - 2$, where $I_2(s_2) = [1, s_2]$.
  \item \emph{Middle / no cut (M):} $r - 1 \le s_2 \le p^2 - r + 1$, where $I_2(s_2) = [1, r - 1]$.
  \item \emph{Left cut (L):} $p^2 - r + 2 \le s_2 \le p^2 - 1$, where $I_2(s_2) = [s_2 + r - p^2, r - 1]$.
\end{itemize}

For a prime $p \in (\sqrt{2r}, r)$ with $2 \le r_1 \le p - 2$, define the \emph{boundary residue set}
\[
  B(r, p) \;:=\; \{0, 1, p - 1,\; r_1 - 1, r_1, r_1 + 1,\; p - r_1 - 1, p - r_1, p - r_1 + 1\} \bmod p,
\]
so $|B(r, p)| \le 9$. Call a residue $s_1 \in \{0, \dots, p-1\} \setminus B(r, p)$ \emph{good}. Every good $s_1$ satisfies $2 \le r_1, s_1 \le p - 2$, $|r_1 - s_1| \ge 2$, and $|r_1 + s_1 - p| \ge 2$, so by Proposition~\ref{prop:p1}, $P(p; r_1, s_1)$ consists of two disjoint cyclic arcs of length $L_{\mathrm{arc}} \ge 3$ separated by two disjoint cyclic gaps of lengths $g_1, g_2 \ge 1$.

Let $\mathcal{G}(r, p) \subseteq \mathcal{N}_r(p)$ denote the set of all non-trivial vectors $S(r,s,p)$ with $s_1 \notin B(r, p)$.

\begin{theorem}[Exact Per-Prime Count for $m = 2$]\label{thm:m2}
Let $p$ be a prime with $\sqrt{2r} < p < r$, and write $r = k p + r_1$ with $k = \lfloor r/p \rfloor \ge 1$ and $2 \le r_1 \le p - 2$.
\begin{enumerate}
  \item For every fixed residue $s_1 \in \{0, \dots, p-1\}$, as $s_2 \equiv s_1 \pmod p$ varies over $[0, p^2 - 1]$, there are \emph{at most} $2k + 1$ distinct sets $S(r,s,p)$, and hence
  \[
    |\mathcal{N}_r(p)| \;\le\; (2k + 1) p - 2\min(r_1, p - r_1) + 18(2k + 1).
  \]
  \item For every good residue $s_1 \notin B(r, p)$, the number of distinct non-trivial sets $S(r,s,p)$ with $s_2 \equiv s_1 \pmod p$ is:
  \begin{itemize}
    \item $2k$ if $r_1 + s_1 < p$ and $s_1 < r_1$ (the unique trivial vector is the right cut $q = 0$, a prefix), or if $r_1 + s_1 > p$ and $s_1 > r_1$ (the unique trivial vector is the left cut $q' = 1$, a suffix);
    \item $2k + 1$ otherwise (no trivial vector occurs).
  \end{itemize}
  Consequently,
  \[
    |\mathcal{G}(r, p)| \;\ge\; (2k + 1) p - 2\min(r_1, p - r_1) - 18(2k + 1).
  \]
\end{enumerate}
\end{theorem}

\begin{proof}
By mirror duality (Corollary~\ref{cor:period-dual}(2)), which swaps $s_1 \leftrightarrow p - s_1$, exchanges $r_1 + s_1 < p$ with $r_1 + s_1 > p$, swaps right cuts with left cuts, fixes the middle cut, and swaps prefixes with suffixes, it suffices to analyze the case $r_1 + s_1 < p$ with $s_1 \in \{0, \dots, p-1\}$ (first for good $s_1$, then noting the edge count for $s_1 \in B(r, p)$).

When $r_1 + s_1 < p$, Proposition~\ref{prop:p1} gives $P_1 := P(p; r_1, s_1) = [0, a] \cup [b, r_1 + s_1]$ where $a = \min(r_1, s_1)$ and $b = \max(r_1, s_1)$. Notice that $0, r_1, s_1, r_1 + s_1$ all belong to $P_1$.

\emph{Right cuts:} Write $s_2 = q p + s_1$ with $s_2 \in [0, r - 2] = [0, kp + r_1 - 2]$.
\begin{itemize}
  \item If $s_1 \le r_1 - 2$, then $q \in \{0, 1, \dots, k\}$. For $q = k$, we have $s_2 = kp + s_1 \le r - 2$, and the interval $[kp + s_1 + 1, r - 1]$ reduces mod $p$ to $[s_1 + 1, r_1 - 1]$, which lies entirely in the gap $(a, b) = (s_1, r_1)$ of $P_1$. Therefore $S(r, kp + s_1, p) = S_{\mathrm{M}}$, coinciding with the middle cut. The remaining $k$ right cuts $q = 0, \dots, k-1$ have distinct maxima $\max(S) = qp + s_1 < kp$ (since $s_1 \in P_1$) and satisfy $\max(S_{\mathrm{M}}) = kp + s_1 > (k-1)p + s_1$. All $k + 1$ right/middle sets are thus pairwise distinct and satisfy $\min(S) = 1$ (for good $s_1$, since $a \ge 2$ implies $1 \in P_1$).
  \item If $s_1 \ge r_1 - 1$, then $q \in \{0, 1, \dots, k - 1\}$ (since $kp + s_1 \ge r - 1$). For good $s_1$ (so $s_1 \ge r_1 + 2$), $r_1 - 1 \in [0, r_1] \subseteq P_1$, so $\max(S_{\mathrm{M}}) = r - 1 > (k-1)p + s_1$. Since $s_1 \in P_1$, the $k$ right cuts have distinct maxima $qp + s_1$, giving again exactly $k + 1$ pairwise distinct right/middle sets, all with $\min(S) = 1$.
\end{itemize}

\emph{Left cuts:} Write $s_2 = p^2 - q' p + s_1$ with $s_2 \in [p^2 - r + 2, p^2 - 1]$. The left endpoint of $I_2(s_2)$ is
\[
  L(q') \;=\; s_2 + r - p^2 \;=\; (k - q') p + r_1 + s_1.
\]
Since $0 \le r_1 + s_1 < p$ and $r_1 + s_1 \ge 4$ (for good $s_1$), the condition $2 \le L(q') \le r - 1$ holds if and only if $q' \in \{1, 2, \dots, k\}$. For every such $q'$, we have $L(q') \equiv r_1 + s_1 \pmod p$, and $r_1 + s_1 \in P_1$, so $\min(S) = L(q') \ge 4 > 1$. The $k$ values $L(1) > L(2) > \cdots > L(k) \ge 4$ are strictly distinct, so all $k$ left cuts are pairwise distinct and distinct from all $k + 1$ right/middle cuts (which have $\min(S) = 1$).

Therefore, for every good $s_1$ with $r_1 + s_1 < p$, there are \emph{exactly} $(k + 1) + k = 2k + 1$ distinct sets $S(r,s,p)$. We now count how many are trivial (prefixes or suffixes):
\begin{itemize}
  \item Every set with $q' \ge 1$ has $\min(S) = L(q') \ge 4$, so it cannot be a prefix. Moreover, $L(1) = (k-1)p + r_1 + s_1 < kp$; since $kp \equiv 0 \pmod p$ lies in $P_1$ and $kp - 1 \equiv p - 1 \pmod p$ lies in the gap $(r_1 + s_1, p)$ (as $p - r_1 - s_1 \ge 2$), we have $kp - 1 \notin S$ while $L(1) < kp - 1 < kp \in S$. Thus no left cut is a suffix.
  \item For right/middle cuts, $q = 0$ gives $S = [1, s_1] \cap P_1$. If $s_1 \le r_1 - 2$, this equals $[1, s_1]$, which \emph{is} a prefix. If $s_1 \ge r_1 + 2$, then $r_1 + 1 \in (r_1, s_1)$ is absent while $s_1 \in S$, so it is not a prefix. Every $q \ge 1$ (and the middle cut) contains the gap $(a, b)$ inside $[1, p - 1]$, so none is a prefix or suffix.
\end{itemize}
Thus, in the case $r_1 + s_1 < p$, the exact count of good non-trivial sets for $s_1$ is $2k$ if $s_1 \le r_1 - 2$, and $2k + 1$ if $s_1 \ge r_1 + 2$.

Now count the number of good $s_1$ losing $1$:
\begin{itemize}
  \item If $r_1 < p - r_1$: the losing residues with $r_1 + s_1 < p$ are $s_1 \in [2, r_1 - 2]$ (count $\max(0, r_1 - 3)$), and by duality the losing residues with $r_1 + s_1 > p$ are $s_1 \in [p - r_1 + 2, p - 2]$ (count $\max(0, r_1 - 3)$). Total loss $= 2r_1 + O(1) = 2\min(r_1, p - r_1) + O(1)$.
  \item If $p - r_1 < r_1$: the losing residues with $r_1 + s_1 < p$ are $s_1 \in [2, p - r_1 - 2]$ (since $s_1 < p - r_1 < r_1$), and by duality the losing residues with $r_1 + s_1 > p$ are $s_1 \in [r_1 + 2, p - 2]$ (count $\max(0, p - r_1 - 3)$ each). Total loss $= 2(p - r_1) + O(1) = 2\min(r_1, p - r_1) + O(1)$.
\end{itemize}
Notice that for the at most $9$ boundary residues $s_1 \in B(r, p)$, each gives at most $2k + 1$ distinct sets (by the same $q, q'$ endpoint count, since any right cut $q \ge k+1$ or left cut $q' \ge k+1$ collapses to M, and $q = k$ collapses to M when $s_1 \le r_1 - 2$). Adding the upper bound $9(2k+1)$ for $B(r,p)$ and subtracting $2 \cdot 3$ (the at most $6$ residues in $B(r,p)$ overlapping the losing intervals) yields both the stated upper bound on $|\mathcal{N}_r(p)|$ and the stated lower bound on $|\mathcal{G}(r,p)|$.
\end{proof}

\section{Explicit Prime Recovery and Disjointness}\label{sec:decoder}

We now show that the sets $\mathcal{G}(r, p)$ for $p \in (\sqrt{2r}, r)$ and $\mathcal{N}_r(p)$ for $p \in (r, 2r - 2]$ are \emph{pairwise disjoint} for all $r \ge 2$. We prove this directly by exhibiting an explicit deterministic function $\mathcal{D}_r(S)$ recovering the prime $p$ from any set $S$ in their union.

For any non-empty subset $S \subseteq \{1, \dots, r-1\}$, decompose $S$ into its maximal contiguous intervals ($1$-runs) ordered from left to right:
\[
  S \;=\; [a_0, b_0] \sqcup [a_1, b_1] \sqcup \cdots \sqcup [a_{t-1}, b_{t-1}],
  \qquad a_{j+1} \ge b_j + 2,
\]
with run lengths $L_j := b_j - a_j + 1 \ge 1$. Let $\lpf(n)$ denote the largest prime factor of $n$. Define the decoder $\mathcal{D}_r(S)$ by:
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
    a_3 - a_1 & \text{if } t = 4 \text{ or } t \ge 5.
  \end{cases}
\end{equation}

\begin{theorem}[Zero-Error Prime Recovery and Pairwise Disjointness]\label{thm:decoder}
Let $r \ge 2$. Let $p$ be a prime in $(r, 2r - 2]$ with $S \in \mathcal{N}_r(p)$, or a prime in $(\sqrt{2r}, r)$ with $2 \le r_1 \le p - 2$ and $S \in \mathcal{G}(r, p)$. Then $\mathcal{D}_r(S) = p$. Consequently, all these sets $\mathcal{N}_r(p)$ and $\mathcal{G}(r, p)$ are pairwise disjoint.
\end{theorem}

\begin{proof}
First note a key arithmetic fact (formalized in Lean as \texttt{shortcut\_mul\_distinct} and \texttt{quotient\_bound\_mid\_primes}): for any prime $p \in (\sqrt{2r}, r)$ and $k = \lfloor r/p \rfloor$, we have $k < r/p < \sqrt{r/2} < \sqrt{2r} - 1 < p - 1$ (since $p > \sqrt{2r}$ implies $p \ge 3$ for $r \ge 2$, and $p - (k+1) > \sqrt{2r} - \sqrt{r/2} - 1 > 0$ for $r \ge 4$; for $r = 2, 3$ the interval $(\sqrt{2r}, r)$ is empty). Thus $k + 1 < p$, so $\lpf((k+1)p) = p$ and $\lpf(kp) = p$.

\medskip
\noindent\textbf{Case 0: $p \in (r, 2r - 2]$ and $S \in \mathcal{N}_r(p)$.}
By Theorem~\ref{thm:m1}(3), $t = 1$ and $r + L_0 - 1 = p$ (prime), so $\mathcal{D}_r(S) = \lpf(p) = p$.

\medskip
Now assume $p \in (\sqrt{2r}, r)$ (hence $r \ge 5$), $r = kp + r_1$ with $2 \le r_1 \le p - 2$, $s_1 \notin B(r,p)$, and $S = I_2(s_2) \cap P_1 \in \mathcal{G}(r, p)$. By Proposition~\ref{prop:p1}, $P_1$ is periodic modulo $p$ with exactly two disjoint cyclic arcs of length $L_{\mathrm{arc}} \ge 3$ and two disjoint gaps of lengths $g_1, g_2 \ge 1$ in every period. We analyze the number of runs $t$ of $S$.

\medskip
\noindent\textbf{Case 1: $t = 1$.}
Then $S = [a_0, b_0]$ with $2 \le a_0 \le b_0 \le r - 2$ (non-trivial).
\begin{itemize}
  \item $S$ cannot come from a middle cut ($I_2 = [1, r-1]$) or a cut with $|I_2| \ge p$: when $r_1 + s_1 < p$, any interval $[1, s_2]$ with $s_2 \ge p$ contains $[1, a]$, $[b, a+b]$, and $\{p\}$ (since $a \ge 2$ and both gaps are $\ge 1$), giving $t \ge 3$. When $r_1 + s_1 > p$, let $u = r_1 + s_1 - p \ge 2$, $v = \min(r_1, s_1)$, $w = \max(r_1, s_1)$. Then $u < s_1$ (as $r_1 < p$), so any $[1, s_2]$ with $s_2 \ge p$ contains $[u, v]$, $[w, p]$, and $\{p + u\}$ (since $s_2 = q p + s_1 \ge p + s_1 > p + u$), giving $t \ge 3$. By duality, any left cut with length $\ge p$ also gives $t \ge 3$.
  \item Thus $S$ comes from a short right cut $I_2 = [1, s_1]$ ($s_1 < p$) or a short left cut $I_2 = [L, r-1]$ ($r - L < p$).
  \item For a short right cut $I_2 = [1, s_1]$: since $a_0 \ge 2$, we cannot have $r_1 + s_1 < p$ (as $1 \in [0, a] \subseteq P_1$). Thus $r_1 + s_1 > p$, so $P_1 = [u, v] \cup [w, p]$ with $u = r_1 + s_1 - p \ge 2$. Since $t = 1$, we must have $s_1 \le v$, hence $s_1 = v \le r_1$ and $S = [u, s_1]$. Its length is $L_0 = s_1 - u + 1 = p - r_1 + 1 = (k + 1)p - r + 1$, so $r + L_0 - 1 = (k+1)p$. Since $k + 1 < p$, $\mathcal{D}_r(S) = \lpf((k+1)p) = p$.
  \item For a short left cut, mirror duality $i \mapsto r - i$ preserves $L_0$ and maps $r_1 + s_1 > p$ to $r_1 + s_1' < p$, giving again $r + L_0 - 1 = (k+1)p$ and $\mathcal{D}_r(S) = p$.
\end{itemize}

\medskip
\noindent\textbf{Case 2: $t = 2$.}
By the same argument as in Case~1, neither a middle cut nor any cut with $|I_2| \ge p$ can produce $t = 2$ (all give $t \ge 3$). Hence $S$ comes from a short right cut $I_2 = [1, s_1]$ ($s_1 < p$) or its dual short left cut.
\begin{itemize}
  \item For a short right cut $I_2 = [1, s_1]$ with $t = 2$, we must have $s_1 > r_1$ (otherwise $I_2$ meets only the first arc of $P_1$). Notice $s_1 \le p - 2 < r - 1$, so $b_1 = s_1 < r - 1$.
  \begin{itemize}
    \item If $r_1 + s_1 < p$: $P_1 \cap [1, s_1] = [1, r_1] \sqcup \{s_1\}$, so $a_0 = 1$, $b_0 = r_1 \ge 2$, $L_1 = 1$, $b_1 = s_1 < r - 1$. Then $r - b_0 = r - r_1 = kp$ with $1 \le k < p$, so $\mathcal{D}_r(S) = \lpf(kp) = p$.
    \item If $r_1 + s_1 > p$: $P_1 \cap [1, s_1] = [r_1 + s_1 - p, r_1] \sqcup \{s_1\}$, so $a_0 = r_1 + s_1 - p \ge 2$, $b_0 = r_1$, $a_1 = b_1 = s_1 < r - 1$, $L_1 = 1$. Thus $\mathcal{D}_r(S) = (a_1 - a_0) + b_0 = (s_1 - (r_1 + s_1 - p)) + r_1 = p$.
  \end{itemize}
  \item \textbf{Case 2, $t=2$, left cut:} for a short left cut, mirror duality gives $L_0 = 1$, $L_1 \ge 2$ (disjoint from $L_1 = 1, L_0 \ge 2$), and $a_0 > 1$. Either $b_1 = r - 1$ with $a_1 = r - r_1 = kp$, giving $\lpf(a_1) = p$, or $b_1 < r - 1$ with $(b_1 - b_0) + (r - a_1) = p$.
\end{itemize}

\medskip
\noindent\textbf{Case 3: $t \ge 3$.}
Every run $R_j = [a_j, b_j]$ with $1 \le j \le t - 2$ is strictly interior to $I_2(s_2)$ (i.e., neither truncated at the left endpoint of $I_2$ nor truncated at the right endpoint of $I_2$). Because $P_1$ contains exactly two disjoint cyclic arcs per period $p$, shifting an arc forward by two runs shifts it forward by one full period $p$:
\begin{itemize}
  \item If $t \ge 5$, runs $R_1$ and $R_3$ are strictly interior, so $a_3 - a_1 = p$.
  \item If $t = 4$, runs $R_1, R_2$ are strictly interior and $R_3$ has its true left endpoint $a_3$ inside $I_2$, so $a_3 - a_1 = p$.
  \item If $t = 3$, run $R_1$ is strictly interior, $R_0$ has its true right endpoint $b_0$ inside $I_2$, and $R_2$ has its true left endpoint $a_2$ inside $I_2$.
  \begin{itemize}
    \item If $a_0 > 1$, then $R_0$ is not truncated on the left by index $1$, so either $S$ comes from a middle cut or a left cut $I_2 = [L(q'), r - 1]$ ($q' \ge 1$). For $q' = 1$, we have $L(1) = (k-1)p + r_1 + s_1$: if $r_1 + s_1 < p$ then $I_2 \cap P_1$ contains at most $\{L(1)\}$ and $[kp, kp + a]$ (since $kp + b \ge kp + r_1 = r$), giving $t \le 2$; if $r_1 + s_1 > p$ then $L(1) = kp + u$ (with $u = r_1 + s_1 - p \ge 2$) and $I_2 = [kp + u, kp + r_1 - 1]$ contains at most two runs, again giving $t \le 2$. For $q' \ge 2$ with $r_1 + s_1 < p$, $I_2$ contains $\{L(q')\}$, $[(k-q'+1)p, (k-q'+1)p+a]$, $[(k-q'+1)p+b, (k-q'+1)p+a+b]$, and $[kp, kp+a]$ (since $q' \ge 2$ implies $(k-q'+1)p \le (k-1)p$), giving $t \ge 4$. Hence $t = 3$ with $a_0 > 1$ occurs only for a middle cut with $r_1 + s_1 > p$, or for a left cut with $q' = 2$ and $r_1 + s_1 > p$. In the former case, $a_0 = u \ge 2$ is the exact start of the arc $[u, v]$; in the latter case, $L(2) = (k-1)p + u$ is likewise the exact start of the arc $[u, v]$. In both cases, $R_0$ and $R_2$ start at corresponding arc endpoints one period apart, so $a_2 - a_0 = p$.
    \item If $a_0 = 1$ and $b_2 < r - 1$: $R_2$ is not truncated on the right by $r - 1$, and by the exact mirror of the preceding check, $R_2$'s right endpoint $b_2$ is the true right endpoint of its arc (for a right cut with $t = 3$, we have $q = 1$, $I_2 = [1, p + s_1]$; in $r_1 + s_1 < p$ with $s_1 \le r_1$, $R_0 = [1, s_1]$, $R_1 = [r_1, r_1 + s_1]$, $R_2 = [p, p + s_1]$, so $b_0 = s_1$ and $b_2 = p + s_1$, giving $b_2 - b_0 = p$; in $r_1 + s_1 < p$ with $s_1 > r_1$, $I_2 = [1, p + s_1]$ contains $[1, r_1], [s_1, r_1+s_1], [p, p+r_1], \{p+s_1\}$, giving $t = 4$, not $3$; in $r_1 + s_1 > p$, $a_0 = u \ge 2$, contradicting $a_0 = 1$). Thus $b_2 - b_0 = p$.
    \item If $a_0 = 1$ and $b_2 = r - 1$: then $I_2 = [1, r - 1]$ (middle cut), $k = 1$ ($r = p + r_1$), and $r_1 + s_1 < p$ (since $a_0 = 1$). If $s_1 < r_1$, then $R_2 = [p, p + s_1]$ has $b_2 = p + s_1 < r - 1$ (as $s_1 \le r_1 - 2$), contradiction. Therefore $s_1 > r_1$, so $R_0 = [1, r_1]$, $R_1 = [s_1, s_1 + r_1]$, and $R_2 = [p, p + r_1 - 1] = [p, r - 1]$, whence $a_2 = p$ (and also $r - b_0 = r - r_1 = p$).
  \end{itemize}
\end{itemize}
In every single case, $\mathcal{D}_r(S) = p$. Therefore two sets belonging to different primes cannot be equal. \qedhere
\end{proof}

\begin{remark}[Boundary check for $q' = 2$, $r_1 + s_1 > p$ in Case~3]
When $r_1 + s_1 > p$ and $I_2 = [L(2), r - 1]$, we have $L(2) = (k-1)p + u$ with $u = r_1 + s_1 - p \ge 2$, which is the exact start of the arc $[u, v]$ in $P_1$. Thus $R_0 = [(k-1)p + u, (k-1)p + v]$, $R_1 = [(k-1)p + w, kp]$, and $R_2 = [kp + u, \min(kp + v, r - 1)]$ (non-empty because $u = r_1 + s_1 - p < r_1$ as $s_1 < p$), so $a_2 - a_0 = p$ identically. Every case of Theorem~\ref{thm:decoder} is additionally checked on $r \in \{40, 60, 100, 150, 200, 300\}$ in Table~\ref{tab:decoder} with zero errors and zero ambiguities.
\end{remark}

\section{Proof of Theorem~\texorpdfstring{\ref{thm:main}}{1.1}}\label{sec:mainproof}

\begin{lemma}[Riemann-Sum Asymptotics via the Prime Number Theorem]\label{lem:pnt}
For any fixed $0 < \alpha < \beta$ and any continuous function $f : [\alpha, \beta] \to \R$,
\[
  \lim_{r \to \infty} \frac{\log r}{r^2} \sum_{\alpha r < p \le \beta r} r\, f(p/r)
  \;=\; \int_{\alpha}^{\beta} f(t)\,dt.
\]
\end{lemma}

\begin{proof}
Let $\eta > 0$. By uniform continuity of $f$ on $[\alpha, \beta]$, choose a partition $\alpha = t_0 < t_1 < \cdots < t_N = \beta$ such that $|f(t) - f(t')| \le \eta$ whenever $t, t' \in [t_{j-1}, t_j]$. For each $j$, let $m_j = \min_{[t_{j-1}, t_j]} f$ and $M_j = \max_{[t_{j-1}, t_j]} f$. Then
\[
  \sum_{j=1}^N m_j \bigl(\pi(t_j r) - \pi(t_{j-1} r)\bigr)
  \;\le\; \sum_{\alpha r < p \le \beta r} f(p/r)
  \;\le\; \sum_{j=1}^N M_j \bigl(\pi(t_j r) - \pi(t_{j-1} r)\bigr).
\]
By the Prime Number Theorem, for each fixed $j$, $\log(t_j r) = (1 + o(1)) \log r$, so
\[
  \lim_{r \to \infty} \frac{\log r}{r}\bigl(\pi(t_j r) - \pi(t_{j-1} r)\bigr) \;=\; t_j - t_{j-1}.
\]
Multiplying by $(\log r)/r$ and letting $r \to \infty$ sandwiches the $\liminf$ and $\limsup$ between $\sum_{j=1}^N m_j (t_j - t_{j-1})$ and $\sum_{j=1}^N M_j (t_j - t_{j-1})$, both of which lie within $\eta(\beta - \alpha)$ of $\int_{\alpha}^{\beta} f(t)\,dt$. Since $\eta > 0$ was arbitrary, the limit equals $\int_{\alpha}^{\beta} f(t)\,dt$.
\end{proof}

\begin{proof}[Proof of Theorem~\ref{thm:main}]
Fix any integer $K \ge 2$. For each $k \in \{1, \dots, K-1\}$, define the continuous piecewise-linear function $f_k : [\frac{1}{k+1}, \frac{1}{k}] \to \R$ by
\[
  f_k(t) \;:=\; (2k + 1) t - 2 \min\bigl(1 - kt,\; (k+1)t - 1\bigr).
\]
Note that for any prime $p \in (\frac{r}{k+1}, \frac{r}{k})$, we have $r = kp + r_1$ with $r_1/r = 1 - kt$ and $(p - r_1)/r = (k+1)t - 1$ (where $t = p/r$), so
\[
  r\, f_k(p/r) \;=\; (2k + 1) p - 2 \min(r_1, p - r_1).
\]
We evaluate $\int_{1/(k+1)}^{1/k} f_k(t)\,dt$ explicitly:
\begin{enumerate}
  \item First term:
  \[
    \int_{1/(k+1)}^{1/k} (2k + 1) t \, dt
    \;=\; \frac{2k + 1}{2}\left(\frac{1}{k^2} - \frac{1}{(k+1)^2}\right)
    \;=\; \frac{1}{2}\left(\frac{2k+1}{k^2} - \frac{2k-1}{(k+1)^2} - \frac{2}{(k+1)^2}\right).
  \]
  Summing from $k = 1$ to $K - 1$ telescopes to
  \[
    I_{\mathrm{raw}}(K) \;:=\; \frac{1}{2}\left(3 - \frac{2K-1}{K^2} + 2 \sum_{j=2}^{K} \frac{1}{j^2}\right)
    \;\xrightarrow{K \to \infty}\; \frac{1}{2}\left(3 + 2\Bigl(\frac{\pi^2}{6} - 1\Bigr)\right)
    \;=\; \frac{1}{2} + \frac{\pi^2}{6}.
  \]
  (Notice the numerator identity $(2k+1)((k+1)^2 - k^2) = (2k+1)^2$ is formalized in Lean as \texttt{raw\_band\_numerator}.)
  \item Second term: the piecewise-linear function $\min(1 - kt, (k+1)t - 1)$ vanishes at $t = \frac{1}{k+1}$ and $t = \frac{1}{k}$ and peaks at $t = \frac{2}{2k+1}$ with value $\frac{1}{2k+1}$. Hence $2\min(1-kt, (k+1)t-1)$ encloses a triangle of base $\frac{1}{k} - \frac{1}{k+1} = \frac{1}{k(k+1)}$ and height $\frac{2}{2k+1}$, so its integral is
  \[
    \int_{1/(k+1)}^{1/k} 2\min\bigl(1 - kt,\; (k+1)t - 1\bigr)\,dt
    \;=\; \frac{1}{k(k+1)(2k+1)}.
  \]
  By partial fractions (formalized in Lean as \texttt{loss\_partial\_fraction\_num}),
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

Now assume $r \ge 2 K^2$ so that every prime $p > r / K$ satisfies $p > \sqrt{2r}$. Observe that the number of primes $p \in (r/K, r)$ with $r_1 = r \bmod p \in \{0, 1, p-1\}$ is at most $3 \log_2(r+1)$ (since $p$ must divide $r - 1$, $r$, or $r + 1$), and by Lemma~\ref{lem:typeab} each such prime contributes at most $3r - 4$ vectors, for a total of $O(r \log r) = o(r^2/\log r)$. Similarly, the $18(2k+1)$ error term in Theorem~\ref{thm:m2} summed over all $p \in (r/K, r)$ is at most $18(2K-1)\pi(r) = O_K(r/\log r) = o(r^2/\log r)$, the trivial sets $\mathcal{T}_r$ contribute $2r - 2 = o(r^2/\log r)$, and $p = r$ contributes at most $r = o(r^2/\log r)$.

\emph{Lower bound.} By Theorem~\ref{thm:decoder}, the sets $\mathcal{N}_r(p)$ ($r < p \le 2r - 2$) and $\mathcal{G}(r, p)$ ($r/K < p < r$, $2 \le r_1 \le p - 2$) are pairwise disjoint. Using Theorems~\ref{thm:m1}(3) and~\ref{thm:m2}(2), together with Lemma~\ref{lem:pnt} applied to $f_0(t) = 2 - t$ on $[1, 2]$ (giving integral $\frac{1}{2}$) and to each $f_k$ on $[\frac{1}{k+1}, \frac{1}{k}]$ ($1 \le k \le K-1$), we obtain
\[
  \liminf_{r \to \infty} \frac{n_r \log r}{r^2} \;\ge\; S_K.
\]

\emph{Upper bound.} Covering all primes by $p > 2r - 2$ (contributing only $\mathcal{T}_r$), $r < p \le 2r - 2$, $r/K < p < r$, and $p \le r/K$, and applying Theorems~\ref{thm:m1}(3), \ref{thm:m2}(1), Corollary~\ref{cor:small-primes}, and Lemma~\ref{lem:pnt}, we obtain
\[
  \limsup_{r \to \infty} \frac{n_r \log r}{r^2} \;\le\; S_K + \frac{2}{K} + \frac{1}{2K^2}.
\]

Letting $K \to \infty$ gives $\lim_{r \to \infty} \frac{n_r \log r}{r^2} = C = \frac{\pi^2}{6} + 4 \ln 2 - 2$, completing the proof.
\end{proof}

\section{Exact Finite Data, Correction of \texorpdfstring{$n_6$}{n6}, and Verification}\label{sec:data}

Table~\ref{tab:small-nr} compares our exact counts $n_r$ for $1 \le r \le 12$ against Table~1 of Glasby, Praeger, and Xia~\cite[arXiv:1401.2748v3]{GPX2016}. Every entry agrees except $r = 6$, where the true count is $n_6 = 27$ rather than $24$. All 27 witnesses for $r = 6$ (Table~\ref{tab:r6-witnesses}) were verified in three independent ways: (i) via direct computation of the Jordan canonical form of $J_6 \otimes J_s$ over $\F_p$ by exact row reduction of $(J_6 \otimes J_s - I)^k$ in \texttt{scripts/verify\_zero\_float.py} (zero mismatches across all $1 \le r \le 6$); (ii) via the exact determinant $\det A_i(r,s) \bmod p$; and (iii) inside the Lean~4.36.0 kernel via \texttt{n6\_eq\_27} and \texttt{r6\_witnesses\_27\_distinct\_masks} (using the level-$k$ definition \texttt{zMaskAt}). The three vectors missing from $24$ lie in the $m = 2$, $p = 5$ band ($p^2 = 25$), which contributes 12 vectors unique to $m = 2$ at $r = 6$.

\begin{table}[htbp]
\centering
\caption{Exact values of $n_r$ for $1 \le r \le 12$, compared with Table~1 of arXiv:1401.2748v3, with band cardinalities ($m \ge 3$, $m = 2$, $m = 1$; bands may overlap on trivial and small-$r$ vectors). Verified by \texttt{scripts/verify\_zero\_float.py}; $n_1,\dots,n_6$ also checked in Lean~4.36.0 via \texttt{zMaskAt}.}\label{tab:small-nr}
\begin{tabular}{rrrrrr}
\toprule
$r$ & Exact $n_r$ & Table~1 (v3) & $|B_{m \ge 3}|$ & $|B_{m = 2}|$ & $|B_{m = 1}|$ \\
\midrule
""" + tab1_body + r"""
\bottomrule
\end{tabular}
\end{table}

Table~\ref{tab:ext-nr} reports the exact values of $n_r$ for $15 \le r \le 500$ together with the band decomposition and the PNT-corrected integral $C_{\mathrm{eff}}(r) := \frac{\log r}{r^2} \int_{\sqrt{r}}^{2r} \frac{r f(t/r)}{\log t}\,dt$ (50-digit \texttt{mpmath}, supplementary numerical check). Because $\log(r/k) = \log r - \log k$ differs from $\log r$ by an $O(1/\log r)$ relative term, $C_{\mathrm{eff}}(r)$ approaches $C \approx 2.4175$ slowly from above: supplementary 50-digit evaluations give $C_{\mathrm{eff}}(10^3) \approx 2.6473$, $C_{\mathrm{eff}}(10^4) \approx 2.6289$, $C_{\mathrm{eff}}(10^5) \approx 2.5955$, and $C_{\mathrm{eff}}(10^6) \approx 2.5662$. Figures~\ref{fig:conv}, \ref{fig:bands}, and~\ref{fig:density} visualize these exact data.

\begin{table}[htbp]
\centering
\caption{Exact values of $n_r$ and band decomposition for $15 \le r \le 500$ (from \texttt{certs/manifest.json}), alongside normalized counts $n_r \log r / r^2$ and PNT-corrected $C_{\mathrm{eff}}(r)$ (supplementary \texttt{mpmath} check).}\label{tab:ext-nr}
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
\caption{Exact normalized count $n_r \log r / r^2$ compared with the PNT-corrected integral $C_{\mathrm{eff}}(r)$ and the limiting constant $C = \pi^2/6 + 4\ln 2 - 2 \approx 2.4175$.}\label{fig:conv}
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

Table~\ref{tab:decoder} summarizes the exact verification of the decoder~\eqref{eq:decoder} across $r \in \{40, 60, 100, 150, 200, 300\}$: every single good non-trivial vector is decoded to its exact generating prime $p$ with zero errors, and the non-trivial overlap between the $m = 1$ and $m = 2$ bands is identically zero in every case.

\begin{table}[htbp]
\centering
\caption{Exact zero-error verification of the prime decoder $\mathcal{D}_r$ in~\eqref{eq:decoder} and non-trivial $m = 1$ vs.\ $m = 2$ overlap (from \texttt{certs/manifest.json}).}\label{tab:decoder}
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
\caption{Complete list of all 27 distinct deviation vectors for $r = 6$ (correcting $n_6 = 24$ in Table~1 of arXiv:1401.2748v3). Every entry is certified both by direct Jordan canonical form of $J_6 \otimes J_{s}$ over $\F_p$ and in Lean~4.36.0 via \texttt{zMaskAt}. Here the $i$-th character of $z$ is \texttt{1} iff $p \nmid \delta_i(6,s)$.}\label{tab:r6-witnesses}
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

We have completely resolved the open problem of Glasby, Praeger, and Xia~\cite{GPX2016} on the asymptotic growth of the number $n_r$ of distinct Jordan deviation vectors $\eps(r,s,p)$ as $s \ge r$ and the prime $p$ vary, proving
\[
  \lim_{r \to \infty} \frac{n_r \log r}{r^2}
  \;=\; \frac{\pi^2}{6} + 4 \ln 2 - 2.
\]
Consequently, $n_r / 2^{r-1} \to 0$ exponentially fast, and $n_r$ grows strictly slower than $r^2$. The exact level-$k$ cyclic-interval characterization (Theorem~\ref{thm:level}) also explains the finite-range structure cleanly and certifies the correction $n_6 = 27$ to Table~1 of arXiv:1401.2748v3.

\section*{Acknowledgments}
This work was produced by Lluis Eriksson with AI research and formalization assistance from Google Antigravity.

\appendix
\sloppy

\section{Self-Contained Verification Summary for Read-Only Referees}\label{app:referee}

This appendix records the exact verification layers, theorem inventory, and reproduction commands so that a read-only referee can audit every claim directly.

\subsection{Layer Summary}

\begin{itemize}
  \item \textbf{Layer 1 (Exact zero-float, \texttt{scripts/verify\_zero\_float.py}):} Pure \texttt{int}/\texttt{Fraction} arithmetic, AST audit $(0,0,0)$. Outputs \texttt{certs/manifest.json} with: $\det(A_i)$ vs.\ product formula ($168$ checks, $2 \le r \le 8$, $r \le s \le r+5$); level-$k$ vs.\ superfactorial $p$-adic valuation ($6322$ checks, $1 \le r \le 20$); bijection $z \leftrightarrow \eps$ ($6322$ checks); $P_1$ two-arc formula, symmetry, and duality ($2268$ checks, primes $p \le 29$); direct $\F_p$ Jordan canonical form of $J_r \otimes J_s$ ($1 \le r \le 6$, $n_6 = 27$ with 27 distinct witnesses); exact $n_r$ for $1 \le r \le 12$ and $r \in \{15, 20, \dots, 500\}$; Type~A/B bound ($283$ checks, $2 \le r \le 40$); decoder zero-error check ($r \in \{40, 60, 100, 150, 200, 300\}$); exact \texttt{Fraction} partial-sum identities ($1 \le N \le 20$); and short-cut injectivity ($3876$ checks, $10 \le r \le 200$).
  \item \textbf{Layer 2 (Supplementary 50-digit \texttt{mpmath}, \texttt{scripts/hp\_check.py}):} Evaluates $C$, $C_{\mathrm{m2,raw}}$, $C_{\mathrm{loss}}$, partial sums, and $C_{\mathrm{eff}}(r)$ to 50 digits (\texttt{certs/hp\_manifest.json}). Clearly labeled as supplementary numerical verification only.
  \item \textbf{Layer 3 (\texttt{pytest} and LaTeX parity):} \texttt{pytest -v -W error tests/test\_all.py} (6/6 passing) and \texttt{python scripts/check\_tex\_parity.py} (parses all table cells of Tables~\ref{tab:small-nr} to~\ref{tab:r6-witnesses} and checks exact parity with the JSON certificates).
  \item \textbf{Layer 4 (Pure-\texttt{Init} Lean~4.36.0, \texttt{lean/JordanAsymptotics.lean}):} Built with \texttt{warningAsError = true}, zero Mathlib dependencies, checked by \texttt{lean/AuditAxioms.lean} and \texttt{lake env leanchecker --fresh JordanAsymptotics}. Every theorem listed below uses only axioms contained in $\{\mathrm{propext}, \mathrm{Quot.sound}\}$ (no \texttt{Classical.choice}, no \texttt{sorryAx}, no \texttt{Lean.ofReduceBool}).
  \item \textbf{Integrity:} \texttt{SHA256SUMS} uses LF line endings (\texttt{.gitattributes}: \texttt{* text=auto eol=lf}) and is verified via \texttt{sha256sum -c SHA256SUMS}.
\end{itemize}

\subsection{Lean~4.36.0 Theorem Inventory (25 Theorems, Standard Constructive Axioms)}

\begin{enumerate}
  \item \textbf{Bijection $z \leftrightarrow \eps$ (general $r$):} \texttt{prevOne\_lt\_of\_pos}, \texttt{distPrev\_pos}, \texttt{epsAt\_of\_false}, \texttt{epsAt\_of\_true}, \texttt{epsAt\_gt\_iff\_true}, \texttt{z\_eq\_of\_eps\_eq}.
  \item \textbf{Level-$k$ set $P_k$ and two-arc formula (general $M, p, r_0, s_0, i_0$):} \texttt{inAllowedSet\_iff\_twoArc}, \texttt{inAllowedSet\_symm}, \texttt{inAllowedSet\_duality}.
  \item \textbf{Cyclic-interval pigeonhole bound (general $M, a, b, \mathrm{target}$):} \texttt{cyclic\_pigeonhole}.
  \item \textbf{Periodicity reduction (general $p, m, k \le m$):} \texttt{mod\_pow\_eq\_of\_le}, \texttt{allowed\_level\_periodic}.
  \item \textbf{Short-cut injectivity, $m=1$ recovery, and Type~A/B bound:} \texttt{coprime\_of\_distinct\_primes}, \texttt{shortcut\_mul\_distinct}, \texttt{quotient\_bound\_mid\_primes}, \texttt{m1\_recovers\_prime}, \texttt{type\_ab\_bound}.
  \item \textbf{Algebraic series identities:} \texttt{loss\_partial\_fraction\_num}, \texttt{raw\_band\_numerator}, \texttt{k1\_constant\_cross\_mul} (no axioms).
  \item \textbf{Finite kernel certificates:} \texttt{r6\_witnesses\_count} (no axioms), \texttt{r6\_witnesses\_all\_ge6} (no axioms), \texttt{r6\_witnesses\_27\_distinct\_masks}, \texttt{n6\_eq\_27}, \texttt{n1\_to\_n5\_exact}.
\end{enumerate}

\noindent\textbf{Explicit non-formalized scope:} Lean does not formalize the Prime Number Theorem, Abel summation (Lemma~\ref{lem:pnt}), the direct $\F_p$ matrix rank definition of $J_r \otimes J_s$, the determinant identity~\eqref{eq:delta-prod}, or the full run-counting case analysis of Theorems~\ref{thm:m2} and~\ref{thm:decoder}. Those are proved analytically in Sections~\ref{sec:level} to~\ref{sec:mainproof} and verified on finite ranges by Layer~1.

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
