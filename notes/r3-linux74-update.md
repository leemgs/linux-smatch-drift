# R3 — Linux 7.4 anchor and 14-year fate (release tag `esl-r3`)

Manuscript: **“Fourteen Years of Smatch Warnings on Linux: A Reproducible Longitudinal
Study from v3.3 to v7.4”** (Geunsik Lim, Samsung Electronics), IEEE Embedded Systems
Letters, 4 pages, Traditional ($0), single-anonymous, MIT License.
Previous title (R2): *Smatch Warnings in Linux 3.3 Release Candidates: A Static-Analysis Study*.
Recommended repository name: **`smatch-linux-drift`** (rename via GitHub web UI; the app
token returned HTTP 403 on `gh repo rename`).

## What R3 added

| Item | R2 | R3 |
|---|---|---|
| 2012 archive, parser, statistics | ✔ | unchanged (all numbers reproduce byte-identically) |
| Modern anchor | none (limitation stated) | **Linux 7.4** (2026-12-20) + **Smatch `b8652e7d`** (2026-11-12), `x86_64_defconfig`, 2,977 completed files, 1,169 distinct sites |
| Determinism re-check | none | `C=2` on 108 files → 91/91 sites identical (100 %) |
| Matched-subsystem scope | none | `allmodconfig`, 216 files present in both years: 28 → 100 sites (129.6 → 465.1 per 1k) |
| 14-year fate of the 2012 sites | none | 971 rc4 sites classified in 7.4 (256 file removed, 110 function absent, 440 out of scope, 138 no longer reported, 27 persist) |
| Figure | Fig. 1 (2012 classes/subsystems), Fig. 2 (2012 stability) | **Fig. 1** = 2012-vs-2026 classes / 14-year fate / site density (replaces the 2012-only figures in the 4-page letter; `fig1`/`fig2` are still generated in `figures/`) |
| Tables | I related work, II snapshots, III turnover | I related work (2026 row/rate), II snapshots (**+ v7.4 row**), III 2012-vs-2026 measures, IV 14-year fate |

## Verified facts behind the new numbers

* **Kernel**: `https://cdn.kernel.org/pub/linux/kernel/v7.x/linux-7.4.tar.xz`
  (164,871,804 bytes), SHA-256 `59e4a4492710120c2bbbb4308a230137d40e5c3addfda656ef443153f02c5db6`
  — equal to `https://cdn.kernel.org/pub/linux/kernel/v7.x/sha256sums.asc`;
  release date 2026-12-20 from `https://www.kernel.org/releases.json` (mainline 7.4).
* **Smatch**: `error27/smatch` branch `devel` commit
  `b8652e7d47daef1ff8e24ad23f2684d3ac284eab` (2026-11-12), `--version`
  `v0.5.0-10106-gb8652e7d`, Makefile `VERSION=0.6.4`, submodule
  `smatch_data/kernel` `64507562f8cc88e410b4d29aded8463cee372bde`.
* **Compiler**: conda-forge `x86_64-conda-linux-gnu-gcc 16.2.0`, GNU ld 2.46.1;
  kbuild CHECKFLAGS and full `c_flags` are recorded in the raw logs and
  `data/raw/linux74/toolchain-and-environment.txt`.
* **Primary run**: `x86_64_defconfig` (1,648 y / 15 m; corrected in R4 from 16), `make ARCH=x86_64 -j4 C=1
  CHECK=<smatch>`; 2,994 distinct C files attempted, 2,977 completed, 17 aborted inside
  Smatch guards (11 state-count OOM, 4 60-s implication timeout, 2 allocation OOM);
  1,460 raw lines → 1,169 distinct sites (228/936/5); 461 files with a site (15.5 %);
  392.7 sites per 1k files.
* **Determinism**: `make ARCH=x86_64 -j4 C=2 CHECK=<smatch> mm/ kernel/irq/
  sound/core/seq/` re-checked 108 files → 91 distinct sites, all 91 already in the first
  pass, 0 missing.
