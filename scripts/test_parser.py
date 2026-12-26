#!/usr/bin/env python3
"""Lightweight regression tests for scripts/analyze_smatch.py.

Run:  python3 scripts/test_parser.py
"""
from __future__ import annotations

import csv
import importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
spec = importlib.util.spec_from_file_location("analyze_smatch", ROOT / "scripts" / "analyze_smatch.py")
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)


def test_regex_and_normalize():
    line = ("/opt/linux-lkml/arch/x86/include/asm/stacktrace.h +112 caller_frame_pointer(112) "
            "error: potentially derefencing uninitialized 'frame'.")
    m = mod.DIAG_RE.match(line)
    assert m, "diagnostic line should parse"
    assert mod.normalize_path(m.group("file")) == "arch/x86/include/asm/stacktrace.h"
    assert m.group("sev") == "error"
    assert mod.normalize_path("a//b/c.h") == "a/b/c.h"
    assert mod.DIAG_RE.match("mm/memblock.c +690 __next_mem_pfn_range(21) error: potentially derefencing uninitialized 'r'.")


def test_classify():
    assert mod.classify("potential null derefence 'vma'.") == "null_deref"
    assert mod.classify("we previously assumed 'dev' could be null (see line 501)") == "null_deref"
    assert mod.classify("variable dereferenced before check 'dext' (see line 684)") == "null_deref"
    assert mod.classify("potentially derefencing uninitialized 'r'.") == "uninitialized"
    assert mod.classify("buffer overflow 'sda_pwm' 4 <= 4") == "bounds"
    assert mod.classify("testing array offset 'fetch_type_table' after use.") == "bounds"
    assert mod.classify("possible memory leak of 'p'") == "memory_leak"
    assert mod.classify("ignoring unreachable code.") == "dead_code"
    assert mod.classify("returning with unbalanced local_bh_disable") == "lock_imbalance"
    assert mod.classify("maybe use && instead of &") == "logic_other"


def test_snapshot_numbers():
    """The published numbers in data/derived must stay reproducible."""
    rows = list(csv.DictReader(open(ROOT / "data" / "derived" / "snapshot_summary.csv", encoding="utf-8")))
    assert [r["snapshot_id"] for r in rows] == ["rc1_0201", "rc1_0203", "rc4_0221"]
    assert [int(r["raw_diagnostics"]) for r in rows] == [1078, 1068, 1067]
    assert [int(r["distinct_sites"]) for r in rows] == [982, 975, 971]
    assert [int(r["checked_c_files"]) for r in rows] == [5567, 5573, 5586]
    cls = [r for r in csv.DictReader(open(ROOT / "data" / "derived" / "class_breakdown.csv", encoding="utf-8"))
           if r["snapshot_id"] == "rc4_0221"]
    assert sum(int(r["total"]) for r in cls) == 971
    assert {r["warning_class"]: int(r["total"]) for r in cls}["null_deref"] == 482


def test_r2_statistics():
    """Wilson CIs, concentration, per-class persistence and upstream linkage (R2)."""
    sev = [r for r in csv.DictReader(open(ROOT / "data" / "derived" / "severity_ci.csv", encoding="utf-8"))
           if r["snapshot_id"] == "rc4_0221"]
    d = {r["severity"]: r for r in sev}
    assert (d["error"]["pct"], d["warn"]["pct"], d["info"]["pct"]) == ("62.1", "18.1", "19.8")
    assert (d["error"]["ci95_low_pct"], d["error"]["ci95_high_pct"]) == ("59.0", "65.1")
    conc = {r["level"]: r for r in csv.DictReader(open(ROOT / "data" / "derived" / "concentration.csv", encoding="utf-8"))
            if r["snapshot_id"] == "rc4_0221"}
    assert conc["file"]["gini"] == "0.374" and conc["subsystem"]["gini"] == "0.758"
    cp = {r["warning_class"]: r for r in csv.DictReader(open(ROOT / "data" / "derived" / "class_persistence.csv", encoding="utf-8"))}
    assert cp["null_deref"]["all_three_pct"] == "97.5" and cp["dead_code"]["all_three_pct"] == "99.4"
    pci = [r for r in csv.DictReader(open(ROOT / "data" / "derived" / "persistence_ci.csv", encoding="utf-8"))
           if r["comparison"] == "three_way" and r["matching"] == "relaxed"][0]
    assert (pci["pct"], pci["ci95_low_pct"], pci["ci95_high_pct"]) == ("97.7", "96.4", "98.5")
    links = list(csv.DictReader(open(ROOT / "data" / "derived" / "disappearance_links.csv", encoding="utf-8")))
    assert len(links) == 13
    assert sum(1 for r in links if r["status"] == "verified_upstream_fix") == 2
    assert {r["commit"] for r in links if r["commit"]} == {
        "3f61cd879c2f112c468e8849949b6fc88c739679", "803ab977618eae2b292cda0a97eed75f42250ddf"}


