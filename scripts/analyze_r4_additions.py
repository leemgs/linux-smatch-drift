#!/usr/bin/env python3
"""R4 additions computed from the existing derived tables (no new run needed).

Every value added in the R4 (Best-Paper) revision is a re-aggregation of the
data already produced by ``scripts/analyze_smatch.py`` and
``scripts/analyze_linux74.py``:

* ``r4_fate_completed.csv`` — 14-year fate restricted to the 162 re-testable
  sites in *fully checked* 2026 files (the 3 sites that lie in a partially
  checked, xalloc-OOM-aborted file are reported separately).
* ``r4_template_restricted_persistence.csv`` — persistence of the 2012
  re-testable sites restricted to message templates that recur verbatim in the
  2026 Linux 7.4 defconfig stream (separates the checker-evolution confound
  from the class-dependent persistence result).
* ``r4_checks.csv`` — the remaining audit numbers cited in the R4 text
  (config ``=m`` count, matched-scope denominators, determinism coverage,
  template recurrence).

Inputs (read only): data/derived/fate_2012_sites.csv,
data/derived/message_templates.csv, data/derived/linux74_message_templates.csv,
data/derived/linux74_defconfig_summary.csv,
data/derived/matched_core_files.csv, data/derived/recheck_determinism.csv,
data/raw/linux74/config-7.4.0-x86_64-defconfig
Outputs: data/derived/r4_*.csv

Usage:  python3 scripts/analyze_r4_additions.py
"""
from __future__ import annotations

import csv
import re
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import analyze_linux74 as L  # noqa: E402  (template(), CLASS_ORDER, CLASS_LABELS)
import analyze_smatch as A  # noqa: E402

DER = ROOT / "data" / "derived"
RAW74 = ROOT / "data" / "raw" / "linux74"

RECHECKABLE_FATES = ("persists_same_message", "persists_same_class",
                     "reported_other_class", "no_longer_reported")


