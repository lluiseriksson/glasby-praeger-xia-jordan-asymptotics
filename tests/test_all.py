"""pytest test suite for Glasby-Praeger-Xia (2016) Open Problem resolution."""
from __future__ import annotations

import ast
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import verify_zero_float as vzf


def test_zero_float_ast_audit() -> None:
    """Ensure verify_zero_float.py contains zero float/complex literals or calls."""
    src = (ROOT / "scripts" / "verify_zero_float.py").read_text()
    tree = ast.parse(src)
    float_consts = 0
    float_calls = 0
    float_imports = 0
    bad_names = {"float", "complex"}
    bad_attrs = {"exp", "log", "log10", "log2", "sqrt", "sin", "cos", "pi", "e"}
    for node in ast.walk(tree):
        if isinstance(node, ast.Constant) and isinstance(node.value, (float, complex)):
            float_consts += 1
        elif isinstance(node, ast.Call):
            if isinstance(node.func, ast.Name) and node.func.id in bad_names:
                float_calls += 1
            elif isinstance(node.func, ast.Attribute) and node.func.attr in bad_attrs:
                float_calls += 1
        elif isinstance(node, ast.Attribute) and node.attr in {"pi", "e"}:
            float_imports += 1
    assert (float_consts, float_calls, float_imports) == (0, 0, 0), (
        float_consts, float_calls, float_imports
    )


def test_manifest_status_and_r6_erratum() -> None:
    manifest = json.loads((ROOT / "certs" / "manifest.json").read_text())
    assert manifest["status"] == "ALL_PASS"
    assert manifest["r6_witness_count"] == 27
    assert manifest["jcf_verified_r_counts"]["6"] == 27
    # Confirm every witness in r6_witnesses produces a distinct 5-bit mask
    masks = set()
    for w in manifest["r6_witnesses"]:
        assert w["s_verified"] >= 6
        m = vzf.z_by_levels(6, w["s_verified"], w["p"])
        masks.add(m)
    assert len(masks) == 27
    # Confirm r=1..5 and r=7..12 match GPX Table 4 (p. 15 of arXiv:1401.2748v3) exactly
    for row in manifest["small_nr_table"]:
        if row["r"] == 6:
            assert row["n_r"] == 27
            assert row["gpx_table4"] == 24
        else:
            assert row["n_r"] == row["gpx_table4"], row
    # Confirm corrected exact band counts and extended totals flagged in independent audit
    small_by_r = {row["r"]: row for row in manifest["small_nr_table"]}
    assert small_by_r[5]["m_eq_1"] == 10
    assert small_by_r[8]["m_eq_1"] == 16
    assert small_by_r[11]["m_eq_1"] == 36
    ext_by_r = {row["r"]: row for row in manifest["extended_nr_table"]}
    assert ext_by_r[60]["n_r"] == 2261 and ext_by_r[60]["m_eq_1"] == 486
    assert ext_by_r[150]["n_r"] == 12100 and ext_by_r[150]["m_eq_1"] == 2318
    assert ext_by_r[200]["n_r"] == 20435 and ext_by_r[200]["m_eq_1"] == 3442
    assert ext_by_r[400]["n_r"] == 72495 and ext_by_r[400]["m_eq_1"] == 13224
    assert ext_by_r[500]["n_r"] == 107839 and ext_by_r[500]["m_eq_1"] == 19188


def test_decoder_zero_errors() -> None:
    manifest = json.loads((ROOT / "certs" / "manifest.json").read_text())
    for row in manifest["decoder_verification"]:
        assert row["errors"] == 0
        assert row["decoded_ok"] == row["good"]
        assert row["m1_m2_nonps_overlap"] == 0
    # Explicit regression test for r=30, p=11, s=137 (good three-run right cut with a0 = 2 > 1)
    assert vzf.decode_prime(vzf.z_by_levels(30, 137, 11), 30) == 11


def test_exact_det_and_level_small() -> None:
    for r in range(2, 7):
        for s in range(r, r + 4):
            for i in range(1, r):
                assert vzf.delta_det(r, s, i) == vzf.delta_prod(r, s, i)


def test_two_arc_and_duality() -> None:
    for p in [3, 5, 7, 11, 13]:
        for r1 in range(1, p):
            for s1 in range(p):
                al = vzf.allowed_at_level(r1, s1, p)
                assert al == vzf.p1_two_arc(r1, s1, p)
                assert al == vzf.allowed_at_level(s1, r1, p)
                al_d = vzf.allowed_at_level(r1, (-s1) % p, p)
                assert {(r1 - i1) % p for i1 in al} == al_d


def test_hp_manifest_consistency() -> None:
    hp = json.loads((ROOT / "certs" / "hp_manifest.json").read_text())
    assert hp["status"] == "ALL_PASS"
    assert hp["dps"] == 50
    assert hp["C_exact_50dps"].startswith("2.417522789088")
    assert hp["k1_net_50dps"].startswith("0.958333333333")
    assert hp["k1_ratio_50dps"].startswith("0.851851851851")
    by_r = {row["r"]: row for row in hp["finite_r_comparison"]}
    assert abs(float(by_r[15]["c_eff_pnt"]) - 2.2469) < 1e-4
    assert abs(float(by_r[100]["c_eff_pnt"]) - 2.5677) < 1e-4
    assert abs(float(by_r[500]["c_eff_pnt"]) - 2.6393) < 1e-4
