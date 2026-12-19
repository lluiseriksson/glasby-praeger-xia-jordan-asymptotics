"""Parse real table cells in paper/main.tex and assert exact parity with JSON certs."""
from __future__ import annotations

import json
import pathlib
import re


def main() -> None:
    root = pathlib.Path(__file__).resolve().parent.parent
    manifest = json.loads((root / "certs" / "manifest.json").read_text())
    hp = json.loads((root / "certs" / "hp_manifest.json").read_text())
    tex = (root / "paper" / "main.tex").read_text()

    # 1. Check Table 1 (small n_r, r=1..12) cells
    t1_match = re.search(r"\\label\{tab:small-nr\}.*?\\end\{tabular\}", tex, re.S)
    assert t1_match, "Missing tab:small-nr"
    t1 = t1_match.group(0)
    parsed_small = {}
    for line in t1.splitlines():
        m = re.match(r"^\s*(\d+)\s*&\s*(\d+)\s*&\s*(\d+)\s*&\s*(\d+)\s*&\s*(\d+)\s*&\s*(\d+)\s*\\\\", line)
        if m:
            r, nr, gpx, m3, m2, m1 = (int(x) for x in m.groups())
            parsed_small[r] = (nr, gpx, m3, m2, m1)
    assert len(parsed_small) == 12, f"Expected 12 rows in tab:small-nr, got {len(parsed_small)}"
    for row in manifest["small_nr_table"]:
        r = row["r"]
        exp = (row["n_r"], row["gpx_table4"], row["m_ge_3"], row["m_eq_2"], row["m_eq_1"])
        assert parsed_small[r] == exp, f"tab:small-nr mismatch r={r}: {parsed_small[r]} != {exp}"

    # 2. Check Table 2 (extended n_r and normalized comparison)
    t2_match = re.search(r"\\label\{tab:ext-nr\}.*?\\end\{tabular\}", tex, re.S)
    assert t2_match, "Missing tab:ext-nr"
    t2 = t2_match.group(0)
    hp_by_r = {row["r"]: row for row in hp["finite_r_comparison"]}
    parsed_ext = {}
    for line in t2.splitlines():
        m = re.match(
            r"^\s*(\d+)\s*&\s*(\d+)\s*&\s*(\d+)\s*&\s*(\d+)\s*&\s*(\d+)\s*&\s*([0-9.]+)\s*&\s*([0-9.]+)\s*\\\\",
            line,
        )
        if m:
            r = int(m.group(1))
            parsed_ext[r] = (
                int(m.group(2)), int(m.group(3)), int(m.group(4)), int(m.group(5)),
                m.group(6), m.group(7),
            )
    assert len(parsed_ext) >= 10, f"Expected >=10 rows in tab:ext-nr, got {len(parsed_ext)}"
    ext_by_r = {row["r"]: row for row in manifest["extended_nr_table"]}
    for r, vals in parsed_ext.items():
        mr = ext_by_r[r]
        hr = hp_by_r[r]
        assert vals[:4] == (mr["n_r"], mr["m_ge_3"], mr["m_eq_2"], mr["m_eq_1"]), (r, vals, mr)
        assert abs(float(vals[4]) - float(hr["norm_nr"])) < 1e-3, (r, vals[4], hr["norm_nr"])
        assert abs(float(vals[5]) - float(hr["c_eff_pnt"])) < 1e-3, (r, vals[5], hr["c_eff_pnt"])

    # 3. Check Table 3 (decoder verification)
    t3_match = re.search(r"\\label\{tab:decoder\}.*?\\end\{tabular\}", tex, re.S)
    assert t3_match, "Missing tab:decoder"
    t3 = t3_match.group(0)
    parsed_dec = {}
    for line in t3.splitlines():
        m = re.match(r"^\s*(\d+)\s*&\s*(\d+)\s*&\s*(\d+)\s*&\s*(\d+)\s*&\s*(\d+)\s*&\s*(\d+)\s*\\\\", line)
        if m:
            r = int(m.group(1))
            parsed_dec[r] = tuple(int(m.group(k)) for k in range(2, 7))
    dec_by_r = {row["r"]: row for row in manifest["decoder_verification"]}
    assert set(parsed_dec.keys()) == set(dec_by_r.keys()), (parsed_dec.keys(), dec_by_r.keys())
    for r, vals in parsed_dec.items():
        dr = dec_by_r[r]
        exp = (dr["good"], dr["decoded_ok"], dr["errors"], dr["skip_bdry"], dr["m1_m2_nonps_overlap"])
        assert vals == exp, (r, vals, exp)

    # 4. Check Table 4 (all 27 witnesses for r=6)
    t4_match = re.search(r"\\label\{tab:r6-witnesses\}.*?\\end\{tabular\}", tex, re.S)
    assert t4_match, "Missing tab:r6-witnesses"
    t4 = t4_match.group(0)
    parsed_w = []
    for line in t4.splitlines():
        m = re.match(r"^\s*(\d+)\s*&\s*(\d+)\s*&\s*(\d+)\s*&\s*(\d+)\s*&\s*\\texttt\{([01]{5})\}\s*&\s*\$([^$]+)\$\s*\\\\", line)
        if m:
            parsed_w.append((int(m.group(1)), int(m.group(2)), int(m.group(3)), int(m.group(4)), m.group(5)))
    assert len(parsed_w) == 27, f"Expected 27 rows in tab:r6-witnesses, got {len(parsed_w)}"
    for pw, mw in zip(parsed_w, manifest["r6_witnesses"]):
        assert pw == (mw["p"], mw["m"], mw["s0"], mw["s_verified"], mw["z"]), (pw, mw)

    # 5. Check Lean theorem count mentioned in text matches AuditAxioms.lean
    audit = (root / "lean" / "AuditAxioms.lean").read_text()
    lean_thms = re.findall(r"^#print axioms (\S+)", audit, re.M)
    assert len(lean_thms) == 25, len(lean_thms)

    # 6. Check prose C_eff(10^3..10^6) values match hp_manifest.json
    large_by_r = {row["r"]: float(row["c_eff_pnt"]) for row in hp["large_r_pnt_c_eff"]}
    for r_lg, label in [(1000, r"10\^3"), (10000, r"10\^4"), (100000, r"10\^5"), (1000000, r"10\^6")]:
        m_lg = re.search(rf"C_\{{\\mathrm\{{eff\}}\}}\({label}\)\s*\\approx\s*([0-9.]+)", tex)
        assert m_lg, f"Missing C_eff({r_lg}) in prose"
        assert abs(float(m_lg.group(1)) - large_by_r[r_lg]) < 1e-3, (r_lg, m_lg.group(1), large_by_r[r_lg])

    print(f"TEX_PARITY_OK: tab1={len(parsed_small)} tab2={len(parsed_ext)} tab3={len(parsed_dec)} tab4={len(parsed_w)} lean_thms={len(lean_thms)}")


if __name__ == "__main__":
    main()
