#!/usr/bin/env python3
"""Reproducible parser and statistics generator for the archived Smatch logs.

Input : data/raw/  (11 files, byte-identical to the source archive; see SHA256SUMS)
Output: data/derived/  (CSV + JSON tables used by paper/main.tex and figures/)

Every number in the manuscript is produced by this script from the raw logs.
No value is typed by hand.

Usage:
    python3 scripts/analyze_smatch.py [--raw data/raw] [--out data/derived]
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
import re
from collections import Counter, defaultdict
from pathlib import Path

# --------------------------------------------------------------------------
# Archive inventory (file names are the primary keys used throughout)
# --------------------------------------------------------------------------
SNAPSHOTS = [
    # id,                      filename,                              label,          date
    ("rc1_0201", "smatch-enable-3.3.rc1.20120201.txt", "v3.3-rc1", "2012-02-01"),
    ("rc1_0203", "smatch-enable-3.3.rc1.20120203.txt", "v3.3-rc1", "2012-02-03"),
    ("rc4_0221", "smatch-enable-3.3.rc4.20120221.txt", "v3.3-rc4", "2012-02-21"),
]
BASELINES = [
    ("base_rc1_0131", "smatch-disable-3.3.rc1-20120131.txt", "v3.3-rc1", "2012-01-31"),
    ("base_rc3_0223", "smatch-disable-3.3.0.rc3-20120223.txt", "v3.3.0-rc3", "2012-02-23"),
]
PATCH_NOTES = [
    ("smatch-kernel-patch-note-20120208.txt", "2012-02-08"),
    ("smatch-kernel-patch-note-20120221.txt", "2012-02-21"),
]
CONFIG_FILE = "config-3.3.rc2-smatch-20120203"

# Smatch diagnostic line:
#   path/file.c +123 function(45) error: message
# (smatch --full-path emits absolute paths for headers; normalize them.)
DIAG_RE = re.compile(
    r"^(?P<file>\S+) \+(?P<line>\d+) (?P<func>\S+)\((?P<fnline>\d+)\) "
    r"(?P<sev>error|warn|info): (?P<msg>.*)$"
)

# GCC warning line (baseline log):  file.c:123: warning: message  (or :col:)
GCC_RE = re.compile(r"^(?P<file>[^:\s]+):(?P<line>\d+):(?:\d+:)? warning: (?P<msg>.*)$")

CHECK_C_RE = re.compile(r"^\s+CHECK\s+(\S+\.c)\s*$")

# Warning-class taxonomy, applied to the raw Smatch message text (in order).
CLASS_RULES = [
    ("null_deref", [
        "potential null derefence",
        "could be null",
        "dereferenced before check",
    ]),
    ("uninitialized", ["derefencing uninitialized"]),
    ("bounds", [
        "buffer overflow",
        "testing array offset",
        "strcpy()",
        "snprintf()",
        "can't fit into",
    ]),
    ("memory_leak", ["memory leak", "may leak"]),
    ("dead_code", ["unreachable code", "loop could be replaced", "never enter this loop"]),
    ("lock_imbalance", ["unbalanced"]),
]
CLASS_LABELS = {
    "null_deref": "Null-pointer dereference",
    "dead_code": "Dead-code information",
    "bounds": "Buffer / array bounds",
    "uninitialized": "Uninitialized variable",
    "logic_other": "Logic / other",
    "memory_leak": "Memory leak",
    "lock_imbalance": "Lock imbalance",
}
# Order used in tables/figures (by size in the rc4 snapshot).
CLASS_ORDER = ["null_deref", "dead_code", "bounds", "uninitialized", "logic_other",
               "memory_leak", "lock_imbalance"]

SUBSYSTEM_ORDER = ["drivers", "net", "fs", "kernel", "sound", "arch", "mm",
                   "security", "crypto", "lib", "block", "include", "init", "ipc"]


def message_template(msg: str) -> str:
    """Normalize a Smatch message to a template for counting message kinds."""
    m = re.sub(r"'(?:[^']|'')*'", "'X'", msg)
    m = re.sub(r"\(see line \d+\)", "(see line N)", m)
    m = re.sub(r"\b\d+\b", "N", m)
    return m


def classify(msg: str) -> str:
    low = msg.lower()
    for cls, needles in CLASS_RULES:
        if any(n in low for n in needles):
            return cls
    return "logic_other"


def normalize_path(p: str) -> str:
    """Strip the build-tree prefix so the path is kernel-relative."""
    p = p.replace("/opt/linux-lkml/", "")
    while "//" in p:
        p = p.replace("//", "/")
    return p.lstrip("/")


def subsystem(path: str) -> str:
    return path.split("/", 1)[0]


def read_lines(path: Path):
    return path.read_text(encoding="utf-8", errors="replace").splitlines()


def parse_smatch_log(path: Path):
    """Return (records, checked_c_files, n_lines)."""
    lines = read_lines(path)
    recs = []
    checked = []
    for ln in lines:
        m = DIAG_RE.match(ln.rstrip())
        if m:
            recs.append({
                "file": normalize_path(m.group("file")),
                "line": int(m.group("line")),
                "func": m.group("func"),
                "fnline": int(m.group("fnline")),
                "sev": m.group("sev"),
                "msg": m.group("msg"),
            })
        mc = CHECK_C_RE.match(ln)
        if mc:
            checked.append(mc.group(1))
    return recs, checked, len(lines)


def site_key(r):
    return (r["file"], r["line"], r["func"], r["sev"], r["msg"])


def relaxed_key(r):
    """Function-level identity: ignore line drift and the line referenced in
    '(see line N)' messages."""
    msg = re.sub(r"\(see line \d+\)", "(see line N)", r["msg"])
    return (r["file"], r["func"], r["sev"], msg)


def dedupe(recs, keyfn):
    seen = set()
    out = []
    for r in recs:
        k = keyfn(r)
        if k not in seen:
            seen.add(k)
            out.append(r)
    return out


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    h.update(path.read_bytes())
    return h.hexdigest()


def parse_baseline(path: Path):
    lines = read_lines(path)
    actions = Counter()
    gcc = []
    times = []
    for ln in lines:
        m = GCC_RE.match(ln)
        if m:
            gcc.append({
                "file": normalize_path(m.group("file")),
                "line": int(m.group("line")),
                "msg": m.group("msg"),
            })
            continue
        s = ln.strip()
        if s:
            tok = s.split()[0]
            if re.fullmatch(r"[A-Z0-9]+", tok):
                actions[tok] += 1
        mr = re.match(r"^real\t(\d+)m([\d.]+)s$", ln)
        if mr:
            times.append({"real_s": int(mr.group(1)) * 60 + float(mr.group(2))})
    # attach user/sys to each 'real' block in order
    blocks = []
    cur = {}
    for ln in lines:
        mm = re.match(r"^(real|user|sys)\t(\d+)m([\d.]+)s$", ln)
        if mm:
            cur[mm.group(1)] = int(mm.group(2)) * 60 + float(mm.group(3))
            if mm.group(1) == "sys":
                blocks.append(dict(cur))
                cur = {}
    start = end = None
    for ln in lines:
        ms = re.search(r"Start time:\s*(.+)$", ln)
        if ms:
            start = ms.group(1).strip()
        me = re.search(r"End\s+time:\s*(.+)$", ln)
        if me:
            end = me.group(1).strip()
    return {
        "n_lines": len(lines),
        "actions": dict(actions),
        "cc_invocations": actions.get("CC", 0),
        "check_lines": sum(1 for l in lines if l.lstrip().startswith("CHECK")),
        "gcc_warnings": gcc,
        "timing_blocks": blocks,
        "start_time": start,
        "end_time": end,
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--raw", default=str(Path(__file__).resolve().parent.parent / "data" / "raw"))
    ap.add_argument("--out", default=str(Path(__file__).resolve().parent.parent / "data" / "derived"))
    args = ap.parse_args()
    raw = Path(args.raw)
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)

    summary = {"source_files": {}, "snapshots": [], "baselines": [], "comparisons": {}}
    for f in sorted(raw.iterdir()):
        if f.is_file():
            summary["source_files"][f.name] = {"bytes": f.stat().st_size, "sha256": sha256(f)}

    # ---------------- Smatch snapshots ----------------
    snap = {}
    snap_rows = []
    class_rows = []
    sub_rows = []
    sub2_rows = []
    top_file_rows = []
    tmpl_rows = []

    for sid, fname, label, date in SNAPSHOTS:
        recs, checked, nlines = parse_smatch_log(raw / fname)
        dis = dedupe(recs, site_key)
        dup_counter = Counter((r["file"], r["line"]) for r in recs)
        top_dup = dup_counter.most_common(1)[0]
        snap[sid] = {"raw": recs, "distinct": dis, "checked": checked}
        sev_raw = Counter(r["sev"] for r in recs)
        sev_dis = Counter(r["sev"] for r in dis)
        files_with = len({r["file"] for r in dis})
        snap_rows.append({
            "snapshot_id": sid, "file": fname, "kernel_label": label, "date": date,
            "log_lines": nlines,
            "checked_c_files": len(set(checked)),
            "check_invocations": len(checked),
            "raw_diagnostics": len(recs),
            "distinct_sites": len(dis),
            "duplicate_lines": len(recs) - len(dis),
            "raw_error": sev_raw.get("error", 0), "raw_warn": sev_raw.get("warn", 0),
            "raw_info": sev_raw.get("info", 0),
            "distinct_error": sev_dis.get("error", 0),
            "distinct_warn": sev_dis.get("warn", 0), "distinct_info": sev_dis.get("info", 0),
            "distinct_file_line": len({(r["file"], r["line"]) for r in dis}),
            "distinct_file_func": len({(r["file"], r["func"]) for r in dis}),
            "files_with_diagnostics": files_with,
            "files_with_diag_pct": round(100.0 * files_with / len(set(checked)), 1),
            "distinct_per_1000_checked": round(1000.0 * len(dis) / len(set(checked)), 1),
            "raw_per_1000_checked": round(1000.0 * len(recs) / len(set(checked)), 1),
            "top_duplicate_site": f"{top_dup[0][0]}:{top_dup[0][1]}",
            "top_duplicate_count": top_dup[1],
        })

        # class breakdown (distinct sites)
        by_cls = defaultdict(Counter)
        for r in dis:
            by_cls[classify(r["msg"])][r["sev"]] += 1
        tot = len(dis)
        for cls in CLASS_ORDER:
            c = by_cls.get(cls, Counter())
            n = sum(c.values())
            class_rows.append({
                "snapshot_id": sid, "warning_class": cls, "label": CLASS_LABELS[cls],
                "total": n, "error": c.get("error", 0), "warn": c.get("warn", 0),
                "info": c.get("info", 0), "share_pct": round(100.0 * n / tot, 1),
            })

        # subsystem breakdown
        sc = Counter(subsystem(r["file"]) for r in dis)
        for sub in SUBSYSTEM_ORDER:
            if sc.get(sub):
                sub_rows.append({"snapshot_id": sid, "subsystem": sub, "distinct": sc[sub],
                                 "share_pct": round(100.0 * sc[sub] / tot, 1)})
        for sub, n in sc.items():
            if sub not in SUBSYSTEM_ORDER:
                sub_rows.append({"snapshot_id": sid, "subsystem": sub, "distinct": n,
                                 "share_pct": round(100.0 * n / tot, 1)})
        # level-2 breakdown (e.g. drivers/scsi)
        def level2(p):
            parts = p.split("/")
            return "/".join(parts[:2]) if len(parts) > 2 else parts[0]
        for sub2, n in Counter(level2(r["file"]) for r in dis).most_common(12):
            sub2_rows.append({"snapshot_id": sid, "subsystem_level2": sub2, "distinct": n,
                              "share_pct": round(100.0 * n / tot, 1)})

        # top files
        fc = Counter(r["file"] for r in dis)
        for fpath, n in fc.most_common(10):
            top_file_rows.append({"snapshot_id": sid, "file": fpath, "distinct": n})

        # message templates (distinct sites)
        tc = Counter(message_template(r["msg"]) for r in dis)
        tsev = defaultdict(Counter)
        for r in dis:
            tsev[message_template(r["msg"])][r["sev"]] += 1
        for t, n in tc.most_common():
            tmpl_rows.append({"snapshot_id": sid, "template": t, "distinct": n,
                              "error": tsev[t].get("error", 0), "warn": tsev[t].get("warn", 0),
                              "info": tsev[t].get("info", 0)})

        summary["snapshots"].append({k: v for k, v in snap_rows[-1].items()})

    # ---------------- snapshot comparisons ----------------
    ids = [s[0] for s in SNAPSHOTS]
    def sets(sid, kind):
        recs = snap[sid]["distinct"]
        return {site_key(r) if kind == "exact" else relaxed_key(r) for r in recs}

    comp_rows = []
    for a, b in [(ids[0], ids[1]), (ids[1], ids[2]), (ids[0], ids[2])]:
        for kind in ("exact", "relaxed"):
            A, B = sets(a, kind), sets(b, kind)
            comp_rows.append({
                "pair": f"{a}->{b}", "from": a, "to": b, "matching": kind,
                "from_n": len(A), "to_n": len(B),
                "common": len(A & B), "disappeared": len(A - B), "new": len(B - A),
                "persist_pct": round(100.0 * len(A & B) / len(A), 2),
            })
            summary["comparisons"][f"{a}->{b}:{kind}"] = {
                "from_n": len(A), "to_n": len(B), "common": len(A & B),
                "disappeared": len(A - B), "new": len(B - A),
                "disappeared_items": sorted(" | ".join(map(str, x)) for x in (A - B)),
                "new_items": sorted(" | ".join(map(str, x)) for x in (B - A)),
            }
    # three-way persistence (relaxed + exact)
    for kind in ("exact", "relaxed"):
        X, Y, Z = sets(ids[0], kind), sets(ids[1], kind), sets(ids[2], kind)
        summary["comparisons"][f"three_way:{kind}"] = {
            "n_first": len(X), "n_mid": len(Y), "n_last": len(Z),
            "all_three": len(X & Y & Z),
            "only_first": len(X - Y - Z), "only_mid": len(Y - X - Z), "only_last": len(Z - X - Y),
            "first_and_last_not_mid": len((X & Z) - Y),
            "at_least_two": len((X & Y) | (X & Z) | (Y & Z)),
            "persist_pct_of_first": round(100.0 * len(X & Y & Z) / len(X), 1),
        }

    # ---------------- statistical rigor: Wilson CIs, concentration, per-class persistence -------------
    def wilson(k, n, z=1.959963984540054):
        """Wilson score 95% confidence interval for k successes in n trials."""
        if n == 0:
            return (0.0, 0.0)
        p = k / n
        den = 1.0 + z * z / n
        centre = (p + z * z / (2 * n)) / den
        half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
        return (max(0.0, centre - half), min(1.0, centre + half))

    def gini(values):
        """Gini coefficient of a positive count distribution (0 = equal, 1 = concentrated)."""
        a = sorted(float(v) for v in values if v > 0)
        n = len(a)
        s = sum(a)
        if n == 0 or s == 0:
            return 0.0
        cum = sum((2 * i - n - 1) * v for i, v in enumerate(a, 1))
        return cum / (n * s)

    sev_ci_rows = []
    conc_rows = []
    for sid, fname, label, date in SNAPSHOTS:
        dis = snap[sid]["distinct"]
        tot = len(dis)
        for sev in ("error", "warn", "info"):
            k = sum(1 for r in dis if r["sev"] == sev)
            lo, hi = wilson(k, tot)
            sev_ci_rows.append({"snapshot_id": sid, "severity": sev, "count": k, "total": tot,
                                "pct": round(100.0 * k / tot, 1),
                                "ci95_low_pct": round(100.0 * lo, 1),
                                "ci95_high_pct": round(100.0 * hi, 1)})
        fc = Counter(r["file"] for r in dis)
        fvals = list(fc.values())
        sc = Counter(subsystem(r["file"]) for r in dis)
        svals = list(sc.values())
        conc_rows.append({"snapshot_id": sid, "level": "file", "units": len(fvals), "total": tot,
                          "gini": round(gini(fvals), 3),
                          "top1_share_pct": round(100.0 * max(fvals) / tot, 1),
                          "topk": 10,
                          "topk_share_pct": round(100.0 * sum(n for _, n in fc.most_common(10)) / tot, 1)})
        conc_rows.append({"snapshot_id": sid, "level": "subsystem", "units": len(svals), "total": tot,
                          "gini": round(gini(svals), 3),
                          "top1_share_pct": round(100.0 * max(svals) / tot, 1),
                          "topk": 3,
                          "topk_share_pct": round(100.0 * sum(n for _, n in sc.most_common(3)) / tot, 1)})

    # per-class persistence (function-level, three-way and first-to-last)
    Xr, Yr, Zr = sets(ids[0], "relaxed"), sets(ids[1], "relaxed"), sets(ids[2], "relaxed")
    cls_first = defaultdict(lambda: [0, 0, 0])
    for k in Xr:
        c = classify(k[3])
        cls_first[c][0] += 1
        if k in Yr and k in Zr:
            cls_first[c][1] += 1
        if k in Zr:
            cls_first[c][2] += 1
    class_persist_rows = []
    for cls in CLASS_ORDER:
        n, all3, two = cls_first.get(cls, [0, 0, 0])
        lo, hi = wilson(all3, n) if n else (0.0, 0.0)
        class_persist_rows.append({
            "warning_class": cls, "label": CLASS_LABELS[cls], "n_first": n, "all_three": all3,
            "all_three_pct": round(100.0 * all3 / n, 1) if n else None,
            "ci95_low_pct": round(100.0 * lo, 1) if n else None,
            "ci95_high_pct": round(100.0 * hi, 1) if n else None,
            "present_last": two, "present_last_pct": round(100.0 * two / n, 1) if n else None})

    # Wilson CIs on every persistence proportion (pairwise and three-way)
    persist_ci_rows = []
    for row in comp_rows:
        k, n = row["common"], row["from_n"]
        lo, hi = wilson(k, n)
        persist_ci_rows.append({"comparison": row["pair"], "matching": row["matching"],
                                 "common": k, "denominator": n,
                                 "pct": round(100.0 * k / n, 1),
                                 "ci95_low_pct": round(100.0 * lo, 1),
                                 "ci95_high_pct": round(100.0 * hi, 1)})
    for kind in ("exact", "relaxed"):
        tw = summary["comparisons"][f"three_way:{kind}"]
        k, n = tw["all_three"], tw["n_first"]
        lo, hi = wilson(k, n)
        persist_ci_rows.append({"comparison": "three_way", "matching": kind,
                                 "common": k, "denominator": n,
                                 "pct": round(100.0 * k / n, 1),
                                 "ci95_low_pct": round(100.0 * lo, 1),
                                 "ci95_high_pct": round(100.0 * hi, 1)})

    # upstream commit linkage for the disappeared diagnostics (curated metadata,
    # verified against torvalds/linux via GitHub API; see data/upstream_links.json)
    link_path = Path(__file__).resolve().parent.parent / "data" / "upstream_links.json"
    link_rows = []
    if link_path.exists():
        links = json.loads(link_path.read_text(encoding="utf-8"))

        def norm_msg(m):
            return re.sub(r"\(see line \d+\)", "(see line N)", m)

        lmap = {}
        for e in links.get("disappeared_0201_to_0221", []):
            lmap[(e["file"], e["func"], e["severity"], norm_msg(e["message"]))] = e
        gone_items = summary["comparisons"]["rc1_0201->rc4_0221:relaxed"]["disappeared_items"]
        for it in gone_items:
            fpart, func, sev, msg = [x.strip() for x in it.split("|", 3)]
            e = lmap.get((fpart, func, sev, msg))
            if e is None:
                link_rows.append({"file": fpart, "func": func, "severity": sev, "message": msg,
                                  "status": "unverified", "commit": "", "subject": "", "author": "",
                                  "commit_date": "", "evidence": "not checked"})
            else:
                link_rows.append({"file": fpart, "func": func, "severity": sev, "message": msg,
                                  "status": e["status"], "commit": e.get("commit", ""),
                                  "subject": e.get("subject", ""), "author": e.get("author", ""),
                                  "commit_date": e.get("commit_date", ""),
                                  "evidence": e.get("evidence", "")})
        n_ver = sum(1 for r in link_rows if r["status"] == "verified_upstream_fix")
        n_nosrc = sum(1 for r in link_rows if r["status"] == "no_source_change")
        summary["upstream_link_summary"] = {"disappeared_total": len(link_rows),
                                            "verified_upstream_fix": n_ver,
                                            "no_source_change": n_nosrc,
                                            "unverified": len(link_rows) - n_ver - n_nosrc}

    # ---------------- baselines (Smatch disabled) ----------------
    base_rows = []
    gcc_rows = []
    for bid, fname, label, date in BASELINES:
        b = parse_baseline(raw / fname)
        gcc = b["gcc_warnings"]
        blocks = b["timing_blocks"]
        # The last timing block is the overall 'time build-kernel.sh' total and
        # equals the sum of the preceding per-step blocks; do not double count.
        total = blocks[-1] if blocks and abs(blocks[-1].get("real", 0) - sum(x.get("real", 0) for x in blocks[:-1])) < 2.0 else None
        base_rows.append({
            "baseline_id": bid, "file": fname, "kernel_label": label, "date": date,
            "log_lines": b["n_lines"], "cc_invocations": b["cc_invocations"],
            "check_lines": b["check_lines"],
            "gcc_warning_lines": len(gcc),
            "gcc_unique_sites": len({(g["file"], g["line"], g["msg"]) for g in gcc}),
            "timing_blocks": len(blocks),
            "total_real_s": round(total["real"], 1) if total else None,
            "total_user_s": round(total.get("user", 0), 1) if total else None,
            "total_sys_s": round(total.get("sys", 0), 1) if total else None,
            "summed_step_real_s": round(sum(x.get("real", 0) for x in blocks[:-1]), 1) if total else (round(sum(x.get("real", 0) for x in blocks), 1) if blocks else None),
            "start_time": b["start_time"], "end_time": b["end_time"],
        })
        for g in gcc:
            gcc_rows.append({"baseline_id": bid, "file": g["file"], "line": g["line"], "msg": g["msg"]})
        summary["baselines"].append({"id": bid, "actions": b["actions"],
                                     "timing_blocks": b["timing_blocks"],
                                     "start_time": b["start_time"], "end_time": b["end_time"]})

    # ---------------- kernel configuration ----------------
    cfg = read_lines(raw / CONFIG_FILE)
    cfg_info = {
        "file": CONFIG_FILE,
        "kernel_config_header": next((l for l in cfg if "Kernel Configuration" in l), ""),
        "lines": len(cfg),
        "set_options": sum(1 for l in cfg if l.startswith("CONFIG_") and l.endswith("=y")),
        "module_options": sum(1 for l in cfg if l.startswith("CONFIG_") and l.endswith("=m")),
        "not_set_options": sum(1 for l in cfg if l.startswith("# CONFIG_") and l.endswith("is not set")),
        "sha256": sha256(raw / CONFIG_FILE),
    }
    summary["config"] = cfg_info

    # ---------------- triage ledger (from the manual patch notes) ----------------
    # Each row cites the note line(s) where the item is recorded.  Presence in
    # each Smatch snapshot is checked programmatically against the parsed logs.
    triage = [
        dict(item_id="T1", kind="smatch", site="mm/memblock.c:690",
             func="__next_mem_pfn_range", severity="error",
             message="potentially derefencing uninitialized 'r'.",
             note="smatch-kernel-patch-note-20120221.txt",
             note_lines="134,199,418-455 (v1: 20120208 note)", action="patch (v1, v2)",
             evidence="diff recorded for mm/memblock.c (v2: do-while restructure)"),
        dict(item_id="T2", kind="smatch", site="kernel/irq/manage.c:776",
             func="irq_thread", severity="warn",
             message="maybe use && instead of &",
             note="smatch-kernel-patch-note-20120221.txt", note_lines="118",
             action="inspected (git blame); no patch recorded", evidence="no diff"),
        dict(item_id="T3", kind="smatch", site="fs/ext4/move_extent.c:694",
             func="mext_replace_branches", severity="warn",
             message="variable dereferenced before check 'dext' (see line 684)",
             note="smatch-kernel-patch-note-20120221.txt", note_lines="265-266",
             action="inspected (source excerpt); no patch recorded", evidence="no diff"),
        dict(item_id="T4", kind="smatch", site="lib/radix-tree.c:600",
             func="radix_tree_tag_get", severity="warn",
             message="variable dereferenced before check 'node' (see line 591)",
             note="smatch-kernel-patch-note-20120221.txt", note_lines="293-294",
             action="inspected (source excerpt); no patch recorded", evidence="no diff"),
        dict(item_id="T5", kind="gcc", site="mm/memcontrol.c:779", func="memcg_check_events",
             severity="warn", message="unused variable 'do_numainfo'",
             note="smatch-kernel-patch-note-20120208.txt", note_lines="218-254",
             action="patch recorded (#if MAX_NUMNODES > 1)", evidence="diff for mm/memcontrol.c"),
        dict(item_id="T6", kind="gcc", site="kernel/events/core.c:193", func="perf_pmu_name",
             severity="warn", message="function with external linkage has definition",
             note="smatch-kernel-patch-note-20120208.txt", note_lines="218",
             action="listed; no patch recorded", evidence="none"),
        dict(item_id="T7", kind="gcc", site="arch/x86/kernel/apm_32.c:362", func="",
             severity="warn", message="#warning deprecated CONFIG_APM_CPU_IDLE",
             note="smatch-kernel-patch-note-20120208.txt", note_lines="220",
             action="listed; no patch recorded", evidence="none"),
        dict(item_id="T8", kind="gcc", site="drivers/isdn/hardware/mISDN/hfcsusb.c:39",
             func="", severity="warn", message="'hfcsusb_rev' defined but not used",
             note="smatch-kernel-patch-note-20120221.txt", note_lines="458-504",
             action="patch recorded (remove unused variable)", evidence="source grep + edit shown"),
        dict(item_id="T9", kind="upstream", site="include/trace/events/writeback.h",
             func="trace_writeback_queue", severity="",
             message="dereferencing NULL bdi->dev (commit 977b7e3)",
             note="smatch-kernel-patch-note-20120221.txt", note_lines="300-400",
             action="upstream fix referenced (not authored in note)", evidence="commit message + diff quoted"),
    ]
    # programmatic presence check of the 4 Smatch items in each snapshot
    for t in triage:
        present = {}
        if t["kind"] == "smatch":
            fpath, line = t["site"].rsplit(":", 1)
            for sid in ids:
                hit = any(r["file"] == fpath and r["line"] == int(line) and r["sev"] == t["severity"]
                          and r["func"] == t["func"] for r in snap[sid]["raw"])
                present[sid] = int(hit)
        triage_item = {**t, **{f"present_{sid}": present.get(sid, "") for sid in ids}}
        summary.setdefault("triage_items", []).append(triage_item)

    # ---------------- write outputs ----------------
    def write_csv(name, rows):
        if not rows:
            return
        keys = list(rows[0].keys())
        with open(out / name, "w", newline="", encoding="utf-8") as fh:
            w = csv.DictWriter(fh, fieldnames=keys)
            w.writeheader()
            w.writerows(rows)

    write_csv("snapshot_summary.csv", snap_rows)
    write_csv("class_breakdown.csv", class_rows)
    write_csv("subsystem_breakdown.csv", sub_rows)
    write_csv("subsystem_level2_breakdown.csv", sub2_rows)
    write_csv("top_files.csv", top_file_rows)
    write_csv("snapshot_diff.csv", comp_rows)
    write_csv("baseline_summary.csv", base_rows)
    write_csv("gcc_warnings_baseline.csv", gcc_rows)
    write_csv("message_templates.csv", tmpl_rows)
    write_csv("triage_items.csv", summary["triage_items"])
    write_csv("severity_ci.csv", sev_ci_rows)
    write_csv("concentration.csv", conc_rows)
    write_csv("class_persistence.csv", class_persist_rows)
    write_csv("persistence_ci.csv", persist_ci_rows)
    write_csv("disappearance_links.csv", link_rows)

    with open(out / "analysis_summary.json", "w", encoding="utf-8") as fh:
        json.dump(summary, fh, indent=2, ensure_ascii=False)

    # console digest
    print("== Snapshots ==")
    for r in snap_rows:
        print(f"  {r['snapshot_id']}: checked={r['checked_c_files']} raw={r['raw_diagnostics']} "
              f"distinct={r['distinct_sites']} (E{r['distinct_error']}/W{r['distinct_warn']}/I{r['distinct_info']}) "
              f"files_with_diag={r['files_with_diagnostics']}")
    print("== Comparisons ==")
    for r in comp_rows:
        print(f"  {r['pair']} [{r['matching']}]: common={r['common']} gone={r['disappeared']} new={r['new']}")
    print("== Baseline ==")
    for r in base_rows:
        print(f"  {r['baseline_id']}: CC={r['cc_invocations']} gcc_warning_lines={r['gcc_warning_lines']} "
              f"time={r['total_real_s']}s")
    print("== Config ==", cfg_info["kernel_config_header"].strip(),
          f"(y={cfg_info['set_options']}, m={cfg_info['module_options']})")
    print("== Triage presence ==")
    for t in summary["triage_items"]:
        if t["kind"] == "smatch":
            print(f"  {t['item_id']} {t['site']}: present={ {k: t['present_'+k] for k in ids} }")
    print("== Wilson 95% CIs (rc4 severity) ==")
    for r in sev_ci_rows:
        if r["snapshot_id"] == "rc4_0221":
            print(f"  {r['severity']}: {r['count']}/{r['total']} = {r['pct']}% [{r['ci95_low_pct']}, {r['ci95_high_pct']}]")
    print("== Concentration (rc4) ==")
    for r in conc_rows:
        if r["snapshot_id"] == "rc4_0221":
            print(f"  {r['level']}: units={r['units']} gini={r['gini']} top1={r['top1_share_pct']}% "
                  f"top{r['topk']}={r['topk_share_pct']}%")
    print("== Per-class persistence (three-way, function level) ==")
    for r in class_persist_rows:
        print(f"  {r['warning_class']}: {r['all_three']}/{r['n_first']} = {r['all_three_pct']}% "
              f"[{r['ci95_low_pct']}, {r['ci95_high_pct']}]")
    if link_rows:
        print("== Upstream linkage (disappeared 02-01 -> 02-21) ==", summary["upstream_link_summary"])
    print("Outputs written to", out)


if __name__ == "__main__":
    main()
