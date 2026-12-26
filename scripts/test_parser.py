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


if __name__ == "__main__":
    test_regex_and_normalize()
    test_classify()
    test_snapshot_numbers()
    test_r2_statistics()
    print("all parser tests passed")
