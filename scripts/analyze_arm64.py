#!/usr/bin/env python3
"""R5: Linux 7.4 ARM64 (embedded scope) Smatch run + x86_64-vs-ARM64 comparison.

Inputs
------
data/raw/linux74-arm64/   ARM64 run records (see README.md there)
  linux74-arm64-defconfig-smatch.log.gz   ARM64 embedded-scope build, C=1 CHECK=smatch
  linux74-arm64-defconfig-retry.log.gz    single-file retries of the 3 aborted bpf files
  linux74-arm64-defconfig-recheck.log.gz  determinism re-check (C=2) on 3 directories
  config-7.4.0-arm64-defconfig
  smatch-version.txt, toolchain-and-environment.txt
data/raw/linux74/         x86_64 anchor run records (R3/R4, unchanged)

Outputs (data/derived/)
-----------------------
arm64_summary.csv, arm64_class_breakdown.csv, arm64_subsystem_breakdown.csv,
arm64_message_templates.csv, arm64_top_files.csv, arm64_severity_ci.csv,
arm64_concentration.csv, arm64_diagnostics.csv, arm64_aborted_files.csv,
arm64_recheck_determinism.csv, arm64_embedded_dirs.csv,
arm64_vs_x86_summary.csv, arm64_vs_x86_shared_files.csv,
arm64_vs_x86_shared_sites.csv, arm64_vs_x86_group_breakdown.csv,
arm64_checks.csv, analysis_summary_arm64.json

No source tree is needed: every number comes from the raw logs and the config.
The parser grammar, unified classifier, message templating, Wilson CI and Gini
are the same functions used for the x86_64 anchor (analyze_linux74.py), so the
two architectures are aggregated identically.

Usage:  python3 scripts/analyze_arm64.py
"""
from __future__ import annotations

import csv
import gzip
import hashlib
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import analyze_smatch as A  # noqa: E402
import analyze_linux74 as L  # noqa: E402

RAW_A64 = ROOT / "data" / "raw" / "linux74-arm64"
RAW_X86 = ROOT / "data" / "raw" / "linux74"
DER = ROOT / "data" / "derived"

ARM64_LOGS = ["linux74-arm64-defconfig-smatch.log.gz", "linux74-arm64-defconfig-retry.log.gz"]
ARM64_RECHECK = ["linux74-arm64-defconfig-recheck.log.gz"]
X86_LOGS = ["linux74-defconfig-smatch.log.gz", "linux74-defconfig-retry.log.gz"]

# The 15 directories named in the ARM64 kbuild command (plus files kbuild pulled
# in for prepare/scripts, grouped as "other").
GROUP_ORDER = [
    "arch/arm64/kernel", "arch/arm64/mm",
    "mm", "kernel",
    "drivers/clk", "drivers/gpio", "drivers/i2c", "drivers/spi",
    "drivers/mmc", "drivers/pinctrl", "drivers/regulator", "drivers/soc",
    "drivers/tty", "drivers/watchdog", "drivers/dma",
    "other",
]
EMBEDDED_DRIVER_DIRS = [
    "drivers/gpio", "drivers/i2c", "drivers/spi", "drivers/watchdog", "drivers/dma",
    "drivers/mmc", "drivers/regulator", "drivers/clk", "drivers/pinctrl",
    "drivers/soc", "drivers/tty",
]
ARCH64_DIRS = ["arch/arm64/kernel", "arch/arm64/mm"]


def group_of(path: str) -> str:
    for d in GROUP_ORDER:
        if d == "other":
            continue
        if path.startswith(d + "/"):
            return d
    return "other"


def is_shared_file(path: str) -> bool:
    return not (path.startswith("arch/arm64/") or path.startswith("drivers/clk/"))


def open_any(path: Path):
    if path.suffix == ".gz":
        return gzip.open(path, "rt", encoding="utf-8", errors="replace")
    return open(path, "rt", encoding="utf-8", errors="replace")


