# R6 — R5-review fixes + research-tone revision (release tag `esl-r6`)

Manuscript: **“Bounding Static-Analysis Drift Across Linux Kernel Releases: An Empirical
Study of Smatch on x86_64 and ARM64”** (Geunsik Lim, Samsung Electronics), IEEE Embedded
Systems Letters, 4 pages, Traditional ($0), single-anonymous, MIT License.
Base: R5, tag `esl-r5` @ `43ea2ae6e1d4ee8845568308617b673ec0ab297e`.
Input: independent R5 review (`/workspace/downloads/2026-12-26-ESL/review-smatch-r5-esl.md`),
the user's Acknowledgments request (`#28467`, keep the product name out) and the
research-tone / page-4 request (`#28533`).

**No new Smatch run and no new measurement.** Every number in the paper is an R5 value
from the same logs and derived CSVs (`scripts/test_parser.py` unchanged and passing).

## R5 review items fixed

| ID | Review item | R6 change in `paper/main.tex` | Evidence / numbers |
|---|---|---|---|
| W1 | Sec. IV-C “or a file (2 and 9)” mismatched the CSV and “mostly” overstated (8/17 file-clean on x86\_64) | “Of the 17 \texttt{x86\_64}-only and 16 \texttt{ARM64}-only sites, 4 and 5 share a function and 5 and 9 a file with a site of the other ISA, while 8 and 2 lie in files otherwise clean on the other ISA.” | `arm64_vs_x86_summary.csv`: `shared_divergence_*` = 4, 5, 8 (x86\_64-only) and 5, 9, 2 (ARM64-only) |
| W5a | Abstract “ARM64-only embedded driver directories” (50 files / 93 sites overlap) | “the embedded driver directories of the \texttt{ARM64} scope (1,453 files) carry 225.1 sites per 1,000 files”; Sec. IV-C adds “50 shared with \texttt{x86\_64}” | `arm64_vs_x86_group_breakdown.csv`: tty 41 + i2c 6 + dma 3 = 50 shared files; 93 ARM64 sites on them |
| W5b | “the two largest platform subsystems are the quietest” (regulator 38.5, watchdog 64.5 lower) | “drivers/clk (702, 41; 58.4) and drivers/pinctrl (216, 15; 69.4) are sparse, drivers/regulator (52, 2; 38.5) and drivers/watchdog (31, 2; 64.5) sparser still” | `arm64_vs_x86_group_breakdown.csv` |
| W5c | “outside both 2026 scopes” ambiguous with three 2026 scopes | Abstract, Sec. IV-D and Sec. V say “outside both \texttt{x86\_64} 2026 scopes”; Sec. IV-D: “only \path{drivers/spi/spi.c} lies in the \texttt{ARM64} scope”; Sec. V: “45.3% of sites lie outside both \texttt{x86\_64} 2026 scopes (only one in the \texttt{ARM64} scope)” | `fate_2012_sites.csv` (440 out-of-scope rows) ∩ ARM64 `CHECK` lines (1,887 files) = 1 site (`drivers/spi/spi.c`); re-verified with the raw logs |
| W4 | 303-file subset not bounded; ISA and configuration confounded | Sec. V: “The two builds use different defconfigs, so the 87.1% agreement on the 303 shared files mixes ISA and configuration effects: the shared set is 16.1% of \texttt{ARM64} completed files and 10.2% of \texttt{x86\_64}---twice the full-scope density on \texttt{x86\_64} (788.8 vs. 392.7 per 1k).” Conclusion: “On the 303 shared files the warning stream is largely a property of the code … though ISA and configuration effects remain mixed (Sec. V)” | 303/1,884 = 16.1%; 303/2,977 = 10.2%; 788.8 vs. 392.7 per 1k (`arm64_vs_x86_summary.csv`, `linux74_defconfig_summary.csv`) |
| D1 | AI disclosure named no AI system/sections (IEEE PSPB 8.2.1.B.10) and `#28467` asked for no product name | “A large-language-model-based AI assistant was used to support analysis-script verification, table and figure formatting, and language editing across Sections I--VI; the author reviewed all code, data, and outputs and takes full responsibility for the content.” | 0 brand occurrences in `paper/main.tex` and in the PDF; “Sections I–VI” present |
| W6 | Fig. 1(b) label “Partial file” (singular); p.2 loose spacing (33 underfull boxes) | `scripts/make_figures.py`: label `Partial files`; panel (c) `ylim` 600 → 700 so the “393” bar label clears the legend; long `\texttt` build-command tokens in Sec. III rewritten as prose | Underfull boxes 33 → 15; Overfull 0 |

