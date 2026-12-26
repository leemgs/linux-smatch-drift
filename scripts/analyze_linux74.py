#!/usr/bin/env python3
"""Linux 7.4 (2026) Smatch anchor + 14-year (v3.3 2012 -> v7.4 2026) fate analysis.

Inputs
------
data/raw/                     2012 archive (unchanged, see data/raw/SHA256SUMS)
data/raw/linux74/             Linux 7.4 run records (see data/raw/linux74/README.md)
  linux74-defconfig-smatch.log.gz   full x86_64 defconfig build, C=1 CHECK=smatch
  linux74-defconfig-retry.log.gz    per-file retries of OOM-killed files (C=2, -j1)
  linux74-defconfig-recheck.log.gz  determinism re-check (C=2, mm/ kernel/irq/ sound/core/seq/)
  linux74-allmod-matched.log.gz     x86_64 allmodconfig matched-subsystem scope
  linux74-allmod-retry.log.gz       per-file retries for that scope
  config-7.4.0-x86_64-defconfig, config-7.4.0-x86_64-allmod
  smatch-version.txt, toolchain-and-environment.txt

Outputs (data/derived/)
-----------------------
linux74_defconfig_summary.csv, linux74_matched_summary.csv,
linux74_class_breakdown.csv, linux74_subsystem_breakdown.csv,
linux74_subsystem_level2_breakdown.csv, linux74_top_files.csv,
linux74_message_templates.csv, linux74_severity_ci.csv,
linux74_concentration.csv, linux74_diagnostics.csv,
linux74_aborted_files.csv, longitudinal_class_compare.csv,
longitudinal_metrics.csv, matched_core_compare.csv,
matched_core_files.csv, fate_2012_sites.csv, fate_summary.csv,
fate_top_files.csv, triage_fate_74.csv, recheck_determinism.csv,
analysis_summary_linux74.json

Every number in the R3 manuscript about Linux 7.4 / 14-year fate comes from
this script; no value is typed by hand.

Usage:  python3 scripts/analyze_linux74.py [--tree /path/to/linux-7.4]
(--tree is only needed for the source-symbol presence check; default
 /workspace/.tools/src/linux-7.4 if it exists, otherwise the presence check
 is skipped and recorded as null.)
"""
from __future__ import annotations

import argparse
import csv
import gzip
import hashlib
import json
import math
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import analyze_smatch as A  # noqa: E402  (2012 parser / classifier / dedupe)

RAW74 = ROOT / "data" / "raw" / "linux74"
DER = ROOT / "data" / "derived"

# ---------------------------------------------------------------------------
# Linux 7.4 log grammar (Smatch 2026-11 output)
#   mm/memblock.c:123 func() error: message
# (the 2012 logs use the older `file +line func(line) sev: msg` spelling).
# ---------------------------------------------------------------------------
DIAG74_RE = re.compile(
    r"^(?P<file>\S+):(?P<line>\d+) (?P<func>\S+)\(\) (?P<sev>error|warn|info): (?P<msg>.*)$"
)
CHECK_RE = re.compile(r"^\s+CHECK\s+(\S+\.c)\s*$")
ABORT_RE = re.compile(r"^SMATCH_ABORT rc=(\d+) args=(.*)$")
PARSE_ERR_RE = re.compile(
    r"^(?P<file>\S+):(?P<line>\d+) (?P<func>\S+)\(\) parse error: (?P<msg>.*)$"
)

# ---------------------------------------------------------------------------
# Unified warning-class taxonomy.
# The 2012 keyword list of analyze_smatch.CLASS_RULES is extended with the
# wording that 2026 Smatch uses; the extension leaves the 2012 counts unchanged
# (verified by test_parser.test_linux74_numbers).
# ---------------------------------------------------------------------------
CLASS_RULES_R3 = [
    ("null_deref", [
        "potential null derefence", "potential null dereference",
        "could be null", "dereferenced before check", "maybe null",
    ]),
    ("uninitialized", [
        "derefencing uninitialized", "not actually initialized",
        "uninitialized variable",
    ]),
    ("bounds", [
        "buffer overflow", "testing array offset", "strcpy()", "snprintf()",
        "can't fit into", "format string overflow", "overflow '",
        "array index", "index out of bounds",
    ]),
    ("memory_leak", ["memory leak", "may leak"]),
    ("dead_code", ["unreachable code", "loop could be replaced", "never enter this loop"]),
    ("lock_imbalance", ["unbalanced"]),
]
CLASS_ORDER = A.CLASS_ORDER
CLASS_LABELS = A.CLASS_LABELS
SUBSYSTEM_ORDER = A.SUBSYSTEM_ORDER


def classify_r3(msg: str) -> str:
    low = msg.lower()
    for cls, needles in CLASS_RULES_R3:
        if any(n in low for n in needles):
            return cls
    return "logic_other"


def template(msg: str) -> str:
    m = re.sub(r"'(?:[^']|'')*'", "'X'", msg)
    m = re.sub(r"\(see line \d+\)", "(see line N)", m)
    m = re.sub(r"\b\d+\b", "N", m)
    return m


