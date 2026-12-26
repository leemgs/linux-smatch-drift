# R4 — Best-Paper upgrade (release tag `esl-r4`)

Manuscript: **“Fourteen Years of Smatch Warnings on Linux: A Reproducible Longitudinal
Study from v3.3 to v7.4”** (Geunsik Lim, Samsung Electronics), IEEE Embedded Systems
Letters, 4 pages, Traditional ($0), single-anonymous, MIT License.
Base: R3, tag `esl-r3` @ `78b834672614fbb200a18e770d2ce2e1bb7e36a5`.
Input: independent R3 review (`review-smatch-r3-esl.md`), §4 (W1–W6), §8 P0 (BP-1…BP-6)
and P1 (BP-7…BP-16).

**No new Smatch run and no new measurement.** Every R4 number is a re-aggregation of
the existing derived tables by `scripts/analyze_r4_additions.py` →
`data/derived/r4_fate_completed.csv`, `r4_template_restricted_persistence.csv`,
`r4_checks.csv` (asserted in `scripts/test_parser.py::test_r4_additions`).
Repository visibility and name were **not** changed.

## P0 fixes

| ID | Review item | R4 change in `paper/main.tex` | Numbers (source) |
|---|---|---|---|
| BP-1 | Abstract causal wording | Abstract rewritten as measured endpoint differences: “Across the two measured endpoints the stream differs: … null-pointer is 4.8% of sites versus 49.6% … 19.5% of sites are reported error versus 62.1%—partly checker-driven (9 of 28 2012 templates recur in 2026; most are now warn).” No “fell/grew”. Sec. IV-B: “The reported severity mix is …” (was “inverts”). | 9/28 recurring templates; 49.6→4.8%; 62.1→19.5% (`r4_checks.csv`, `longitudinal_class_compare.csv`) |
| BP-2 | Template-survival confound (W1) | Sec. IV-C added: “This gap is not only template churn: only 9 of the 28 2012 templates recur in 2026 (the largest, potential null derefence ‘X’., 261 sites, occurs 0 times), yet within templates present in both years, persistence is 19/46 for ignoring unreachable code., 2/31 for we previously assumed ‘X’ could be null (see line N), 0/10 for buffer overflow ‘X’ N <= N, and 0/5 for variable dereferenced before check ‘X’ (see line N).” Also in Abstract (“19/46 against 2/31”), Table IV footnote, Sec. V (“only 9 of the 28 recur verbatim”), Conclusion. | 19/46 = 41.3%, 2/31 = 6.5% on the 162 completed basis (the review’s 2/33 = 6.1% included 2 partially checked sites); 0/10, 0/5; `r4_template_restricted_persistence.csv` |
| BP-3 | Private repo vs “released/published” (W2) | Sec. II: “with the logs, parser, and tables archived for review”; Table I: “every number regenerated from archived logs and run records”; Data and Code Availability: “available to reviewers during review and public no later than acceptance” (tag `esl-r4`). Repository **not** switched to public/rename here; both actions are at the top of `docs/submission-esl-traditional-0usd.md`. | Accurate whether private during review or public at submission |
| BP-4 | `16 =m` → `15 =m` (W3) | Sec. III: “(1,648 =y, 15 =m)”; Sec. V: “(15 modules)”; README, `data/raw/linux74/README.md`, `notes/r3-linux74-update.md` corrected; `test_parser.py` asserts anchored `^CONFIG_…=m$ == 15` and that the loose `=m` substring count is 16 (line 52 `CONFIG_CC_OPT_INLINE_MEMSET="-finline-stringops=memset"`). | 1,648 =y, 15 =m, loose 16 (`r4_checks.csv`). `data/raw/linux74/SHA256SUMS` and the `files{}` hash cache in `analysis_summary_linux74.json` refreshed for the README edit; all raw logs/configs untouched (`sha256sum -c` OK) |
| BP-5 | “more dispersed” contradiction + matched denominator (W4) | Sec. IV-B: “Across subsystems output is more dispersed (Gini 0.758→0.583; top three 83.0%→61.4%); across files it is more concentrated (0.374→0.451; top ten 13.7%→13.3%).” Table III footnote: “rates use 216 (2012) and 215 completed (2026) files, or 463.0 (×3.57) on a common 216 denominator.” | 0.374→0.451; 0.758→0.583; 13.7→13.3%; 83.0→61.4%; 129.6→465.1 (×3.59), 463.0 (×3.57) (`longitudinal_metrics.csv`, `r4_checks.csv`) |
| BP-6 | Partial 3 sites in 165 + “therefore” (W5/W6) | Sec. IV-C: “The 165 candidate re-testable sites (17.0% of 971) are 162 in fully checked files and 3 in a partially checked, xalloc-OOM-aborted file (excluded as uninterpretable). Among the 162 completed sites, 27 persist (16.7% …), … 135 (83.3%) are no longer reported … 24 of 54 dead-code sites persist (44.4%) against 3 of 60 null-pointer (5.0%) …”. Table IV: new row “In partially checked file (excluded) 3 0.3 —”, column `% of 162`; Fig. 1(b) adds a `Partial file` 3 (0.3%) bar. Sec. IV-B: “…not an artifact of the file set alone; checker revision and configuration still differ (Sec. V).” Abstract, Sec. V, Conclusion re-based on 162. | 27/162 = 16.7% (raw 27/165 = 16.4%); 135/162 = 83.3%; 3 partial = `net/wireless/nl80211.c:3776`, `:3998` (null), `drivers/net/ethernet/broadcom/bnx2x/bnx2x_main.c:10263` (leak) (`r4_fate_completed.csv`, `r4_checks.csv`) |

