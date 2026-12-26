#!/usr/bin/env python3
"""Generate the two publication figures from data/derived/*.csv.

Outputs (figures/):
  fig1_classes_subsystems.pdf / .png   (double-column, two panels)
  fig2_stability.pdf / .png            (single-column, two panels)
"""
from __future__ import annotations

import csv
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import gridspec

ROOT = Path(__file__).resolve().parent.parent
DER = ROOT / "data" / "derived"
FIG = ROOT / "figures"
FIG.mkdir(exist_ok=True)

plt.rcParams.update({
    "font.family": "serif",
    "font.serif": ["DejaVu Serif"],
    "font.size": 8.0,
    "axes.titlesize": 8.5,
    "axes.labelsize": 8.0,
    "xtick.labelsize": 7.5,
    "ytick.labelsize": 7.5,
    "legend.fontsize": 7.2,
    "axes.linewidth": 0.6,
    "xtick.major.width": 0.6,
    "ytick.major.width": 0.6,
    "pdf.fonttype": 42,
    "ps.fonttype": 42,
    "savefig.bbox": "tight",
    "savefig.pad_inches": 0.02,
})

C_ERR = "#2f5597"
C_WARN = "#e2a03f"
C_INFO = "#b7c4d4"
C_COMMON = "#2f5597"
C_GONE = "#c0504d"
C_NEW = "#7f9d6a"