def norm_path(p: str) -> str:
    if p.startswith("./"):
        p = p[2:]
    if "/linux-7.4/" in p:
        p = p.split("/linux-7.4/", 1)[1]
    return p


def wilson(k, n, z=1.959963984540054):
    if n == 0:
        return (0.0, 0.0)
    p = k / n
    den = 1.0 + z * z / n
    centre = (p + z * z / (2 * n)) / den
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return (max(0.0, centre - half), min(1.0, centre + half))


def gini(values):
    a = sorted(float(v) for v in values if v > 0)
    n = len(a)
    s = sum(a)
    if n == 0 or s == 0:
        return 0.0
    cum = sum((2 * i - n - 1) * v for i, v in enumerate(a, 1))
    return cum / (n * s)


def open_log(path: Path):
    if path.suffix == ".gz":
        return gzip.open(path, "rt", encoding="utf-8", errors="replace")
    return open(path, "rt", encoding="utf-8", errors="replace")


def load_run(log_names):
    """Parse a set of Smatch/kbuild log files belonging to one 2026 run.

    Returns dict with raw diagnostics, checked-file sets, abort records,
    parse-error records and line counts.
    """
    recs = []
    check_pos = {}       # file -> global line counter of last CHECK
    abort_pos = {}       # file -> (counter, rc, reason, func)
    parse_errors = []
    n_lines = 0
    pending_reason = None
    for name in log_names:
        path = RAW74 / name
        for ln in open_log(path):
            ln = ln.rstrip("\n")
            n_lines += 1
            m = CHECK_RE.match(ln)
            if m:
                check_pos[m.group(1)] = n_lines
                continue
            m = DIAG74_RE.match(ln)
            if m:
                recs.append({
                    "file": norm_path(m.group("file")), "line": int(m.group("line")),
                    "func": m.group("func"), "sev": m.group("sev"), "msg": m.group("msg"),
                })
                continue
            m = PARSE_ERR_RE.match(ln)
            if m:
                parse_errors.append({
                    "file": norm_path(m.group("file")), "line": int(m.group("line")),
                    "func": m.group("func"), "msg": m.group("msg"),
                })
                pending_reason = (m.group("msg"), m.group("func"), norm_path(m.group("file")))
                continue
            if ln.strip() == "out of memory":
                pending_reason = ("out of memory (Smatch xalloc)", "", "")
                continue
            m = ABORT_RE.match(ln)
            if m:
                toks = m.group(2).split()
                f = norm_path(toks[-1]) if toks else ""
                if pending_reason is not None:
                    reason, func, _ = pending_reason
                else:
                    reason, func = ("signal/killed (rc=%s)" % m.group(1)), ""
                abort_pos[f] = (n_lines, int(m.group(1)), reason, func)
                pending_reason = None
                continue
    attempted = set(check_pos)
    aborted = {f for f in attempted if f in abort_pos and abort_pos[f][0] > check_pos[f]}
    completed = attempted - aborted
    return {
        "logs": list(log_names), "n_lines": n_lines,
        "raw": recs, "attempted": attempted, "completed": completed,
        "aborted": aborted, "abort_pos": abort_pos, "parse_errors": parse_errors,
    }


RUNS = {
    "linux74_defconfig": ["linux74-defconfig-smatch.log.gz", "linux74-defconfig-retry.log.gz"],
    "linux74_allmod_matched": ["linux74-allmod-matched.log.gz", "linux74-allmod-retry.log.gz"],
}
RECHECK_LOGS = ["linux74-defconfig-recheck.log.gz"]