def load_run(rawdir: Path, log_names):
    """Parse one 2026 run (same grammar/accounting as analyze_linux74.load_run)."""
    recs = []
    check_pos = {}
    abort_pos = {}      # file -> (counter, rc, reason, func)
    parse_errors = []
    n_lines = 0
    pending_reason = None
    for name in log_names:
        for ln in open_any(rawdir / name):
            ln = ln.rstrip("\n")
            n_lines += 1
            m = L.CHECK_RE.match(ln)
            if m:
                check_pos[m.group(1)] = n_lines
                continue
            m = L.DIAG74_RE.match(ln)
            if m:
                recs.append({
                    "file": L.norm_path(m.group("file")), "line": int(m.group("line")),
                    "func": m.group("func"), "sev": m.group("sev"), "msg": m.group("msg"),
                })
                continue
            m = L.PARSE_ERR_RE.match(ln)
            if m:
                parse_errors.append({"file": L.norm_path(m.group("file")), "line": int(m.group("line")),
                                     "func": m.group("func"), "msg": m.group("msg")})
                pending_reason = (m.group("msg"), m.group("func"), L.norm_path(m.group("file")))
                continue
            if ln.strip() == "out of memory":
                pending_reason = ("out of memory (Smatch xalloc)", "", "")
                continue
            m = L.ABORT_RE.match(ln)
            if m:
                toks = m.group(2).split()
                f = L.norm_path(toks[-1]) if toks else ""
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
    return {"logs": list(log_names), "n_lines": n_lines, "raw": recs,
            "attempted": attempted, "completed": completed, "aborted": aborted,
            "abort_pos": abort_pos, "parse_errors": parse_errors}


def abort_category(reason: str) -> str:
    low = reason.lower()
    if "sm_state_counter" in low:
        return "state_guard_oom"
    if "implications after 60 seconds" in low:
        return "implication_60s"
    if "out of memory" in low:
        return "xalloc_oom"
    return "signal"


def write_csv(name, rows):
    if not rows:
        return
    keys = list(rows[0].keys())
    with open(DER / name, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=keys)
        w.writeheader()
        w.writerows(rows)


def pct(a, b):
    return round(100.0 * a / b, 1) if b else 0.0