## Research-tone revision (`#28533`)

* **Hypotheses**: Sec. I states three testable hypotheses — H1 cycle stability, H2
  year-scale drift driven by the pipeline (checker revision, configuration, scope)
  rather than code edits, H3 ISA-invariance on shared code — and the Results tie the
  evidence back: 97.7% three-way persistence (H1), the class/template decomposition
  “file and function churn explain only 366 sites (37.7%); 83.3% of re-testable sites
  vanish without removal (H2)”, and the 303-file comparison (H3).
* **Mechanism reading**: Sec. IV-B adds “Templates grew from 28 to 277 with only 9
  recurring verbatim, and the reported error share moved from 62.1% to 19.5%:
  pipeline-driven drift (H2).”
* **Validity structure**: Sec. V organised as internal validity (configuration and
  confounding), construct validity (checker evolution), external validity (scope and
  fate matching), conclusion validity (triage coverage).
* **Implications**: Sec. VI closes with three governance implications for embedded CI
  (pin checker/configuration/raw logs; budget triage by class; transfer across ISAs
  only for shared code).
* **Trimmed development-log detail**: the long `make`/`CROSS_COMPILE`/`aarch64-conda…`
  tokens, the full Smatch SHA-1 in the method paragraph and the matched-scope
  by-class list (10/9/5/3/1 vs. 72/22/5/1) were removed for space; no headline number
  changed. The 2012 reference-baseline paragraph keeps its numbers (7,426; 7,326; 54;
  53; 1,425.1 s; 1,425.2 s).

## Layout

* `paper/main.pdf`: **exactly 4 pages**; Overfull 0, undefined 0, no balance warning,
  0 `??`; Underfull 15 (down from 33).
* Page 4 (balanced by moving `\balance` into the first column of page 4):
  left column ends 703.0 pt, right 713.6 pt of the 748 pt text block — 94.0% / 95.4%
  fill (columns level within ~1 line).
* Fonts: body 10 pt, figures 7.0–7.5 pt, table captions 6.4 pt (IEEEtran default).
* `python3 scripts/test_parser.py`: `all parser tests passed`.
* `sha256sum -c` OK for `data/raw/SHA256SUMS`, `data/raw/linux74/SHA256SUMS`,
  `data/raw/linux74-arm64/SHA256SUMS`.

## Record nit

`data/raw/linux74-arm64/toolchain-and-environment.txt` said “5 blocks”; the log has six
`===CHUNK_START/END===` blocks (two rc=0 ends: 18:15:29 and 18:26:58 KST). Corrected to
“6 chunk blocks”; `data/raw/linux74-arm64/SHA256SUMS` and the `files{}` hash cache in
`data/derived/analysis_summary_arm64.json` refreshed (derived CSVs byte-identical).

## Unchanged

* Title (user-approved #1): *Bounding Static-Analysis Drift Across Linux Kernel
  Releases: An Empirical Study of Smatch on x86_64 and ARM64*.
* Repository visibility/name: still private, not renamed (user action before
  submission; `docs/submission-esl-traditional-0usd.md` first item).
* References [1]–[15], `references.bib`, all `data/derived/*.csv` values, and
  `scripts/analyze_*.py` are untouched.