def test_r3_linux74_numbers():
    """R3: Linux 7.4 (2026) anchor and 14-year fate numbers."""
    der = ROOT / "data" / "derived"

    def rows(name):
        return list(csv.DictReader(open(der / name, encoding="utf-8")))

    s = rows("linux74_defconfig_summary.csv")[0]
    assert s["kernel"] == "7.4.0" and s["arch"] == "x86_64"
    assert s["checked_c_files_attempted"] == "2994"
    assert s["checked_c_files_completed"] == "2977"
    assert s["files_smatch_aborted"] == "17"
    assert (s["raw_diagnostics"], s["distinct_sites"]) == ("1460", "1169")
    assert (s["distinct_error"], s["distinct_warn"], s["distinct_info"]) == ("228", "936", "5")
    assert s["files_with_diagnostics"] == "461"
    assert s["distinct_per_1000_checked"] == "392.7"

    cls = {r["warning_class"]: int(r["total"]) for r in rows("linux74_class_breakdown.csv")
           if r["run_id"] == "linux74_defconfig"}
    assert cls == {"null_deref": 56, "dead_code": 450, "bounds": 179, "uninitialized": 5,
                   "logic_other": 479, "memory_leak": 0, "lock_imbalance": 0}
    assert sum(cls.values()) == 1169

    # extended R3 classifier must leave the published 2012 rc4 counts unchanged
    lc = {r["warning_class"]: int(r["n_2012"]) for r in rows("longitudinal_class_compare.csv")}
    assert lc == {"null_deref": 482, "dead_code": 200, "bounds": 156, "uninitialized": 49,
                  "logic_other": 48, "memory_leak": 33, "lock_imbalance": 3}

    m = {r["metric"]: r for r in rows("longitudinal_metrics.csv")}
    assert m["distinct_sites_per_1000_checked_files"]["value_2012_rc4"] == "173.8"
    assert m["distinct_sites_per_1000_checked_files"]["value_2026_7_4"] == "392.7"

    mc = rows("matched_core_files.csv")
    assert len(mc) == 216
    assert sum(int(r["diagnostics_2012"]) for r in mc) == 28
    assert sum(int(r["diagnostics_2026"]) for r in mc) == 100
    assert sum(1 for r in mc if r["status_2026"] == "aborted") == 1

    fs = {r["fate"]: int(r["sites"]) for r in rows("fate_summary.csv")}
    assert fs == {"persists_same_message": 21, "persists_same_class": 6, "reported_other_class": 0,
                  "no_longer_reported": 138, "file_exists_out_of_scope": 440,
                  "function_symbol_absent": 110, "file_removed_or_moved": 256}
    assert sum(fs.values()) == 971

    fb = {r["warning_class"]: r for r in rows("fate_by_class.csv")}
    assert fb["dead_code"]["persists"] == "24" and fb["dead_code"]["recheckable"] == "54"
    assert fb["null_deref"]["persists"] == "3" and fb["null_deref"]["recheckable"] == "62"
    assert fb["bounds"]["persists"] == "0" and fb["uninitialized"]["persists"] == "0"

    rc = rows("recheck_determinism.csv")[0]
    assert rc["files_checked"] == "108" and rc["distinct_sites"] == "91"
    assert rc["distinct_sites_identical_in_first_pass"] == "91" and rc["persist_pct"] == "100.0"

    ab = rows("linux74_aborted_files.csv")
    assert sum(1 for r in ab if r["run_id"] == "linux74_defconfig") == 17
    assert sum(1 for r in ab if r["run_id"] == "linux74_allmod_matched") == 3


if __name__ == "__main__":
    test_regex_and_normalize()
    test_classify()
    test_snapshot_numbers()
    test_r2_statistics()
    test_r3_linux74_numbers()
    print("all parser tests passed")