def main():
    DER.mkdir(parents=True, exist_ok=True)
    summary = {"runs": {}, "files": {}}

    for f in sorted(RAW_A64.iterdir()):
        if f.is_file():
            summary["files"][f.name] = {"bytes": f.stat().st_size,
                                        "sha256": hashlib.sha256(f.read_bytes()).hexdigest()}

    a = load_run(RAW_A64, ARM64_LOGS)
    a_dis = A.dedupe(a["raw"], A.site_key)
    x = load_run(RAW_X86, X86_LOGS)
    x_dis = A.dedupe(x["raw"], A.site_key)

    n_a_completed = len(a["completed"])
    n_a_attempted = len(a["attempted"])
    n_a_aborted = len(a["aborted"])
    raw_a = len(a["raw"])
    tot_a = len(a_dis)
    sev_a = Counter(r["sev"] for r in a_dis)
    sev_x = Counter(r["sev"] for r in x_dis)
    fc_a = Counter(r["file"] for r in a_dis)
    cls_a = Counter(L.classify_r3(r["msg"]) for r in a_dis)

    # ---------------- 1. run summary ----------------
    dup = Counter((r["file"], r["line"]) for r in a["raw"])
    top_dup = dup.most_common(1)[0] if dup else (("", 0), 0)
    summary_row = {
        "run_id": "linux74_arm64_defconfig_embedded_scope", "kernel": "7.4.0", "arch": "arm64",
        "config": "arm64 defconfig (15-directory embedded scope: mm/, kernel/, arch/arm64/{kernel,mm}/, drivers/{gpio,i2c,spi,watchdog,dma,mmc,regulator,clk,pinctrl,soc,tty}/)",
        "log_files": ";".join(a["logs"]),
        "log_lines": a["n_lines"],
        "checked_c_files_attempted": n_a_attempted,
        "checked_c_files_completed": n_a_completed,
        "files_smatch_aborted": n_a_aborted,
        "raw_diagnostics": raw_a, "distinct_sites": tot_a,
        "duplicate_lines": raw_a - tot_a,
        "distinct_error": sev_a.get("error", 0), "distinct_warn": sev_a.get("warn", 0),
        "distinct_info": sev_a.get("info", 0),
        "distinct_file_line": len({(r["file"], r["line"]) for r in a_dis}),
        "distinct_file_func": len({(r["file"], r["func"]) for r in a_dis}),
        "files_with_diagnostics": len(fc_a),
        "files_with_diag_pct": pct(len(fc_a), n_a_completed),
        "distinct_per_1000_checked": round(1000.0 * tot_a / n_a_completed, 1),
        "raw_per_1000_checked": round(1000.0 * raw_a / n_a_completed, 1),
        "top_duplicate_site": f"{top_dup[0][0]}:{top_dup[0][1]}" if dup else "",
        "top_duplicate_count": top_dup[1],
    }
    write_csv("arm64_summary.csv", [summary_row])

    # ---------------- 2. class / severity / concentration ----------------
    cls_rows = []
    by_cls = defaultdict(Counter)
    for r in a_dis:
        by_cls[L.classify_r3(r["msg"])][r["sev"]] += 1
    for cls in L.CLASS_ORDER:
        c = by_cls.get(cls, Counter())
        n = sum(c.values())
        cls_rows.append({"run_id": summary_row["run_id"], "warning_class": cls,
                         "label": L.CLASS_LABELS[cls], "total": n,
                         "error": c.get("error", 0), "warn": c.get("warn", 0), "info": c.get("info", 0),
                         "share_pct": pct(n, tot_a)})
    write_csv("arm64_class_breakdown.csv", cls_rows)

    sev_rows = []
    for sev in ("error", "warn", "info"):
        k = sev_a.get(sev, 0)
        lo, hi = L.wilson(k, tot_a)
        sev_rows.append({"run_id": summary_row["run_id"], "severity": sev, "count": k, "total": tot_a,
                         "pct": pct(k, tot_a), "ci95_low_pct": round(100.0 * lo, 1),
                         "ci95_high_pct": round(100.0 * hi, 1)})
    write_csv("arm64_severity_ci.csv", sev_rows)

    sc_a = Counter(A.subsystem(r["file"]) for r in a_dis)
    sub_rows = [{"run_id": summary_row["run_id"], "subsystem": s, "distinct": n,
                 "share_pct": pct(n, tot_a)} for s, n in sc_a.most_common()]
    write_csv("arm64_subsystem_breakdown.csv", sub_rows)

    tmpl = Counter(L.template(r["msg"]) for r in a_dis)
    tsev = defaultdict(Counter)
    for r in a_dis:
        tsev[L.template(r["msg"])][r["sev"]] += 1
    tmpl_rows = [{"run_id": summary_row["run_id"], "template": t, "distinct": n,
                  "error": tsev[t].get("error", 0), "warn": tsev[t].get("warn", 0),
                  "info": tsev[t].get("info", 0)}
                 for t, n in tmpl.most_common()]
    write_csv("arm64_message_templates.csv", tmpl_rows)

    top_rows = []
    for i, (fp, n) in enumerate(fc_a.most_common(15), 1):
        sub_rows_f = [r for r in a_dis if r["file"] == fp]
        tcls = Counter(L.classify_r3(r["msg"]) for r in sub_rows_f).most_common(1)[0][0]
        top_rows.append({"rank": i, "file": fp, "distinct": n, "share_pct": pct(n, tot_a),
                         "group": group_of(fp), "dominant_class": tcls,
                         "aborted_file": int(fp in a["aborted"])})
    write_csv("arm64_top_files.csv", top_rows)

    conc_rows = []
    for level, vals, ctr, topk in (("file", list(fc_a.values()), fc_a, 10),
                                   ("subsystem", list(sc_a.values()), sc_a, 3)):
        conc_rows.append({
            "run_id": summary_row["run_id"], "level": level, "units": len(vals), "total": tot_a,
            "gini": round(L.gini(vals), 3),
            "top1_share_pct": pct(max(vals), tot_a) if vals else 0.0,
            "topk": topk,
            "topk_share_pct": pct(sum(n for _, n in ctr.most_common(topk)), tot_a),
        })
    write_csv("arm64_concentration.csv", conc_rows)

    diag_rows = [{"run_id": summary_row["run_id"], "file": r["file"], "line": r["line"],
                  "func": r["func"], "severity": r["sev"], "message": r["msg"],
                  "warning_class": L.classify_r3(r["msg"]), "subsystem": A.subsystem(r["file"]),
                  "group": group_of(r["file"])} for r in a_dis]
    write_csv("arm64_diagnostics.csv", diag_rows)

    abort_rows = []
    for f in sorted(a["aborted"]):
        _, rc, reason, func = a["abort_pos"][f]
        abort_rows.append({"run_id": summary_row["run_id"], "file": f, "rc": rc,
                           "abort_function": func, "abort_category": abort_category(reason),
                           "abort_reason": reason})
    write_csv("arm64_aborted_files.csv", abort_rows)

    # ---------------- 3. determinism re-check ----------------
    rech = load_run(RAW_A64, ARM64_RECHECK)
    rech_dis = A.dedupe(rech["raw"], A.site_key)
    first_keys = set(A.site_key(r) for r in a["raw"])
    rech_keys = set(A.site_key(r) for r in rech_dis)
    rech_files = set(rech["attempted"])
    first_in_rech = set(A.site_key(r) for r in a["raw"] if r["file"] in rech_files)
    recheck_row = {
        "run_id": "linux74_arm64_defconfig_recheck",
        "files_rechecked": len(rech_files),
        "files_pct_of_completed": pct(len(rech_files), n_a_completed),
        "aborted_in_recheck": len(rech["aborted"]),
        "raw_diagnostics": len(rech["raw"]),
        "distinct_sites": len(rech_dis),
        "distinct_sites_pct_of_first_pass": pct(len(rech_dis), tot_a),
        "distinct_sites_identical_in_first_pass": sum(1 for k in rech_keys if k in first_keys),
        "distinct_sites_missing_in_first_pass": sum(1 for k in rech_keys if k not in first_keys),
        "c_file_sites_first_pass_in_rechecked_files": len(first_in_rech),
        "c_file_sites_first_pass_missing_in_recheck": sum(1 for k in first_in_rech if k not in rech_keys),
        "persist_pct": pct(sum(1 for k in rech_keys if k in first_keys), len(rech_keys)),
    }
    write_csv("arm64_recheck_determinism.csv", [recheck_row])

    # ---------------- 4. per-directory (embedded subsystem) table ----------------
    all_attempted_files = a["attempted"]
    all_completed_files = a["completed"]
    dir_rows = []
    for g in GROUP_ORDER:
        gf_att = {f for f in all_attempted_files if group_of(f) == g}
        if not gf_att:
            continue
        gf_comp = {f for f in all_completed_files if group_of(f) == g}
        gf_ab = {f for f in a["aborted"] if group_of(f) == g}
        gdis = [r for r in a_dis if group_of(r["file"]) == g]
        gsev = Counter(r["sev"] for r in gdis)
        gcls = Counter(L.classify_r3(r["msg"]) for r in gdis)
        gtmpl = Counter(L.template(r["msg"]) for r in gdis).most_common(1)
        dir_rows.append({
            "group": g, "is_embedded_driver_dir": int(g in EMBEDDED_DRIVER_DIRS),
            "is_arch64_specific": int(g in ARCH64_DIRS),
            "files_attempted": len(gf_att), "files_completed": len(gf_comp),
            "files_aborted": len(gf_ab),
            "distinct_sites": len(gdis), "error": gsev.get("error", 0), "warn": gsev.get("warn", 0),
            "info": gsev.get("info", 0),
            "error_share_pct": pct(gsev.get("error", 0), len(gdis)),
            "sites_per_1000_completed": (round(1000.0 * len(gdis) / len(gf_comp), 1)
                                         if gf_comp and g != "other" else ""),
            "files_with_diag": len({r["file"] for r in gdis}),
            "files_with_diag_pct": pct(len({r["file"] for r in gdis}), len(gf_comp)),
            "share_of_scope_sites_pct": pct(len(gdis), tot_a),
            "dominant_class": (gcls.most_common(1)[0][0] if gcls else ""),
            "top_template": (gtmpl[0][0] if gtmpl else ""),
            "top_template_n": (gtmpl[0][1] if gtmpl else 0),
        })
    write_csv("arm64_embedded_dirs.csv", dir_rows)

    # ---------------- 5. x86_64 vs ARM64 ----------------
    shared = x["completed"] & a["completed"]
    x_only_completed = x["completed"] - a["attempted"]
    a_only_completed = a["completed"] - x["attempted"]
    x_not_shared = a["attempted"] - x["attempted"]  # ARM64-attempted files outside x86 scope

    xs = [r for r in x_dis if r["file"] in shared]
    as_ = [r for r in a_dis if r["file"] in shared]
    kx = set(A.site_key(r) for r in xs)
    ka = set(A.site_key(r) for r in as_)
    both = kx & ka
    x_only_s = kx - ka
    a_only_s = ka - kx
    # same (file, line, function) but a different severity/message
    ff_x = {(r[0], r[1], r[2]): r for r in kx}
    ff_a = {(r[0], r[1], r[2]): r for r in ka}
    ff_both = set(ff_x) & set(ff_a)

    def classify_divergence(k, other_keys):
        """Label an arch-only site relative to the other arch's sites in the same file/func."""
        file_, _line, func_ = k[0], k[1], k[2]
        if any(kk[0] == file_ and kk[2] == func_ for kk in other_keys):
            return "same_func_diff_site"
        if any(kk[0] == file_ for kk in other_keys):
            return "same_file_other_func"
        return "file_clean_other_arch"

    shared_site_rows = []
    for r in xs + [q for q in as_ if A.site_key(q) not in kx]:
        k = A.site_key(r)
        shared_site_rows.append({
            "file": r["file"], "line": r["line"], "func": r["func"], "severity": r["sev"],
            "message": r["msg"], "warning_class": L.classify_r3(r["msg"]),
            "in_x86_64": int(k in kx), "in_arm64": int(k in ka),
            "identical_both": int(k in kx and k in ka),
            "group": group_of(r["file"]),
        })
    shared_site_rows.sort(key=lambda d: (d["file"], d["line"], d["func"], d["message"]))
    write_csv("arm64_vs_x86_shared_sites.csv", shared_site_rows)

    shared_files_rows = []
    for f in sorted(shared):
        fx = set(A.site_key(r) for r in xs if r["file"] == f)
        fa = set(A.site_key(r) for r in as_ if r["file"] == f)
        shared_files_rows.append({
            "file": f, "subsystem": A.subsystem(f), "group": group_of(f),
            "sites_x86_64": len(fx), "sites_arm64": len(fa),
            "identical_sites": len(fx & fa),
            "x86_64_only_sites": len(fx - fa), "arm64_only_sites": len(fa - fx),
        })
    write_csv("arm64_vs_x86_shared_files.csv", shared_files_rows)

    # per-group comparison (which ARM64 groups also exist in the x86_64 build)
    grp_rows = []
    for g in GROUP_ORDER:
        gf = {f for f in a["completed"] if group_of(f) == g}
        gdis = [r for r in a_dis if group_of(r["file"]) == g]
        if not gf and not gdis:
            continue
        in_x = gf & x["completed"]
        a_only = gf - x["attempted"]
        g_shared_dis = [r for r in gdis if r["file"] in in_x]
        g_aonly_dis = [r for r in gdis if r["file"] in a_only]
        x_on_shared = [r for r in x_dis if r["file"] in in_x]
        grp_rows.append({
            "group": g,
            "arm64_files_completed": len(gf),
            "also_in_x86_64_defconfig": len(in_x),
            "arm64_only_files": len(a_only),
            "arm64_sites_attributed": len(gdis),
            "arm64_sites_on_shared_files": len(g_shared_dis),
            "x86_64_sites_on_shared_files": len(x_on_shared),
            "arm64_sites_on_arm64_only_files": len(g_aonly_dis),
            "arm64_rate_shared_per_1k": round(1000.0 * len(g_shared_dis) / len(in_x), 1) if in_x else "",
            "arm64_rate_arm64_only_per_1k": round(1000.0 * len(g_aonly_dis) / len(a_only), 1) if (a_only and g != "other") else "",
        })
    write_csv("arm64_vs_x86_group_breakdown.csv", grp_rows)

    # embedded drivers / arch64 / arm64-only aggregates
    emb_files = {f for f in a["completed"] if group_of(f) in EMBEDDED_DRIVER_DIRS}
    emb_dis = [r for r in a_dis if r["file"] in emb_files]
    emb_cls = Counter(L.classify_r3(r["msg"]) for r in emb_dis)
    emb_sev = Counter(r["sev"] for r in emb_dis)
    arch_files = {f for f in a["completed"] if group_of(f) in ARCH64_DIRS}
    arch_dis = [r for r in a_dis if r["file"] in arch_files]
    aonly_dis = [r for r in a_dis if r["file"] in a_only_completed]

    # divergence category counts
    div_x = Counter(classify_divergence(k, ka) for k in x_only_s)
    div_a = Counter(classify_divergence(k, kx) for k in a_only_s)

    union_sites = len(kx | ka)
    vs_rows = [
        ("x86_64_completed_files", len(x["completed"])),
        ("arm64_completed_files", n_a_completed),
        ("shared_completed_files", len(shared)),
        ("arm64_only_completed_files", len(a_only_completed)),
        ("x86_64_only_completed_files", len(x_only_completed)),
        ("arm64_scope_fraction_of_x86_64_files_pct", pct(n_a_completed, len(x["completed"]))),
        ("shared_file_sites_x86_64", len(xs)),
        ("shared_file_sites_arm64", len(as_)),
        ("shared_file_rate_x86_64_per_1k", round(1000.0 * len(xs) / len(shared), 1)),
        ("shared_file_rate_arm64_per_1k", round(1000.0 * len(as_) / len(shared), 1)),
        ("shared_file_identical_sites", len(both)),
        ("shared_file_identical_pct_of_union", pct(len(both), union_sites)),
        ("shared_file_identical_pct_of_x86_64_sites", pct(len(both), len(kx))),
        ("shared_file_identical_pct_of_arm64_sites", pct(len(both), len(ka))),
        ("shared_file_union_sites", union_sites),
        ("shared_file_x86_64_only_sites", len(x_only_s)),
        ("shared_file_arm64_only_sites", len(a_only_s)),
        ("shared_file_same_file_line_func", len(ff_both)),
        ("shared_file_same_flf_message_differs", len(set(ff_x) & set(ff_a)) - len(both)),
        ("shared_file_files_with_site_x86_64", len({r["file"] for r in xs})),
        ("shared_file_files_with_site_arm64", len({r["file"] for r in as_})),
        ("arm64_only_files_sites", len(aonly_dis)),
        ("arm64_only_files_rate_per_1k", round(1000.0 * len(aonly_dis) / len(a_only_completed), 1)),
        ("embedded_driver_dirs_files_completed", len(emb_files)),
        ("embedded_driver_dirs_sites", len(emb_dis)),
        ("embedded_driver_dirs_rate_per_1k", round(1000.0 * len(emb_dis) / len(emb_files), 1)),
        ("embedded_driver_dirs_error_pct", pct(emb_sev.get("error", 0), len(emb_dis))),
        ("embedded_driver_dirs_dead_code_pct", pct(emb_cls.get("dead_code", 0), len(emb_dis))),
        ("embedded_driver_dirs_logic_other_pct", pct(emb_cls.get("logic_other", 0), len(emb_dis))),
        ("arch64_files_completed", len(arch_files)),
        ("arch64_sites", len(arch_dis)),
        ("arch64_rate_per_1k", round(1000.0 * len(arch_dis) / len(arch_files), 1)),
        ("shared_divergence_x86_64_only_same_func_diff_site", div_x.get("same_func_diff_site", 0)),
        ("shared_divergence_x86_64_only_same_file_other_func", div_x.get("same_file_other_func", 0)),
        ("shared_divergence_x86_64_only_file_clean_in_arm64", div_x.get("file_clean_other_arch", 0)),
        ("shared_divergence_arm64_only_same_func_diff_site", div_a.get("same_func_diff_site", 0)),
        ("shared_divergence_arm64_only_same_file_other_func", div_a.get("same_file_other_func", 0)),
        ("shared_divergence_arm64_only_file_clean_in_x86_64", div_a.get("file_clean_other_arch", 0)),
    ]
    write_csv("arm64_vs_x86_summary.csv", [{"metric": k, "value": v} for k, v in vs_rows])

    # ---------------- 6. checks (asserted in scripts/test_parser.py) ----------------
    cfg_lines = (RAW_A64 / "config-7.4.0-arm64-defconfig").read_text(
        encoding="utf-8", errors="replace").splitlines()
    import re as _re
    cfg_y = sum(1 for ln in cfg_lines if _re.match(r"^CONFIG_[A-Za-z0-9_]+=y$", ln))
    cfg_m = sum(1 for ln in cfg_lines if _re.match(r"^CONFIG_[A-Za-z0-9_]+=m$", ln))
    cfg_n = sum(1 for ln in cfg_lines if ln.endswith(" is not set"))

    checks = [
        ("config_arm64_y", cfg_y), ("config_arm64_m", cfg_m), ("config_arm64_not_set", cfg_n),
        ("arm64_attempted", n_a_attempted), ("arm64_completed", n_a_completed),
        ("arm64_aborted", n_a_aborted), ("arm64_raw_lines", raw_a), ("arm64_distinct_sites", tot_a),
        ("arm64_duplicates_removed", raw_a - tot_a),
        ("arm64_error", sev_a.get("error", 0)), ("arm64_warn", sev_a.get("warn", 0)),
        ("arm64_info", sev_a.get("info", 0)),
        ("arm64_files_with_diag", len(fc_a)),
        ("arm64_files_with_diag_pct", pct(len(fc_a), n_a_completed)),
        ("arm64_rate_per_1k", round(1000.0 * tot_a / n_a_completed, 1)),
        ("arm64_templates", len(tmpl)),
        ("arm64_recheck_files", len(rech_files)), ("arm64_recheck_sites", len(rech_dis)),
        ("arm64_recheck_identical", recheck_row["distinct_sites_identical_in_first_pass"]),
        ("arm64_recheck_persist_pct", recheck_row["persist_pct"]),
        ("arm64_recheck_missing_in_recheck", recheck_row["c_file_sites_first_pass_missing_in_recheck"]),
        ("shared_files", len(shared)), ("arm64_only_files", len(a_only_completed)),
        ("x86_64_only_files", len(x_only_completed)),
        ("shared_sites_x86_64", len(xs)), ("shared_sites_arm64", len(as_)),
        ("shared_identical_sites", len(both)),
        ("shared_identical_pct_of_union", pct(len(both), union_sites)),
        ("shared_x86_64_only_sites", len(x_only_s)), ("shared_arm64_only_sites", len(a_only_s)),
        ("embedded_driver_files", len(emb_files)), ("embedded_driver_sites", len(emb_dis)),
        ("embedded_driver_rate_per_1k", round(1000.0 * len(emb_dis) / len(emb_files), 1)),
        ("arch64_files", len(arch_files)), ("arch64_sites", len(arch_dis)),
        ("arm64_only_files_sites", len(aonly_dis)),
        ("arm64_only_rate_per_1k", round(1000.0 * len(aonly_dis) / len(a_only_completed), 1)),
    ]
    write_csv("arm64_checks.csv", [{"metric": k, "value": v} for k, v in checks])

    # ---------------- 7. JSON summary ----------------
    summary["runs"]["linux74_arm64_defconfig"] = {
        "attempted": n_a_attempted, "completed": n_a_completed, "aborted": n_a_aborted,
        "raw_diagnostics": raw_a, "distinct_sites": tot_a, "duplicates": raw_a - tot_a,
        "severity": dict(sev_a), "classes": {c: cls_a.get(c, 0) for c in L.CLASS_ORDER},
        "files_with_diagnostics": len(fc_a), "templates": len(tmpl),
    }
    summary["recheck"] = recheck_row
    summary["embedded_dirs"] = dir_rows
    summary["vs_x86"] = dict(vs_rows)
    summary["x86_64_anchor"] = {"completed": len(x["completed"]), "attempted": len(x["attempted"]),
                                "distinct_sites": len(x_dis), "severity": dict(sev_x)}
    summary["aborted_files"] = abort_rows
    with open(DER / "analysis_summary_arm64.json", "w", encoding="utf-8") as fh:
        json.dump(summary, fh, indent=2, ensure_ascii=False)

    # ---------------- console digest ----------------
    print("== ARM64 run ==")
    print("  attempted=%d completed=%d aborted=%d raw=%d distinct=%d (E%d/W%d/I%d) files_with=%d rate=%.1f/1k templates=%d"
          % (n_a_attempted, n_a_completed, n_a_aborted, raw_a, tot_a,
             sev_a.get("error", 0), sev_a.get("warn", 0), sev_a.get("info", 0),
             len(fc_a), summary_row["distinct_per_1000_checked"], len(tmpl)))
    print("  aborted:", [(r["file"], r["abort_category"], r["abort_reason"][:60]) for r in abort_rows])
    print("  classes:", dict(cls_a))
    print("== recheck ==", recheck_row)
    print("== ARM64 by directory ==")
    for r in dir_rows:
        print("  %-22s att=%4d comp=%4d ab=%d sites=%3d rate=%s err=%5.1f%% top=%.60s"
              % (r["group"], r["files_attempted"], r["files_completed"], r["files_aborted"],
                 r["distinct_sites"], r["sites_per_1000_completed"], r["error_share_pct"], r["top_template"]))
    print("== x86_64 vs ARM64 ==")
    for k, v in vs_rows:
        print("  %-55s %s" % (k, v))


if __name__ == "__main__":
    main()