def read_csv(path: Path):
    with open(path, newline="", encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def write_csv(path: Path, rows):
    if not rows:
        return
    with open(path, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)


def pct(k, n):
    return round(100.0 * k / n, 1) if n else 0.0


def main():
    fate = read_csv(DER / "fate_2012_sites.csv")
    for r in fate:
        r["template"] = L.template(r["message_2012"])

    rech = [r for r in fate if r["fate"] in RECHECKABLE_FATES]
    completed = [r for r in rech if r["check_status_2026"] == "completed"]
    partial = [r for r in rech if r["check_status_2026"] == "partial"]
    persists = [r for r in completed if r["fate"].startswith("persists")]
    no_longer = [r for r in completed if r["fate"] == "no_longer_reported"]

    # ---------------- 1. completed-only fate by class ----------------
    rows = []
    for cls in A.CLASS_ORDER:
        cand = [r for r in rech if r["warning_class"] == cls]
        comp = [r for r in completed if r["warning_class"] == cls]
        per = [r for r in persists if r["warning_class"] == cls]
        rows.append({
            "warning_class": cls,
            "label": A.CLASS_LABELS[cls],
            "candidates_165": len(cand),
            "partial_3": sum(1 for r in cand if r["check_status_2026"] == "partial"),
            "completed_162": len(comp),
            "persists_completed": len(per),
            "persists_pct_completed": pct(len(per), len(comp)),
            "no_longer_reported_completed": sum(1 for r in comp if r["fate"] == "no_longer_reported"),
            "no_longer_pct_completed": pct(sum(1 for r in comp if r["fate"] == "no_longer_reported"), len(comp)),
        })
    rows.append({
        "warning_class": "ALL", "label": "All classes",
        "candidates_165": len(rech), "partial_3": len(partial),
        "completed_162": len(completed), "persists_completed": len(persists),
        "persists_pct_completed": pct(len(persists), len(completed)),
        "no_longer_reported_completed": len(no_longer),
        "no_longer_pct_completed": pct(len(no_longer), len(completed)),
    })
    write_csv(DER / "r4_fate_completed.csv", rows)

    # ---------------- 2. template-restricted persistence ----------------
    t12 = [r for r in read_csv(DER / "message_templates.csv") if r["snapshot_id"] == "rc4_0221"]
    t12_templates = [r["template"] for r in t12]
    t26_def = {r["template"] for r in read_csv(DER / "linux74_message_templates.csv")
               if r["run_id"] == "linux74_defconfig"}
    t26_all = {r["template"] for r in read_csv(DER / "linux74_message_templates.csv")
               if r["run_id"] == "linux74_allmod_matched"}
    recurring = sorted(set(t12_templates) & t26_def)

    cand_c = Counter(r["template"] for r in rech)
    comp_c = Counter(r["template"] for r in completed)
    per_c = Counter(r["template"] for r in persists)
    trows = []
    for t in sorted(t12_templates, key=lambda x: (-cand_c.get(x, 0), x)):
        n_cand, n_comp, n_per = cand_c.get(t, 0), comp_c.get(t, 0), per_c.get(t, 0)
        trows.append({
            "template": t,
            "recurred_2026_defconfig": int(t in t26_def),
            "recurred_2026_any_scope": int(t in (t26_def | t26_all)),
            "candidates_165": n_cand,
            "completed_162": n_comp,
            "persists_completed": n_per,
            "persists_pct_completed": pct(n_per, n_comp),
        })
    write_csv(DER / "r4_template_restricted_persistence.csv", trows)

    both = [r for r in completed if r["template"] in t26_def]
    both_t = sorted({r["template"] for r in both})
    both_rows = [r for r in trows if r["template"] in t26_def and r["candidates_165"] > 0]

    # ---------------- 3. audit checks ----------------
    summary74 = read_csv(DER / "linux74_defconfig_summary.csv")[0]
    snap = {r["snapshot_id"]: r for r in read_csv(DER / "snapshot_summary.csv")}
    matched = read_csv(DER / "matched_core_files.csv")
    recheck = read_csv(DER / "recheck_determinism.csv")[0]
    cfg_lines = (RAW74 / "config-7.4.0-x86_64-defconfig").read_text(encoding="utf-8", errors="replace").splitlines()
    eq_y = sum(1 for ln in cfg_lines if re.match(r"^CONFIG_[A-Za-z0-9_]+=y$", ln))
    eq_m = sum(1 for ln in cfg_lines if re.match(r"^CONFIG_[A-Za-z0-9_]+=m$", ln))
    loose_m = sum(1 for ln in cfg_lines if "=m" in ln)
    loose_m_lines = [i + 1 for i, ln in enumerate(cfg_lines) if "=m" in ln and not re.match(r"^CONFIG_[A-Za-z0-9_]+=m$", ln)]
    n_files = int(summary74["checked_c_files_completed"])
    n_sites = int(summary74["distinct_sites"])
    d_files = int(recheck["files_checked"])
    d_sites = int(recheck["distinct_sites"])
    n_matched = len(matched)
    n_completed_m = sum(1 for r in matched if r["status_2026"] == "completed")
    sites12_m = sum(int(r["diagnostics_2012"]) for r in matched)
    sites26_m = sum(int(r["diagnostics_2026"]) for r in matched)
    rate12 = 1000.0 * sites12_m / n_matched
    rate26 = 1000.0 * sites26_m / n_completed_m
    rate26_common = 1000.0 * sites26_m / n_matched
    t26 = [r for r in read_csv(DER / "linux74_message_templates.csv") if r["run_id"] == "linux74_defconfig"]
    pot_null_26 = sum(int(r["distinct"]) for r in t26
                      if r["template"].startswith("potential null derefence"))
    pot_null_12 = sum(int(r["distinct"]) for r in t12
                      if r["template"].startswith("potential null derefence"))
    base = {r["baseline_id"]: r for r in read_csv(DER / "baseline_summary.csv")}["base_rc3_0223"]

    checks = [
        ("config_74_defconfig_eq_y", eq_y, "anchored ^CONFIG_[A-Za-z0-9_]+=y$"),
        ("config_74_defconfig_eq_m", eq_m, "anchored ^CONFIG_[A-Za-z0-9_]+=m$ (modules)"),
        ("config_74_defconfig_loose_eq_m", loose_m,
         "substring '=m' (includes non-module string option lines %s)" % ",".join(map(str, loose_m_lines))),
        ("matched_files_common_both_years", n_matched, "matched_core_files.csv"),
        ("matched_files_completed_2026", n_completed_m, "status_2026 == completed"),
        ("matched_sites_2012", sites12_m, "matched_core_files.csv"),
        ("matched_sites_2026", sites26_m, "matched_core_files.csv"),
        ("matched_rate_2012_per_1k", round(rate12, 1), "28/216"),
        ("matched_rate_2026_per_1k", round(rate26, 1), "100/215 completed"),
        ("matched_rate_2026_common216_per_1k", round(rate26_common, 1), "100/216"),
        ("matched_ratio_215", round(rate26 / rate12, 2), "465.1/129.6"),
        ("matched_ratio_common216", round(rate26_common / rate12, 2), "463.0/129.6"),
        ("determinism_files_rechecked", d_files, "recheck_determinism.csv"),
        ("determinism_files_pct_of_2977", round(100.0 * d_files / n_files, 1), "108/2,977"),
        ("determinism_sites_rechecked", d_sites, "recheck_determinism.csv"),
        ("determinism_sites_pct_of_1169", round(100.0 * d_sites / n_sites, 1), "91/1,169"),
        ("templates_2012_rc4", len(t12_templates), "message_templates.csv rc4_0221"),
        ("templates_2026_defconfig", len(t26), "linux74_message_templates.csv"),
        ("templates_2012_recurring_2026", len(recurring), "verbatim template intersection"),
        ("potential_null_derefence_2012_sites", pot_null_12, "rc4_0221"),
        ("potential_null_derefence_2026_sites", pot_null_26, "defconfig 7.4 (0 occurrences)"),
        ("retestable_candidates", len(rech), "file exists, symbol present, checked 2026"),
        ("retestable_candidates_pct_of_971", round(100.0 * len(rech) / len(fate), 1), "165/971"),
        ("retestable_partial_file_sites", len(partial), "nl80211.c x2 (null), bnx2x_main.c x1 (leak)"),
        ("retestable_completed", len(completed), "162 fully checked files"),
        ("retestable_completed_pct_of_971", round(100.0 * len(completed) / len(fate), 1), "162/971"),
        ("persists_completed", len(persists), "27 (21 same template + 6 same class)"),
        ("persists_pct_of_completed", pct(len(persists), len(completed)), "27/162"),
        ("persists_pct_of_candidates", pct(len(persists), len(rech)), "27/165 (includes 3 partial)"),
        ("no_longer_reported_completed", len(no_longer), "135"),
        ("no_longer_pct_of_completed", pct(len(no_longer), len(completed)), "135/162"),
        ("template_restricted_completed", len(both), "completed re-testable sites in recurring templates"),
        ("template_restricted_persists", sum(1 for r in both if r["fate"].startswith("persists")),
         "persists in recurring templates (%d templates)" % len(both_t)),
        ("five_timed_steps_sum_real_s", float(base["summed_step_real_s"]), "baseline_summary.csv"),
        ("five_timed_steps_outer_total_real_s", float(base["total_real_s"]), "outer time"),
        ("v33_rc4_checked_files", int(snap["rc4_0221"]["checked_c_files"]), "snapshot_summary.csv"),
        ("v74_checked_files", n_files, "linux74_defconfig_summary.csv"),
    ]
    write_csv(DER / "r4_checks.csv", [
        {"metric": m, "value": v, "note": n} for m, v, n in checks
    ])

    # ---------------- self-assertions (fail loudly if inputs change) ----------------
    assert len(fate) == 971 and len(rech) == 165 and len(completed) == 162 and len(partial) == 3
    assert len(persists) == 27 and len(no_longer) == 135
    assert pct(len(persists), len(completed)) == 16.7
    assert eq_m == 15 and eq_y == 1648 and loose_m == 16
    assert len(t12_templates) == 28 and len(t26) == 277 and len(recurring) == 9
    assert pot_null_26 == 0 and pot_null_12 == 261
    by_t = {r["template"]: (int(r["persists_completed"]), int(r["completed_162"])) for r in both_rows}
    assert by_t["ignoring unreachable code."] == (19, 46)
    assert by_t["we previously assumed 'X' could be null (see line N)"] == (2, 31)
    assert by_t["buffer overflow 'X' N <= N"] == (0, 10)
    assert by_t["variable dereferenced before check 'X' (see line N)"] == (0, 5)
    assert round(rate26, 1) == 465.1 and round(rate26_common, 1) == 463.0
    assert round(rate26 / rate12, 2) == 3.59 and round(rate26_common / rate12, 2) == 3.57
    assert n_completed_m == 215 and n_matched == 216 and sites12_m == 28 and sites26_m == 100
    assert float(base["summed_step_real_s"]) == 1425.1 and float(base["total_real_s"]) == 1425.2

    print("== R4 additions ==")
    print(f"completed fate: {len(persists)}/{len(completed)} = {pct(len(persists), len(completed))}% "
          f"(candidates {len(rech)}; partial {len(partial)})")
    print("template-restricted (templates present in both years):")
    for r in both_rows:
        print(f"  {r['persists_completed']:>2}/{r['completed_162']:<2} = "
              f"{r['persists_pct_completed']:>5}%  {r['template']!r}")
    print(f"  total {sum(int(r['persists_completed']) for r in both_rows)}/"
          f"{sum(int(r['completed_162']) for r in both_rows)}")
    print(f"config: {eq_y} =y, {eq_m} =m (loose '=m': {loose_m})")
    print(f"matched: 129.6 -> 465.1 (215 completed, x{round(rate26 / rate12, 2)}); "
          f"common 216: {round(rate26_common, 1)} (x{round(rate26_common / rate12, 2)})")
    print(f"determinism coverage: {d_files}/{n_files} files ({round(100.0 * d_files / n_files, 1)}%), "
          f"{d_sites}/{n_sites} sites ({round(100.0 * d_sites / n_sites, 1)}%)")
    print("wrote r4_fate_completed.csv, r4_template_restricted_persistence.csv, r4_checks.csv")


if __name__ == "__main__":
    main()
