"""Generate 3 crisp 300-DPI JSON-driven figures for paper/main.tex."""
from __future__ import annotations

import json
import math
import pathlib

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np


def main() -> None:
    root = pathlib.Path(__file__).resolve().parent.parent
    m_path = root / "certs" / "manifest.json"
    hp_path = root / "certs" / "hp_manifest.json"
    fig_dir = root / "paper" / "figures"
    fig_dir.mkdir(parents=True, exist_ok=True)

    manifest = json.loads(m_path.read_text())
    hp = json.loads(hp_path.read_text())
    C_val = float(hp["C_exact_50dps"])

    plt.rcParams.update({
        "font.family": "serif",
        "font.size": 10,
        "axes.titlesize": 11,
        "axes.labelsize": 10,
        "axes.grid": True,
        "grid.alpha": 0.25,
    })

    # Figure 1: Convergence of n_r * log(r) / r^2 vs C and PNT-corrected C_eff(r)
    rows = hp["finite_r_comparison"]
    rs = np.array([row["r"] for row in rows], dtype=float)
    norm_nr = np.array([float(row["norm_nr"]) for row in rows])
    c_eff = np.array([float(row["c_eff_pnt"]) for row in rows])

    fig, ax = plt.subplots(figsize=(6.8, 3.9))
    ax.plot(rs, norm_nr, "o-", color="#1a4b84", lw=1.8, ms=4.5, label=r"Exact $n_r \log r / r^2$")
    ax.plot(rs, c_eff, "s--", color="#c04a1e", lw=1.5, ms=4.0, label=r"PNT-corrected $C_{\mathrm{eff}}(r)$")
    ax.axhline(C_val, color="#222222", ls=":", lw=1.6, label=rf"$C = \pi^2/6 + 4\ln 2 - 2 \approx {C_val:.4f}$")
    ax.set_xscale("log")
    ax.set_xlabel(r"$r$ (log scale)")
    ax.set_ylabel(r"Normalized count")
    ax.set_title(r"Normalized Jordan deviation vector count $n_r \log r / r^2$")
    ax.set_ylim(1.5, 3.0)
    ax.legend(loc="lower right", frameon=True)
    fig.tight_layout()
    fig.savefig(fig_dir / "fig1_nr_convergence.png", dpi=300)
    plt.close(fig)

    # Figure 2: Band decomposition (m >= 3, m = 2, m = 1) normalized by r^2 / log r
    ext_rows = [row for row in rows if row["r"] >= 15]
    rs2 = np.array([row["r"] for row in ext_rows], dtype=float)
    b3 = np.array([float(row["m_ge_3_norm"]) for row in ext_rows])
    b2 = np.array([float(row["m_eq_2_norm"]) for row in ext_rows])
    b1 = np.array([float(row["m_eq_1_norm"]) for row in ext_rows])

    fig, ax = plt.subplots(figsize=(6.8, 3.9))
    ax.plot(rs2, b2, "o-", color="#1a4b84", lw=1.8, ms=4.2, label=r"$m = 2$ ($\sqrt{r} < p < r$)")
    ax.plot(rs2, b1, "s-", color="#2c7a4b", lw=1.6, ms=4.0, label=r"$m = 1$ ($p \geq r$)")
    ax.plot(rs2, b3, "^-", color="#b85a1c", lw=1.6, ms=4.2, label=r"$m \geq 3$ ($p \leq \sqrt{r}$)")
    ax.axhline(float(hp["C_m2_raw_50dps"]) - float(hp["C_loss_50dps"]), color="#1a4b84", ls=":", lw=1.2, alpha=0.8)
    ax.axhline(0.5, color="#2c7a4b", ls=":", lw=1.2, alpha=0.8)
    ax.axhline(0.0, color="#b85a1c", ls=":", lw=1.0, alpha=0.6)
    ax.set_xscale("log")
    ax.set_xlabel(r"$r$ (log scale)")
    ax.set_ylabel(r"Band size $\times (\log r / r^2)$")
    ax.set_title(r"Prime-exponent band decomposition of $n_r$")
    ax.set_ylim(-0.08, 2.35)
    ax.legend(loc="center right", frameon=True)
    fig.tight_layout()
    fig.savefig(fig_dir / "fig2_band_decomposition.png", dpi=300)
    plt.close(fig)

    # Figure 3: Exact asymptotic density profile f(t) = n_p / r as a function of t = p/r in (0, 2)
    ts = np.linspace(0.12, 1.999, 1200)
    f_raw = np.zeros_like(ts)
    f_net = np.zeros_like(ts)
    for idx, t in enumerate(ts):
        if t >= 1.0:
            f_raw[idx] = 2.0 - t
            f_net[idx] = 2.0 - t
        else:
            k = int(math.floor(1.0 / t))
            r1 = 1.0 - k * t
            f_raw[idx] = (2 * k + 1) * t
            f_net[idx] = (2 * k + 1) * t - 2.0 * min(r1, t - r1)

    fig, ax = plt.subplots(figsize=(6.8, 3.9))
    ax.plot(ts, f_raw, "--", color="#7a8b99", lw=1.4, label=r"Raw density $f_{\mathrm{raw}}(t)$")
    ax.plot(ts, f_net, "-", color="#1a4b84", lw=2.0, label=r"Net non-prefix/suffix density $f(t)$")
    ax.fill_between(ts, f_net, f_raw, color="#c04a1e", alpha=0.20, label=r"Prefix/suffix loss $2\min(1-kt,(k+1)t-1)$")
    ax.axvline(1.0, color="#333333", ls=":", lw=1.1)
    ax.set_xlabel(r"$t = p / r$")
    ax.set_ylabel(r"Contribution per prime (units of $r$)")
    ax.set_title(r"Exact limiting density profile $\int_0^2 f(t)\,dt = \pi^2/6 + 4\ln 2 - 2$")
    ax.set_xlim(0.12, 2.0)
    ax.set_ylim(0.0, 2.15)
    ax.legend(loc="upper right", frameon=True)
    fig.tight_layout()
    fig.savefig(fig_dir / "fig3_p1_two_arc.png", dpi=300)
    plt.close(fig)

    print("GENERATED 3 figures in paper/figures/")


if __name__ == "__main__":
    main()