def snapshot_stats(recs, checked_completed):
    dis = A.dedupe(recs, A.site_key)
    n_checked = len(checked_completed)
    sev = Counter(r["sev"] for r in dis)
    files_with = len({r["file"] for r in dis})
    dup = Counter((r["file"], r["line"]) for r in recs)
    top_dup = dup.most_common(1)[0] if dup else (("", 0), 0)
    return {
        "dis": dis, "raw_n": len(recs), "distinct_n": len(dis), "n_checked": n_checked,
        "sev": sev, "files_with": files_with,
        "dup_lines": len(recs) - len(dis),
        "top_dup_site": f"{top_dup[0][0]}:{top_dup[0][1]}" if dup else "",
        "top_dup_count": top_dup[1],
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tree", default="")
    ap.add_argument("--allow-missing-tree", action="store_true",
                    help="proceed without the Linux 7.4 source tree (symbol-presence check becomes null)")
    args = ap.parse_args()
    tree = Path(args.tree) if args.tree else None
    if tree is None:
        cand = Path("/workspace/.tools/src/linux-7.4")
        tree = cand if cand.exists() else None
    if tree is None and not args.allow_missing_tree:
        sys.exit("Linux 7.4 source tree not found: extract linux-7.4.tar.xz "
                 "(SHA-256 59e4a4492710120c2bbbb4308a230137d40e5c3addfda656ef443153f02c5db6) "
                 "and pass --tree /path/to/linux-7.4 (or --allow-missing-tree to skip "
                 "the function-symbol presence check).")
    DER.mkdir(parents=True, exist_ok=True)

    summary = {"runs": {}, "files": {}}

    # ---------------- source-file hashes of the 7.4 raw records ----------------
    for f in sorted(RAW74.iterdir()):
        if f.is_file():
            summary["files"][f.name] = {
                "bytes": f.stat().st_size,
                "sha256": hashlib.sha256(f.read_bytes()).hexdigest(),
            }

    # ---------------- 2012 archive (rc4 snapshot + rc1/rc2.. rc1_0201 for T1) ----------------
    recs12, checked12, _ = A.parse_smatch_log(ROOT / "data" / "raw" / "smatch-enable-3.3.rc4.20120221.txt")
    dis12 = A.dedupe(recs12, A.site_key)
    checked12_set = set(checked12)
    recs12_first, _, _ = A.parse_smatch_log(ROOT / "data" / "raw" / "smatch-enable-3.3.rc1.20120201.txt")
    dis12_first = A.dedupe(recs12_first, A.site_key)

    # classifier invariance: extended rules must reproduce the R2 2012 counts
    cnt12_ext = Counter(classify_r3(r["msg"]) for r in dis12)
    cnt12_orig = Counter(A.classify(r["msg"]) for r in dis12)
    assert cnt12_ext == cnt12_orig, (cnt12_ext, cnt12_orig)

    # ---------------- 2026 runs ----------------
    runs = {}
    for run_id, logs in RUNS.items():
        r = load_run(logs)
        runs[run_id] = r

    # matched-core accounting: 2012 core directories that still exist in 7.4
    CORE_PREFIX = ("mm/", "kernel/irq/", "sound/core/seq/",
                   "drivers/net/ethernet/broadcom/bnx2x/", "fs/cifs/", "drivers/media/")

    def map_to_74(f: str):
        """Map a 2012 path to its 7.4 path: fs/cifs -> fs/smb/client; else same path."""
        if tree is None:
            return None
        if f.startswith("fs/cifs/"):
            cand = "fs/smb/client/" + f[len("fs/cifs/"):]
            return cand if (tree / cand).exists() else None
        return f if (tree / f).exists() else None

    core12 = sorted(p for p in checked12_set if p.startswith(CORE_PREFIX))
    matched_map = {}
    for f in core12:
        m = map_to_74(f)
        if m:
            matched_map[f] = m
    matched_74 = sorted(set(matched_map.values()))

    # ---------------- per-run summary rows ----------------
    def class_rows_for(run_id, dis):
        by_cls = defaultdict(Counter)
        for r in dis:
            by_cls[classify_r3(r["msg"])][r["sev"]] += 1
        tot = len(dis)
        rows = []
        for cls in CLASS_ORDER:
            c = by_cls.get(cls, Counter())
            n = sum(c.values())
            rows.append({
                "run_id": run_id, "warning_class": cls, "label": CLASS_LABELS[cls],
                "total": n, "error": c.get("error", 0), "warn": c.get("warn", 0),
                "info": c.get("info", 0),
                "share_pct": round(100.0 * n / tot, 1) if tot else 0.0,
            })
        return rows

    def subsystem_rows_for(run_id, dis):
        tot = len(dis)
        sc = Counter(A.subsystem(r["file"]) for r in dis)
        rows = []
        for sub in SUBSYSTEM_ORDER:
            if sc.get(sub):
                rows.append({"run_id": run_id, "subsystem": sub, "distinct": sc[sub],
                             "share_pct": round(100.0 * sc[sub] / tot, 1)})
        for sub, n in sc.items():
            if sub not in SUBSYSTEM_ORDER:
                rows.append({"run_id": run_id, "subsystem": sub, "distinct": n,
                             "share_pct": round(100.0 * n / tot, 1)})
        return rows

    def level2_rows_for(run_id, dis):
        def lv2(p):
            parts = p.split("/")
            return "/".join(parts[:2]) if len(parts) > 2 else parts[0]
        tot = len(dis)
        return [{"run_id": run_id, "subsystem_level2": s, "distinct": n,
                 "share_pct": round(100.0 * n / tot, 1)}
                for s, n in Counter(lv2(r["file"]) for r in dis).most_common(12)]

    sum_rows, cls_rows, sub_rows, sub2_rows = [], [], [], []
    top_rows, tmpl_rows, sev_ci_rows, conc_rows = [], [], [], []
    diag_rows, abort_rows = [], []
    abort_cats = {}

    for run_id, r in runs.items():
        st = snapshot_stats(r["raw"], r["completed"])
        dis = st["dis"]
        n_checked = st["n_checked"]
        tot = st["distinct_n"]
        sum_rows.append({
            "run_id": run_id, "kernel": "7.4.0", "arch": "x86_64",
            "config": "x86_64_defconfig" if run_id == "linux74_defconfig" else "x86_64_allmodconfig (scope: matched core dirs)",
            "log_files": ";".join(r["logs"]),
            "log_lines": r["n_lines"],
            "checked_c_files_attempted": len(r["attempted"]),
            "checked_c_files_completed": len(r["completed"]),
            "files_smatch_aborted": len(r["aborted"]),
            "raw_diagnostics": st["raw_n"], "distinct_sites": tot,
            "duplicate_lines": st["dup_lines"],
            "distinct_error": st["sev"].get("error", 0), "distinct_warn": st["sev"].get("warn", 0),
            "distinct_info": st["sev"].get("info", 0),
            "distinct_file_line": len({(x["file"], x["line"]) for x in dis}),
            "distinct_file_func": len({(x["file"], x["func"]) for x in dis}),
            "files_with_diagnostics": st["files_with"],
            "files_with_diag_pct": round(100.0 * st["files_with"] / n_checked, 1) if n_checked else 0.0,
            "distinct_per_1000_checked": round(1000.0 * tot / n_checked, 1) if n_checked else 0.0,
            "raw_per_1000_checked": round(1000.0 * st["raw_n"] / n_checked, 1) if n_checked else 0.0,
            "top_duplicate_site": st["top_dup_site"], "top_duplicate_count": st["top_dup_count"],
        })
        cls_rows += class_rows_for(run_id, dis)
        sub_rows += subsystem_rows_for(run_id, dis)
        sub2_rows += level2_rows_for(run_id, dis)
        for fpath, n in Counter(x["file"] for x in dis).most_common(10):
            top_rows.append({"run_id": run_id, "file": fpath, "distinct": n})
        tsev = defaultdict(Counter)
        for x in dis:
            tsev[template(x["msg"])][x["sev"]] += 1
        for t, n in Counter(template(x["msg"]) for x in dis).most_common():
            tmpl_rows.append({"run_id": run_id, "template": t, "distinct": n,
                              "error": tsev[t].get("error", 0), "warn": tsev[t].get("warn", 0),
                              "info": tsev[t].get("info", 0)})
        for sev in ("error", "warn", "info"):
            k = st["sev"].get(sev, 0)
            lo, hi = wilson(k, tot)
            sev_ci_rows.append({"run_id": run_id, "severity": sev, "count": k, "total": tot,
                                "pct": round(100.0 * k / tot, 1) if tot else 0.0,
                                "ci95_low_pct": round(100.0 * lo, 1),
                                "ci95_high_pct": round(100.0 * hi, 1)})
        fc = Counter(x["file"] for x in dis)
        sc = Counter(A.subsystem(x["file"]) for x in dis)
        for level, vals, ctr, topk in (("file", list(fc.values()), fc, 10),
                                        ("subsystem", list(sc.values()), sc, 3)):
            conc_rows.append({
                "run_id": run_id, "level": level, "units": len(vals), "total": tot,
                "gini": round(gini(vals), 3),
                "top1_share_pct": round(100.0 * max(vals) / tot, 1) if vals else 0.0,
                "topk": topk,
                "topk_share_pct": round(100.0 * sum(n for _, n in ctr.most_common(topk)) / tot, 1) if tot else 0.0,
            })
        for x in dis:
            diag_rows.append({"run_id": run_id, "file": x["file"], "line": x["line"],
                              "func": x["func"], "severity": x["sev"], "message": x["msg"],
                              "warning_class": classify_r3(x["msg"]),
                              "subsystem": A.subsystem(x["file"])})
        for f in sorted(r["aborted"]):
            _, rc, reason, func = r["abort_pos"][f]
            low = reason.lower()
            if 'sm_state_counter' in low:
                cat = 'state_guard_oom'
            elif 'implications after 60 seconds' in low:
                cat = 'implication_60s'
            elif 'out of memory' in low:
                cat = 'xalloc_oom'
            else:
                cat = 'signal'
            abort_rows.append({"run_id": run_id, "file": f, "rc": rc,
                               "abort_function": func, "abort_category": cat,
                               "abort_reason": reason})
            abort_cats[cat] = abort_cats.get(cat, 0) + 1
        summary["runs"][run_id] = {
            "n_lines": r["n_lines"], "attempted": len(r["attempted"]),
            "completed": len(r["completed"]), "aborted": len(r["aborted"]),
            "raw_diagnostics": st["raw_n"], "distinct_sites": tot,
            "duplicate_lines": st["dup_lines"],
            "severity": dict(st["sev"]),
            "classes": {c: sum(1 for x in dis if classify_r3(x["msg"]) == c) for c in CLASS_ORDER},
            "files_with_diagnostics": st["files_with"],
        }

    # ---------------- deterministic re-check (C=2) ----------------
    rech = load_run(RECHECK_LOGS)
    rech_dis = A.dedupe(rech["raw"], A.site_key)
    first_set = set(A.site_key(x) for x in runs["linux74_defconfig"]["raw"])
    rech_set = set(A.site_key(x) for x in rech["raw"])
    recheck = {
        "run_id": "linux74_defconfig_recheck",
        "files_checked": len(rech["attempted"]),
        "raw_diagnostics": len(rech["raw"]),
        "distinct_sites": len(rech_dis),
        "distinct_sites_identical_in_first_pass": sum(1 for x in rech_set if x in first_set),
        "distinct_sites_missing_in_first_pass": sum(1 for x in rech_set if x not in first_set),
        "persist_pct": round(100.0 * sum(1 for x in rech_set if x in first_set) / len(rech_set), 1) if rech_set else 0.0,
    }
    summary["recheck"] = recheck

    # ---------------- longitudinal class comparison (2012 rc4 vs 2026 defconfig) ----------------
    defdis26 = runs["linux74_defconfig"]["completed"]
    st26 = snapshot_stats(runs["linux74_defconfig"]["raw"], defdis26)
    dis26 = st26["dis"]
    cl12 = Counter(classify_r3(r["msg"]) for r in dis12)
    cl26 = Counter(classify_r3(r["msg"]) for r in dis26)
    long_rows = []
    for cls in CLASS_ORDER:
        n12, n26 = cl12.get(cls, 0), cl26.get(cls, 0)
        p12, p26 = 100.0 * n12 / len(dis12), 100.0 * n26 / len(dis26)
        lo12, hi12 = wilson(n12, len(dis12))
        lo26, hi26 = wilson(n26, len(dis26))
        long_rows.append({
            "warning_class": cls, "label": CLASS_LABELS[cls],
            "n_2012": n12, "share_2012_pct": round(p12, 1),
            "ci95_low_2012_pct": round(100.0 * lo12, 1), "ci95_high_2012_pct": round(100.0 * hi12, 1),
            "n_2026": n26, "share_2026_pct": round(p26, 1),
            "ci95_low_2026_pct": round(100.0 * lo26, 1), "ci95_high_2026_pct": round(100.0 * hi26, 1),
            "diff_pp": round(p26 - p12, 1),
        })

    # ---------------- headline longitudinal metrics ----------------
    def metric_row(metric, v12, v26, unit=""):
        ratio = round(v26 / v12, 2) if v12 not in (0, None) else None
        return {"metric": metric, "unit": unit, "value_2012_rc4": v12, "value_2026_7_4": v26,
                "ratio_2026_over_2012": ratio, "diff": round(v26 - v12, 1) if isinstance(v12, (int, float)) and isinstance(v26, (int, float)) else None}

    dis12_n = len(dis12)
    n_chk12 = len(checked12_set)
    n_chk26 = len(runs["linux74_defconfig"]["completed"])
    sev12 = Counter(r["sev"] for r in dis12)
    fc12 = Counter(r["file"] for r in dis12)
    sc12 = Counter(A.subsystem(r["file"]) for r in dis12)
    fc26 = Counter(x["file"] for x in dis26)
    sc26 = Counter(A.subsystem(x["file"]) for x in dis26)
    metrics = [
        metric_row("checked_c_files", n_chk12, n_chk26, "files"),
        metric_row("distinct_sites", dis12_n, len(dis26), "sites"),
        metric_row("distinct_sites_per_1000_checked_files", round(1000.0 * dis12_n / n_chk12, 1),
                   round(1000.0 * len(dis26) / n_chk26, 1), "sites/1k files"),
        metric_row("raw_diagnostics", len(recs12), st26["raw_n"], "lines"),
        metric_row("files_with_diagnostics", len(fc12),
                   len({x["file"] for x in dis26}), "files"),
        metric_row("files_with_diagnostics_pct", round(100.0 * len(fc12) / n_chk12, 1),
                   round(100.0 * len({x["file"] for x in dis26}) / n_chk26, 1), "%"),
        metric_row("error_share_pct", round(100.0 * sev12.get("error", 0) / dis12_n, 1),
                   round(100.0 * st26["sev"].get("error", 0) / len(dis26), 1), "%"),
        metric_row("warn_share_pct", round(100.0 * sev12.get("warn", 0) / dis12_n, 1),
                   round(100.0 * st26["sev"].get("warn", 0) / len(dis26), 1), "%"),
        metric_row("info_share_pct", round(100.0 * sev12.get("info", 0) / dis12_n, 1),
                   round(100.0 * st26["sev"].get("info", 0) / len(dis26), 1), "%"),
        metric_row("gini_files", round(gini(list(fc12.values())), 3), round(gini(list(fc26.values())), 3), ""),
        metric_row("gini_subsystems", round(gini(list(sc12.values())), 3), round(gini(list(sc26.values())), 3), ""),
        metric_row("top1_file_share_pct", round(100.0 * max(fc12.values()) / dis12_n, 1),
                   round(100.0 * max(fc26.values()) / len(dis26), 1), "%"),
        metric_row("top10_file_share_pct", round(100.0 * sum(n for _, n in fc12.most_common(10)) / dis12_n, 1),
                   round(100.0 * sum(n for _, n in fc26.most_common(10)) / len(dis26), 1), "%"),
        metric_row("top3_subsystem_share_pct", round(100.0 * sum(n for _, n in sc12.most_common(3)) / dis12_n, 1),
                   round(100.0 * sum(n for _, n in sc26.most_common(3)) / len(dis26), 1), "%"),
    ]

    # ---------------- matched-core comparison (216 2012 files that exist in 7.4) ----------------
    d12_core = [r for r in dis12 if r["file"] in matched_map]
    r_match = runs["linux74_allmod_matched"]
    m_attempted = set(matched_74) & r_match["attempted"]
    m_completed = set(matched_74) & r_match["completed"]
    m_aborted = m_attempted - m_completed
    dis_match_all = A.dedupe(r_match["raw"], A.site_key)
    dis26_core = [x for x in dis_match_all if x["file"] in set(matched_74)]
    # 2012 denominator for the matched set: the 216 files (all exist in 7.4)
    m12 = Counter(classify_r3(r["msg"]) for r in d12_core)
    m26 = Counter(classify_r3(x["msg"]) for x in dis26_core)
    matched_rows = []
    for cls in CLASS_ORDER:
        a, b = m12.get(cls, 0), m26.get(cls, 0)
        matched_rows.append({
            "warning_class": cls, "label": CLASS_LABELS[cls],
            "n_2012": a, "share_2012_pct": round(100.0 * a / len(d12_core), 1) if d12_core else 0.0,
            "n_2026": b, "share_2026_pct": round(100.0 * b / len(dis26_core), 1) if dis26_core else 0.0,
        })
    matched_summary = {
        "core_files_2012": len(core12), "matched_files_in_74": len(matched_74),
        "files_attempted_2026": len(m_attempted), "files_completed_2026": len(m_completed),
        "files_aborted_2026": len(m_aborted),
        "distinct_2012": len(d12_core), "distinct_2026": len(dis26_core),
        "sites_per_1000_2012": round(1000.0 * len(d12_core) / len(matched_74), 1) if matched_74 else 0.0,
        "sites_per_1000_2026": round(1000.0 * len(dis26_core) / len(m_completed), 1) if m_completed else 0.0,
        "files_with_diag_2012": len({r["file"] for r in d12_core}),
        "files_with_diag_2026": len({x["file"] for x in dis26_core}),
        "severity_2012": dict(Counter(r["sev"] for r in d12_core)),
        "severity_2026": dict(Counter(x["sev"] for x in dis26_core)),
    }
    summary["matched_core"] = matched_summary

    matched_file_rows = []
    for f12 in sorted(matched_map):
        f74 = matched_map[f12]
        matched_file_rows.append({
            "file_2012": f12, "file_74": f74,
            "diagnostics_2012": sum(1 for r in d12_core if r["file"] == f12),
            "diagnostics_2026": sum(1 for x in dis26_core if x["file"] == f74),
            "status_2026": ("completed" if f74 in m_completed else
                            ("aborted" if f74 in m_aborted else "not_checked")),
        })

    # ---------------- 14-year fate of the 971 v3.3-rc4 distinct sites ----------------
    checked_any = set(runs["linux74_defconfig"]["attempted"]) | set(runs["linux74_allmod_matched"]["attempted"])
    completed_any = set(runs["linux74_defconfig"]["completed"]) | set(runs["linux74_allmod_matched"]["completed"])
    aborted_any = checked_any - completed_any

    by_ff = defaultdict(list)
    all26 = set()
    for run_id in runs:
        for x in runs[run_id]["raw"]:
            all26.add(A.site_key(x))
    for x in all26:
        by_ff[(x[0], x[2])].append(x)

    def func_symbol_present(path: str, func: str):
        if tree is None or not func:
            return None
        p = tree / path
        if not p.exists():
            return None
        try:
            txt = p.read_text(encoding="utf-8", errors="replace")
        except Exception:
            return None
        return re.search(r"\b" + re.escape(func) + r"\s*\(", txt) is not None

    fate_rows = []
    for r in dis12:
        f12 = r["file"]
        f74 = matched_map.get(f12) or map_to_74(f12)
        cls = classify_r3(r["msg"])
        t = template(r["msg"])
        present = func_symbol_present(f74, r["func"]) if f74 else None
        hits = by_ff.get((f74, r["func"]), []) if f74 else []
        same_t = [h for h in hits if template(h[4]) == t]
        same_c = [h for h in hits if classify_r3(h[4]) == cls]
        if f74 is None:
            fate = "file_removed_or_moved"
            status26 = "not_checked"
        elif present is False:
            fate = "function_symbol_absent"
            status26 = ("completed" if f74 in completed_any else
                        ("partial" if f74 in aborted_any else "not_checked"))
        elif f74 not in checked_any:
            fate = "file_exists_out_of_scope"
            status26 = "not_checked"
        else:
            status26 = "partial" if f74 in aborted_any else "completed"
            if same_t:
                fate = "persists_same_message"
            elif same_c:
                fate = "persists_same_class"
            elif hits:
                fate = "reported_other_class"
            else:
                fate = "no_longer_reported"
        fate_rows.append({
            "file_2012": f12, "line_2012": r["line"], "func_2012": r["func"],
            "severity_2012": r["sev"], "message_2012": r["msg"],
            "warning_class": cls, "file_74": f74 or "",
            "function_symbol_present_74": ("" if present is None else int(present)),
            "check_status_2026": status26,
            "n_diag_2026_same_func": len(hits),
            "fate": fate,
        })

    fate_counter = Counter(x["fate"] for x in fate_rows)
    FATE_ORDER = ["persists_same_message", "persists_same_class", "reported_other_class",
                  "no_longer_reported", "file_exists_out_of_scope",
                  "function_symbol_absent", "file_removed_or_moved"]
    fate_summary_rows = []
    n_total = len(fate_rows)
    for k in FATE_ORDER:
        n = fate_counter.get(k, 0)
        fate_summary_rows.append({"fate": k, "sites": n,
                                  "share_of_971_pct": round(100.0 * n / n_total, 1)})
    # denominator: sites whose warning could be re-tested (file exists, symbol present, checked 2026)
    recheckable = [x for x in fate_rows if x["fate"] in
                   ("persists_same_message", "persists_same_class", "reported_other_class",
                    "no_longer_reported")]
    n_rech = len(recheckable)
    for row in fate_summary_rows:
        if row["fate"] in ("persists_same_message", "persists_same_class", "reported_other_class",
                           "no_longer_reported"):
            row["share_of_recheckable_pct"] = round(100.0 * row["sites"] / n_rech, 1) if n_rech else 0.0
        else:
            row["share_of_recheckable_pct"] = ""
    summary["fate"] = {"total_sites": n_total, "counts": dict(fate_counter),
                       "recheckable_sites": n_rech,
                       "persist_any": fate_counter.get("persists_same_message", 0) + fate_counter.get("persists_same_class", 0),
                       "files_checked_2026": len(checked_any),
                       "sites_in_partial_files": sum(1 for x in fate_rows if x["check_status_2026"] == "partial")}

    # ---------------- fate by 2012 warning class ----------------
    fate_by_class_rows = []
    for cls in CLASS_ORDER:
        sub = [x for x in fate_rows if x["warning_class"] == cls]
        rech_sub = [x for x in sub if x["fate"] in
                    ("persists_same_message", "persists_same_class", "reported_other_class",
                     "no_longer_reported")]
        pers = [x for x in rech_sub if x["fate"].startswith("persists")]
        fate_by_class_rows.append({
            "warning_class": cls, "label": CLASS_LABELS[cls],
            "n_2012": len(sub), "recheckable": len(rech_sub),
            "persists": len(pers),
            "persists_pct_of_recheckable": round(100.0 * len(pers) / len(rech_sub), 1) if rech_sub else 0.0,
            "no_longer_reported": sum(1 for x in rech_sub if x["fate"] == "no_longer_reported"),
            "function_symbol_absent": sum(1 for x in sub if x["fate"] == "function_symbol_absent"),
            "file_removed_or_moved": sum(1 for x in sub if x["fate"] == "file_removed_or_moved"),
            "file_exists_out_of_scope": sum(1 for x in sub if x["fate"] == "file_exists_out_of_scope"),
        })
    summary["fate_by_class"] = fate_by_class_rows

    # ---------------- fate of the 2012 top-10 files ----------------
    top_files_2012 = Counter(r["file"] for r in dis12).most_common(15)
    top_fate_rows = []
    for i, (f12, n12) in enumerate(top_files_2012, 1):
        f74 = matched_map.get(f12) or map_to_74(f12)
        rows = [x for x in fate_rows if x["file_2012"] == f12]
        top_fate_rows.append({
            "rank": i, "file_2012": f12, "sites_2012": n12,
            "file_74": f74 or "", "file_exists_74": int(f74 is not None),
            "checked_2026": int(f74 in checked_any) if f74 else 0,
            "check_status_2026": ("completed" if f74 in completed_any else
                                  ("partial" if f74 in aborted_any else ("not_checked" if f74 else ""))) if f74 else "",
            "diagnostics_2026": sum(1 for x in all26 if x[0] == f74) if f74 else 0,
            "sites_persisting": sum(1 for x in rows if x["fate"].startswith("persists")),
            "sites_no_longer_reported": sum(1 for x in rows if x["fate"] == "no_longer_reported"),
            "sites_out_of_scope": sum(1 for x in rows if x["fate"] == "file_exists_out_of_scope"),
            "sites_function_absent": sum(1 for x in rows if x["fate"] == "function_symbol_absent"),
            "sites_file_removed": sum(1 for x in rows if x["fate"] == "file_removed_or_moved"),
        })

    # ---------------- triage items T1..T4 and the two verified 2012 fixes in 7.4 ----------------
    triage_focus = [
        # item_id, file_2012, func, snapshot where it appears, message needle
        ("T1", "mm/memblock.c", "__next_mem_pfn_range", "rc1_0201", "potentially derefencing uninitialized"),
        ("T2", "kernel/irq/manage.c", "irq_thread", "rc4_0221", "maybe use && instead of &"),
        ("T3", "fs/ext4/move_extent.c", "mext_replace_branches", "rc4_0221", "dereferenced before check"),
        ("T4", "lib/radix-tree.c", "radix_tree_tag_get", "rc4_0221", "dereferenced before check"),
        ("FIX1", "drivers/net/ethernet/broadcom/bnx2x/bnx2x_cmn.c", "bnx2x_tpa_stop", "rc1_0201", "memory leak"),
        ("FIX2", "fs/cifs/connect.c", "cifs_construct_tcon", "rc1_0201", "null"),
        ("SEQ", "sound/core/seq/seq_prioq.c", "", "rc1_0201", "null"),
    ]
    triage_rows = []
    for item_id, f12, func, snap, needle in triage_focus:
        src = dis12_first if snap == "rc1_0201" else dis12
        sites = [r for r in src if r["file"] == f12 and (not func or r["func"] == func)]
        f74 = matched_map.get(f12) or map_to_74(f12) or f12
        present = func_symbol_present(f74, func) if func else None
        hits = by_ff.get((f74, func), []) if func else [x for x in all26 if x[0] == f74]
        triage_rows.append({
            "item_id": item_id, "file_2012": f12, "func": func,
            "sites_in_2012_snapshot": len(sites),
            "file_74": f74, "file_exists_74": int((tree / f74).exists()) if tree else "",
            "func_symbol_present_74": "" if present is None else int(present),
            "checked_2026": int(f74 in checked_any),
            "check_status_2026": ("completed" if f74 in completed_any else
                                  ("partial" if f74 in aborted_any else "not_checked")),
            "diagnostics_2026_in_scope": len(hits),
            "diagnostics_2026_in_func": len(hits) if func else "",
            "first_2026_message": (hits[0][4] if hits else ""),
        })

    # ---------------- write CSVs ----------------
    def write_csv(name, rows):
        if not rows:
            return
        keys = list(rows[0].keys())
        with open(DER / name, "w", newline="", encoding="utf-8") as fh:
            w = csv.DictWriter(fh, fieldnames=keys)
            w.writeheader()
            w.writerows(rows)

    def summary_row(rid):
        return next(r for r in sum_rows if r["run_id"] == rid)

    write_csv("linux74_defconfig_summary.csv", [summary_row("linux74_defconfig")])
    write_csv("linux74_matched_summary.csv", [summary_row("linux74_allmod_matched")])
    write_csv("linux74_class_breakdown.csv", cls_rows)
    write_csv("linux74_subsystem_breakdown.csv", sub_rows)
    write_csv("linux74_subsystem_level2_breakdown.csv", sub2_rows)
    write_csv("linux74_top_files.csv", top_rows)
    write_csv("linux74_message_templates.csv", tmpl_rows)
    write_csv("linux74_severity_ci.csv", sev_ci_rows)
    write_csv("linux74_concentration.csv", conc_rows)
    write_csv("linux74_diagnostics.csv", diag_rows)
    write_csv("linux74_aborted_files.csv", abort_rows)
    write_csv("longitudinal_class_compare.csv", long_rows)
    write_csv("longitudinal_metrics.csv", metrics)
    write_csv("matched_core_compare.csv", matched_rows)
    write_csv("matched_core_files.csv", matched_file_rows)
    write_csv("fate_2012_sites.csv", fate_rows)
    write_csv("fate_summary.csv", fate_summary_rows)
    write_csv("fate_by_class.csv", fate_by_class_rows)
    write_csv("fate_top_files.csv", top_fate_rows)
    write_csv("triage_fate_74.csv", triage_rows)
    write_csv("recheck_determinism.csv", [recheck])

    summary["longitudinal_metrics"] = metrics
    summary["longitudinal_class_compare"] = long_rows
    summary["triage_fate_74"] = triage_rows
    summary["aborted_files"] = abort_rows
    summary["abort_categories"] = abort_cats
    with open(DER / "analysis_summary_linux74.json", "w", encoding="utf-8") as fh:
        json.dump(summary, fh, indent=2, ensure_ascii=False)

    # ---------------- console digest ----------------
    print("== 2026 runs ==")
    for r in sum_rows:
        print(f"  {r['run_id']}: attempted={r['checked_c_files_attempted']} completed={r['checked_c_files_completed']} "
              f"aborted={r['files_smatch_aborted']} raw={r['raw_diagnostics']} distinct={r['distinct_sites']} "
              f"(E{r['distinct_error']}/W{r['distinct_warn']}/I{r['distinct_info']}) "
              f"files_with_diag={r['files_with_diagnostics']} ({r['files_with_diag_pct']}%) "
              f"sites/1k={r['distinct_per_1000_checked']}")
    print("== 2026 defconfig classes ==")
    for r in long_rows:
        print(f"  {r['warning_class']:15s} 2012 {r['n_2012']:4d} ({r['share_2012_pct']}%) -> "
              f"2026 {r['n_2026']:4d} ({r['share_2026_pct']}%) diff {r['diff_pp']:+}pp")
    print("== longitudinal metrics ==")
    for m in metrics:
        print(f"  {m['metric']:38s} {m['value_2012_rc4']} -> {m['value_2026_7_4']} (x{m['ratio_2026_over_2012']})")
    print("== matched core ==", matched_summary)
    print("== fate of 971 v3.3-rc4 sites ==")
    for r in fate_summary_rows:
        print(f"  {r['fate']:28s} {r['sites']:4d} ({r['share_of_971_pct']}%)  recheckable-share {r['share_of_recheckable_pct']}")
    print("== recheck ==", recheck)
    print("== triage fate ==")
    for t in triage_rows:
        print(f"  {t['item_id']:5s} {t['file_2012']} func={t['func']} sites2012={t['sites_in_2012_snapshot']} "
              f"exists74={t['file_exists_74']} func_present={t['func_symbol_present_74']} checked={t['checked_2026']} diag26={t['diagnostics_2026_in_scope']}")


if __name__ == "__main__":
    main()