## P1 fixes

| ID | Review item | R4 change | Numbers |
|---|---|---|---|
| BP-7 | Determinism coverage | Abstract: “A C=2 re-check of 108 files (3.6%; 91 sites, 7.8%) reproduced all 91 sites exactly.” Sec. IV-B: “91 of 91 sites in 108 files (3.6% of files; 7.8% of sites)”. | 108/2,977 = 3.6%; 91/1,169 = 7.8% (`r4_checks.csv`) |
| BP-8 | Re-testable share | Sec. IV-C: “The 165 candidate re-testable sites (17.0% of 971) are 162 in fully checked files …”; completed basis used throughout. | 165/971 = 17.0%; 162/971 = 16.7% |
| BP-9 | Table IV class n/N | Footnote: “By class (persists/completed): null 3/60, dead code 24/54, uninit 0/16, bounds 0/12, logic 0/11, leak 0/8, lock 0/1. Within templates present in both years: 19/46, 2/31, 0/10, 0/5.” Sec. IV-C also lists “8 leak, 1 lock”. | `r4_fate_completed.csv` |
| BP-10 | Triage precision (sample FP rate) | Not fabricated. Kept the honest 4/982 (0.4%) statement (“too few for a false-positive rate”); a 2-rater sample is listed as an optional post-submission step in `docs/submission-esl-traditional-0usd.md` §9. | — |
| BP-11 | Matched denominators | Table III footnote + Sec. IV-B (×3.59 for 215 completed); common 216-file denominator 463.0 (×3.57) in the footnote. | `r4_checks.csv` |
| BP-12 | Table III Ratio footnote | Footnote: “Ratio compares shares (508→461 files; 15.5/9.1 = 1.70).” | 1.70 = 15.5/9.1 |
| BP-13 | Sec. I fragment / RQ4 / Table I range→point | Sec. I: “…what archived manual triage records show (RQ3); nor what becomes of them over the years (RQ4).”; “a reproducible parser”. Table I footnote: “2012 range over three snapshots, rc4 = 173.8”. | — |
| BP-14 | “never over long time spans” | Abstract: “to our knowledge, none has been tracked over a year-scale span.” | — |
| BP-15 | Five-step sum | Sec. III: “five timed steps summing to 1,425.1 s (1,425.2 s by the outer timer; 23 min 45 s; 23:19:26–23:43:11 KST, 23 February 2012)”. | `baseline_summary.csv`: summed 1,425.1, total 1,425.2 (`r4_checks.csv`) |
| BP-16 | Resumed make + OOM retry | Sec. III: “run in resumed make blocks with an OOM retry log (linux74-defconfig-retry.log.gz)”. | `toolchain-and-environment.txt` |

## Other §4.5 minor items

* “among the top five 2026 files” → “tied for third among 2026 files (16 sites, other functions)” (20/19/16/16/16, `linux74_top_files.csv`).
* Fig. 1(b) splits out the 3 partial-file sites (135 + 3 instead of 138); caption updated.
* `scripts/make_figures.py`, `Makefile` (`analyze_r4`), `README.md`, `notes/esl-submission-checklist.md` (superseded banner), `notes/r3-linux74-update.md` (typo corrections with notes) updated.
* New: `docs/submission-esl-traditional-0usd.md`, `notes/r4-bestpaper-update.md`, `scripts/analyze_r4_additions.py`, `data/derived/r4_*.csv`.

## Layout and tests

* `paper/main.pdf`: **4 pages**; 0 overfull, 0 undefined, 0 `??`; page 4 columns
  balanced (left 748.3 pt, right 732.1 pt of 748 pt).
* `python3 scripts/test_parser.py`: `all parser tests passed` (R2 + R3 + R4).
* `sha256sum -c data/raw/linux74/SHA256SUMS` and `data/raw/SHA256SUMS`: OK.

## Honest limits unchanged

The 2012 Smatch revision/flags/GCC/host are unknown; configuration and checker
revision differ between the two years (the matched scope controls only the file set);
fate matching is a symbol-name search; triage coverage is 0.4%; the 2026 anchor is one
host/date; determinism was re-checked on 3.6% of files / 7.8% of sites. These are stated
in Sec. V of the paper.
