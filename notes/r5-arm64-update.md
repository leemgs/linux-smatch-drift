# R5 — ARM64 embedded-scope run + cross-architecture comparison (release tag `esl-r5`)

Manuscript: **“Bounding Static-Analysis Drift Across Linux Kernel Releases: An Empirical
Study of Smatch on x86_64 and ARM64”** (Geunsik Lim, Samsung Electronics), IEEE Embedded
Systems Letters, 4 pages, Traditional ($0), single-anonymous, MIT License.
Base: R4, tag `esl-r4` @ `ccd597d977de5ee5257c94ab1f1bc9a36994ec51`.
Title selected by the user before tagging (#1): *Bounding Static-Analysis Drift Across
Linux Kernel Releases: An Empirical Study of Smatch on x86_64 and ARM64*.
Suggested short repository name: **`linux-smatch-drift`**.

## New measurement (real run, no fabrication)

* **Kernel**: same Linux 7.4 tarball as the x86_64 anchor
  (`linux-7.4.tar.xz`, 164,871,804 bytes, SHA-256
  `59e4a4492710120c2bbbb4308a230137d40e5c3addfda656ef443153f02c5db6`).
* **Checker**: same pinned Smatch `b8652e7d47daef1ff8e24ad23f2684d3ac284eab`
  (`v0.5.0-10106-gb8652e7d`; `smatch_data/kernel` `64507562…`).
* **Toolchain**: conda-forge `aarch64-conda-linux-gnu-gcc 16.2.0` (cross) and
  `x86_64-conda-linux-gnu-gcc 16.2.0` (host), binutils 2.46.1;
  `ARCH=arm64 CROSS_COMPILE=aarch64-linux-gnu-`, `arm64 defconfig`
  (3,310 `=y`, 1,592 `=m`, 5,039 not set; little-endian).
* **Command** (15 embedded-critical directories, built-in objects only):
  `make ARCH=arm64 CROSS_COMPILE=aarch64-linux-gnu- -k -j3 C=1 CHECK=<wrapper>`
  over `mm/ kernel/ arch/arm64/kernel/ arch/arm64/mm/ drivers/{gpio,i2c,spi,watchdog,dma,mmc,regulator,clk,pinctrl,soc,tty}/`,
  run in resumable ≤270 s blocks (18:06:01–18:26:58 KST, 2026-12-26, final rc=0).
* **Result**: 1,887 distinct C files attempted, **1,884 completed**, 3 aborted inside
  Smatch's guards (`kernel/bpf/fixups.c`, `syscall.c`, `verifier.c`; state-count/xalloc
  OOM, partial output kept); **670 raw lines → 587 distinct sites**
  (85 error / 499 warn / 3 info = 14.5 / 85.0 / 0.5 %); 202 files with ≥1 site
  (10.7 %); **311.6 sites per 1,000 completed files**; 172 templates; classes:
  logic/other 257 (43.8 %), dead code 239 (40.7 %), bounds 70 (11.9 %),
  null-pointer 18 (3.1 %), uninitialized 3 (0.5 %).
* **Determinism** (`C=2`, -j3, 18:30:31 KST): 110 files (`arch/arm64/mm/`,
  `drivers/gpio/`, `drivers/watchdog/`; 5.8 % of files; 66 sites, 11.2 %) — 66/66
  distinct sites identical, 0 missing; all 64 file-attributed first-pass sites recur.
* **x86_64 vs ARM64** (`arm64_vs_x86_summary.csv`): 303 files completed under both
  defconfigs — 239 x86_64 sites (788.8/1k) vs 238 ARM64 sites (785.5/1k); **222
  identical** (file, line, function, severity, message) = 87.1 % of the 255-site union
  (92.9 % / 93.3 % of each side); 17 x86_64-only, 16 ARM64-only sites (4/5 in the same
  function, 2/9 in the same file, 8/2 in a file otherwise clean on the other ISA).
  ARM64-only files (1,581) carry 281 sites (177.7/1k); 1,453 embedded driver files
  327 sites (225.1/1k); `arch/arm64/` 82 files, 14 sites. Per directory:
  `drivers/tty` 74 files / 103 sites (1,391.9/1k), `drivers/gpio` 56/62 (1,107.1),
  `drivers/dma` 51/48 (941.2), `drivers/i2c` 49/20 (408.2), `drivers/soc` 114/17
  (149.1), `drivers/mmc` 63/11 (174.6), `drivers/spi` 45/6 (133.3),
  `drivers/pinctrl` 216/15 (69.4), `drivers/clk` 702/41 (58.4),
  `drivers/watchdog` 31/2 (64.5), `drivers/regulator` 52/2 (38.5),
  `mm/` 91/39 (428.6), `kernel/` 255/186 (729.4).

## Files added / changed

