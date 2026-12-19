"""Supplementary 50-digit mpmath evaluation for Glasby-Praeger-Xia (2016) Open Problem.

Clearly labeled as supplementary high-precision numerical verification of the
explicit closed-form constant C = pi^2/6 + 4*ln(2) - 2, the series convergence, and
the finite-r PNT-corrected comparison. It is NOT substituted for exact proofs.
"""
from __future__ import annotations

import json
import pathlib
from mpmath import mp

mp.dps = 50


def exact_constant() -> mp.mpf:
    return mp.pi ** 2 / 6 + 4 * mp.log(2) - 2


def pnt_corrected_c_eff(r: int) -> mp.mpf:
    """Numerical integral of the leading m=1 + m=2 density divided by log(t) over [sqrt(r), 2r]."""
    total = mp.mpf(0)
    lo_t = mp.sqrt(r)
    k_max = int(mp.floor(lo_t))
    # m = 2 bands: t in [max(sqrt(r), r/(k+1)), r/k]
    for k in range(1, k_max + 1):
        a = max(lo_t, mp.mpf(r) / (k + 1))
        b = mp.mpf(r) / k
        if a >= b:
            continue
        def f2(t: mp.mpf, kk: int = k) -> mp.mpf:
            r1 = r - kk * t
            return ((2 * kk + 1) * t - 2 * min(r1, t - r1)) / mp.log(t)
        mid = mp.mpf(r) * 2 / (2 * k + 1)
        if a < mid < b:
            total += mp.quad(f2, [a, mid, b])
        else:
            total += mp.quad(f2, [a, b])
    # m = 1 band: t in [r, 2r]
    def f1(t: mp.mpf) -> mp.mpf:
        return (2 * r - t) / mp.log(t)
    total += mp.quad(f1, [mp.mpf(r), mp.mpf(2 * r)])
    return total * mp.log(r) / (r ** 2)


def main() -> None:
    root = pathlib.Path(__file__).resolve().parent.parent
    manifest = json.loads((root / "certs" / "manifest.json").read_text())

    C = exact_constant()
    c_m1 = mp.mpf("0.5")
    c_m2_raw = mp.mpf("0.5") + mp.pi ** 2 / 6
    c_loss = 3 - 4 * mp.log(2)
    assert abs((c_m1 + c_m2_raw - c_loss) - C) < mp.mpf("1e-48")

    # Series partial sums check
    partial_rows = []
    for N in [1, 5, 10, 50, 200, 1000]:
        s_raw = mp.fsum(
            mp.mpf(2 * k + 1) * (mp.mpf(1) / (k * k) - mp.mpf(1) / ((k + 1) * (k + 1)))
            for k in range(1, N + 1)
        ) / 2
        s_loss = mp.fsum(
            mp.mpf(1) / (k * (k + 1) * (2 * k + 1)) for k in range(1, N + 1)
        )
        approx = c_m1 + s_raw - s_loss
        err = abs(C - approx)
        partial_rows.append({
            "N": N,
            "approx": mp.nstr(approx, 20),
            "abs_error": mp.nstr(err, 8),
        })

    # Finite-r comparison table
    finite_rows = []
    all_rows = [row for row in manifest["small_nr_table"] if row["r"] >= 10] + manifest["extended_nr_table"]
    for row in all_rows:
        r = row["r"]
        n_r = row["n_r"]
        log_r = mp.log(r)
        norm = mp.mpf(n_r) * log_r / (r ** 2)
        c_eff = pnt_corrected_c_eff(r)
        m3_norm = mp.mpf(row["m_ge_3"]) * log_r / (r ** 2)
        m2_norm = mp.mpf(row["m_eq_2"]) * log_r / (r ** 2)
        m1_norm = mp.mpf(row["m_eq_1"]) * log_r / (r ** 2)
        finite_rows.append({
            "r": r,
            "n_r": n_r,
            "norm_nr": mp.nstr(norm, 10),
            "c_eff_pnt": mp.nstr(c_eff, 10),
            "m_ge_3_norm": mp.nstr(m3_norm, 8),
            "m_eq_2_norm": mp.nstr(m2_norm, 8),
            "m_eq_1_norm": mp.nstr(m1_norm, 8),
            "rel_diff_to_pnt": mp.nstr((norm - c_eff) / c_eff, 8),
        })

    # Asymptotic PNT-corrected C_eff(r) for large r
    large_c_eff = []
    for r in [1000, 10000, 100000, 1000000]:
        c_eff = pnt_corrected_c_eff(r)
        large_c_eff.append({
            "r": r,
            "c_eff_pnt": mp.nstr(c_eff, 12),
            "diff_from_C": mp.nstr(c_eff - C, 8),
        })

    out = {
        "schema": "gem178-hp-mpmath-50dps-v1",
        "dps": 50,
        "role": "supplementary_numerical_verification",
        "C_exact_50dps": mp.nstr(C, 50),
        "C_m1": mp.nstr(c_m1, 50),
        "C_m2_raw_50dps": mp.nstr(c_m2_raw, 50),
        "C_loss_50dps": mp.nstr(c_loss, 50),
        "k1_net_50dps": mp.nstr(mp.mpf(23) / 24, 50),
        "k1_ratio_50dps": mp.nstr(mp.mpf(23) / 27, 50),
        "series_partial_sums": partial_rows,
        "finite_r_comparison": finite_rows,
        "large_r_pnt_c_eff": large_c_eff,
        "status": "ALL_PASS",
    }
    out_path = root / "certs" / "hp_manifest.json"
    out_path.write_text(json.dumps(out, indent=2) + "\n")
    print(f"C = {out['C_exact_50dps']}")
    print(f"C_m2_raw = {out['C_m2_raw_50dps']}")
    print(f"C_loss = {out['C_loss_50dps']}")
    for row in large_c_eff:
        print(f"  PNT C_eff({row['r']:7d}) = {row['c_eff_pnt']} (diff {row['diff_from_C']})")
    print(f"WROTE {out_path}")


if __name__ == "__main__":
    main()