* **Matched scope**: `x86_64 allmodconfig` (GCC plugins, `WERROR`, BTF disabled) over
  `mm/ kernel/irq/ sound/core/seq/ drivers/net/ethernet/broadcom/bnx2x/ fs/smb/client/`
  + the 103 `drivers/media/rc/*.o` targets that exist at the same path in 7.4 →
  365 files checked (362 completed, 3 aborted), 130 sites; the 216 files that also exist
  in 2012 (incl. 22 `fs/cifs/`→`fs/smb/client/` mapped files) form the matched set
  (215 completed, 1 aborted; 28 sites in 2012, 100 in 2026; common-216 rate 463.0, ×3.57 — R4).
* **Fate of the 971 rc4 sites** (`fate_summary.csv`): file removed/moved 256 (26.4 %),
  function symbol absent 110 (11.3 %), file exists out of 2026 scope 440 (45.3 %),
  re-testable 165 (17.0 %): persists same template 21, same class 6, other class 0,
  no longer reported 138. By class (persist / re-testable): dead code 24/54 (44.4 %),
  null-pointer 3/62 (4.8 %), bounds 0/12, uninitialized 0/16, logic/other 0/11,
  leak 0/9, lock 0/1. *(R4: 3 of the 165 are in a partially checked file; completed
  basis 27/162 = 16.7 %, 135/162 no longer reported; template-restricted 19/46 vs
  2/31 vs 0/10 vs 0/5 — see `r4-bestpaper-update.md`.)*
* **Key items in 7.4** (`triage_fate_74.csv`): T1 `mm/memblock.c`
  `__next_mem_pfn_range` exists, checked, 0 diagnostics; T2 `kernel/irq/manage.c`
  `irq_thread` gone from the 2026 stream (file has 16 defconfig sites, other functions);
  T3 `mext_replace_branches` symbol absent; T4 `radix_tree_tag_get` exists, silent;
  `bnx2x_tpa_stop`, `cifs_construct_tcon` silent; `sound/core/seq/seq_prioq.c` 4 → 0.

## R2 content that R3 keeps intact

All R2 numbers are unchanged (2012 snapshots 5,567/5,573/5,586 files; 1,078/1,068/1,067
raw; 982/975/971 distinct; severity 62.1/18.1/19.8 %; classes; subsystems; Wilson CIs;
Gini 0.374/0.758; per-class three-way persistence; 13 disappearance links with
`3f61cd87` and `803ab977`, 11 in files byte-identical at v3.3-rc2 and v3.3-rc4;
baselines 54 GCC lines, 1,425.1 s (1,425.2 s outer timer); triage 4/982 = 0.4 %, 3 patch proposals; no
false-positive rate claimed). The unified R3 classifier reproduces the R2 2012 class
counts exactly (asserted in `scripts/analyze_linux74.py` and `scripts/test_parser.py`).

## Honest limits for R3 (also in Sec. V of the paper)

* Different configurations (2012 i386, 1,757 modules vs 2026 x86_64 defconfig, 15
  modules; corrected in R4 from 16): compare rates/shares/matched set, not totals.
* Checker evolution (28 → 277 templates; severity labels shifted) can make a diagnostic
  “disappear” without a source change.
* 20 files across both 2026 scopes aborted mid-file inside Smatch's own guards.
* Function-symbol presence is a regex name search; path mapping only `fs/cifs/` →
  `fs/smb/client/`; 45.3 % of 2012 sites were out of scope.
* Single host/date; only a 108-file re-check tests determinism.

## Verification checklist

* `paper/main.pdf`: 4 pages; 0 overfull, 0 undefined refs, 0 `??`; body fonts ≥7 pt
  (figures 7.0–7.5 pt; IEEEtran small-caps captions render at 6.4 pt as in R2);
  page 4 columns balanced (748.3 pt / 744.1 pt of 748 pt).
* `python3 scripts/test_parser.py`: all tests pass (R2 + R3 assertions).
* `data/raw/linux74/SHA256SUMS`: `sha256sum -c` OK.