def read_csv(name):
    with open(DER / name, newline="", encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def fig1():
    cls = [r for r in read_csv("class_breakdown.csv") if r["snapshot_id"] == "rc4_0221"]
    sub = [r for r in read_csv("subsystem_breakdown.csv") if r["snapshot_id"] == "rc4_0221"]
    total = sum(int(r["total"]) for r in cls)

    fig = plt.figure(figsize=(7.0, 1.88))
    gs = gridspec.GridSpec(1, 2, width_ratios=[1.22, 1.0], wspace=0.52,
                           left=0.005, right=0.995, bottom=0.17, top=0.98)

    # ---- (a) warning classes, stacked by severity
    ax = fig.add_subplot(gs[0, 0])
    labels = [r["label"] for r in cls][::-1]
    err = [int(r["error"]) for r in cls][::-1]
    warn = [int(r["warn"]) for r in cls][::-1]
    info = [int(r["info"]) for r in cls][::-1]
    totals = [int(r["total"]) for r in cls][::-1]
    shares = [float(r["share_pct"]) for r in cls][::-1]
    y = range(len(labels))
    b1 = ax.barh(y, err, color=C_ERR, height=0.68, label="error")
    b2 = ax.barh(y, warn, left=err, color=C_WARN, height=0.68, label="warn")
    b3 = ax.barh(y, info, left=[a + b for a, b in zip(err, warn)], color=C_INFO,
                 height=0.68, label="info")
    ax.set_yticks(list(y))
    ax.set_yticklabels(labels)
    ax.set_xlim(0, 625)
    for i, (t, s) in enumerate(zip(totals, shares)):
        ax.text(t + 8, i, f"{t} ({s:.1f}%)", va="center", ha="left", fontsize=7.0)
    ax.set_xlabel("Distinct Smatch diagnostics (v3.3-rc4 snapshot)")
    ax.set_title(f"(a) Warning classes by severity (n = {total})", loc="left")
    ax.legend(loc="lower right", frameon=False, handlelength=1.1, borderaxespad=0.2)
    for sp in ("top", "right"):
        ax.spines[sp].set_visible(False)
    ax.tick_params(length=2)

    # ---- (b) subsystem distribution (top 8 + other)
    order = ["drivers", "net", "fs", "kernel", "sound", "arch", "mm", "security"]
    d = {r["subsystem"]: (int(r["distinct"]), float(r["share_pct"])) for r in sub}
    labels_b = order + ["other"]
    vals = [d[s][0] for s in order] + [total - sum(d[s][0] for s in order)]
    shares_b = [d[s][1] for s in order] + [100.0 * vals[-1] / total]
    labels_b = labels_b[::-1]
    vals = vals[::-1]
    shares_b = shares_b[::-1]
    ax2 = fig.add_subplot(gs[0, 1])
    yb = range(len(labels_b))
    ax2.barh(yb, vals, color="#5f80ad", height=0.68)
    ax2.set_yticks(list(yb))
    ax2.set_yticklabels(labels_b)
    ax2.set_xlim(0, 860)
    for i, (v, s) in enumerate(zip(vals, shares_b)):
        ax2.text(v + 10, i, f"{v} ({s:.1f}%)", va="center", ha="left", fontsize=7.0)
    ax2.set_xlabel("Distinct Smatch diagnostics (v3.3-rc4 snapshot)")
    ax2.set_title(f"(b) Subsystems (n = {total})", loc="left")
    for sp in ("top", "right"):
        ax2.spines[sp].set_visible(False)
    ax2.tick_params(length=2)

    fig.savefig(FIG / "fig1_classes_subsystems.pdf")
    fig.savefig(FIG / "fig1_classes_subsystems.png", dpi=300)
    plt.close(fig)


def fig2():
    snap = read_csv("snapshot_summary.csv")
    diff = read_csv("snapshot_diff.csv")
    names = {"rc1_0201": "rc1\n02-01", "rc1_0203": "rc1\n02-03", "rc4_0221": "rc4\n02-21"}

    fig = plt.figure(figsize=(3.45, 2.32))
    gs = gridspec.GridSpec(2, 1, height_ratios=[1.0, 1.0], hspace=0.62,
                           left=0.14, right=0.985, bottom=0.105, top=0.97)

    # ---- (a) distinct sites by severity across snapshots
    ax = fig.add_subplot(gs[0, 0])
    x = range(len(snap))
    err = [int(r["distinct_error"]) for r in snap]
    warn = [int(r["distinct_warn"]) for r in snap]
    info = [int(r["distinct_info"]) for r in snap]
    ax.bar(x, err, width=0.55, color=C_ERR, label="error")
    ax.bar(x, warn, width=0.55, bottom=err, color=C_WARN, label="warn")
    ax.bar(x, info, width=0.55, bottom=[a + b for a, b in zip(err, warn)],
           color=C_INFO, label="info")
    for i, r in enumerate(snap):
        e, w, inf = err[i], warn[i], info[i]
        ax.text(i, e / 2.0, str(e), ha="center", va="center", fontsize=7.0, color="white")
        ax.text(i, e + w / 2.0, str(w), ha="center", va="center", fontsize=7.0, color="black")
        ax.text(i, e + w + inf / 2.0, str(inf), ha="center", va="center", fontsize=7.0, color="black")
        ax.text(i, int(r["distinct_sites"]) + 18, r["distinct_sites"], ha="center",
                va="bottom", fontsize=7.2)
    ax.set_xticks(list(x))
    ax.set_xticklabels([names[r["snapshot_id"]] for r in snap])
    ax.set_ylim(0, 1560)
    ax.set_ylabel("Distinct sites")
    ax.set_title("(a) Distinct diagnostics per snapshot", loc="left")
    ax.legend(loc="upper right", frameon=False, ncol=3, handlelength=0.9,
              columnspacing=0.8, borderaxespad=0.05, fontsize=7.0)
    for sp in ("top", "right"):
        ax.spines[sp].set_visible(False)
    ax.tick_params(length=2)

    # ---- (b) turnover with function-level (normalized) matching
    ax2 = fig.add_subplot(gs[1, 0])
    pairs = ["rc1_0201->rc1_0203", "rc1_0203->rc4_0221", "rc1_0201->rc4_0221"]
    lab = ["02-01\nto 02-03", "02-03\nto 02-21", "02-01\nto 02-21"]
    gone, new = [], []
    for p in pairs:
        row = next(r for r in diff if r["pair"] == p and r["matching"] == "relaxed")
        gone.append(int(row["disappeared"]))
        new.append(int(row["new"]))
    xx = range(len(pairs))
    w = 0.36
    b1 = ax2.bar([i - w / 2 for i in xx], gone, width=w, color=C_GONE, label="disappeared")
    b2 = ax2.bar([i + w / 2 for i in xx], new, width=w, color=C_NEW, label="new")
    for bars in (b1, b2):
        for r in bars:
            h = r.get_height()
            ax2.text(r.get_x() + r.get_width() / 2, h + 0.25, f"{int(h)}",
                     ha="center", va="bottom", fontsize=7.0)
    ax2.set_xticks(list(xx))
    ax2.set_xticklabels(lab)
    ax2.set_ylim(0, 22)
    ax2.set_ylabel("Diagnostics")
    ax2.set_title("(b) Turnover (function-level match)", loc="left")
    ax2.legend(loc="upper right", frameon=False, ncol=2, handlelength=0.9,
               columnspacing=0.8, borderaxespad=0.05, fontsize=7.0)
    for sp in ("top", "right"):
        ax2.spines[sp].set_visible(False)
    ax2.tick_params(length=2)

    fig.savefig(FIG / "fig2_stability.pdf")
    fig.savefig(FIG / "fig2_stability.png", dpi=300)
    plt.close(fig)


if __name__ == "__main__":
    fig1()
    fig2()
    print("figures written to", FIG)