* `data/raw/linux74-arm64/`: `linux74-arm64-defconfig-smatch.log.gz`,
  `linux74-arm64-defconfig-retry.log.gz`, `linux74-arm64-defconfig-recheck.log.gz`,
  `config-7.4.0-arm64-defconfig`, `smatch-version.txt`,
  `toolchain-and-environment.txt`, `README.md`, `SHA256SUMS`.
* `scripts/analyze_arm64.py` → `data/derived/arm64_*.csv` (summary, class breakdown,
  subsystem breakdown, message templates, top files, severity CI, concentration,
  diagnostics, aborted files, recheck determinism, embedded dirs,
  vs-x86 summary / shared files / shared sites / group breakdown, checks) and
  `analysis_summary_arm64.json`. No source tree needed.
* `scripts/test_parser.py`: `test_r5_arm64` asserts the published ARM64 numbers
  (1,887/1,884/3; 670/587; 85/499/3; 202; 311.6; 110 files / 66/66 re-check;
  303 shared; 239/238; 222/87.1 %; 17/16; 1,453/327/225.1; 82/14;
  config 3,310 `=y` / 1,592 `=m` / 5,039 not set).
* `scripts/make_figures.py`: Fig. 1 (`fig3_longitudinal`) re-rendered at 1.35 in height
  (same panels, same 7.0–7.5 pt fonts) so the R5 text still fits exactly 4 pages.
* `paper/main.tex`: new title; abstract/intro/method/results/conclusion carry the
  ARM64 anchor and RQ5; Table I "This study" row; Table II new ARM64 row
  (`v7.4 ARM64 12-26 & 1,884 & 670 & 587 & 85/499/3 & 202 (10.7%) & 311.6`);
  new Sec. IV-C *Cross-Architecture: x86_64 versus ARM64 (RQ5)*; Table IV row label
  plural; threats/conclusion/acknowledgment/data availability updated (`esl-r5`).
* `README.md`, `docs/submission-esl-traditional-0usd.md`, `Makefile` (`analyze_arm64`).

## Steering fixes folded into R5 (from the independent R4 blind review)

| ID | Fix | Where |
|---|---|---|
| W1 | Italic `<=` → `$\le$` (rendered as `¡=` in OT1) | Sec. IV-B `\emph{\ldots <= s32max}` and Sec. IV-D `buffer overflow 'X' N <= N` |
| W2 | "a partially checked file" → "two partially checked files" (the 3 sites are in `net/wireless/nl80211.c:3776,:3998` and `.../bnx2x_main.c:10263`) | abstract, Sec. IV-D, Fig. 1 caption, Table IV row and footnote (5 places) |
| polish | "released scripts" → "archived scripts"; "Ratio compares shares for the 1.70 row only" | Acknowledgment, Table III footnote |
| #28467 | AI disclosure replaced with the neutral sentence (no product name): *"AI-assisted tools were used to support script verification, analysis scripting, and language editing during manuscript preparation; the author reviewed all outputs and takes full responsibility for the content."* | Acknowledgment |
| #28436 | Title = *Bounding Static-Analysis Drift Across Linux Kernel Releases: An Empirical Study of Smatch on x86_64 and ARM64* | `\title`, `pdftitle`, README, submission checklist |

## Layout and tests

* `paper/main.pdf`: **exactly 4 pages**; 0 overfull, 0 undefined references, 0 `??`;
  page 4 columns balanced (left 748.3 pt, right 741.2 pt of 748 pt); fonts ≥7.0 pt
  (captions 6.4 pt as in IEEEtran).
* `python3 scripts/test_parser.py`: `all parser tests passed` (R2 + R3 + R4 + R5).
* `sha256sum -c` OK for `data/raw/SHA256SUMS`, `data/raw/linux74/SHA256SUMS`,
  `data/raw/linux74-arm64/SHA256SUMS`.

## Honest limits of the ARM64 run (stated in Sec. V)

* ARM64 is a **15-directory embedded scope** of `arm64 defconfig`, built-in (`obj-y`)
  objects only (loadable `=m` modules excluded); the x86_64 anchor is a full
  `x86_64_defconfig` build. The comparison therefore uses (a) the 303 files completed in
  both builds and (b) rates/shares, not raw totals.
* 3 ARM64 files aborted inside Smatch's own guards (`kernel/bpf/`); their partial
  diagnostics are kept and they are excluded from completed denominators.
* Diagnostics are attributed to the path Smatch prints (header paths and unity-build
  `#include`d sources keep their own path in both runs).
* Single host/date; determinism re-checked on 110 of 1,884 ARM64 files (5.8 %; 66 sites,
  11.2 %).
* The repository was not renamed from the shell (`gh repo rename` → HTTP 403);
  suggested short name: `linux-smatch-drift`.
