# IEEE Embedded Systems Letters (ESL) — submission checklist (R6, Traditional $0)

> **What this page gives you:** everything needed to submit the Smatch drift letter to IEEE Embedded Systems Letters on the ₩0 Traditional route — the one web-UI step to do first, the rule checks, the portal metadata, the cover letter and the later video abstract.

## At a glance

| Item | Value | Source |
|---|---|---|
| 🚦 Status | ⏳ **prepared, NOT submitted** | header bullets |
| 🏷️ Release tag | **`esl-r6`** (R6 revision, no new measurement) | R6 note |
| 💰 Route / cost | **Traditional (non-Open Access) — $0 (₩0)**; do not select Open Access | §1 |
| 📄 Pages | **4 / 4** maximum (incl. figures, tables, references) | §1, §2 rule 1 |
| 🔑 Index terms | **5 / 5** | §2 rule 2, §4 |
| ✅ Mandatory rules verified | **7 / 7** (산출) | counted from §2 rows |
| 🧩 Manuscript contents | 1 figure (3 panels) · 4 tables · 15 references | §6 cover letter |

> [!IMPORTANT]
> **Do the web-UI step first** (see the callout below): make the repository public and handle the rename *before* pressing Submit. The app token could not rename it.

> [!NOTE]
> The repository root `README.md` now uses the repository name **`linux-smatch-drift`** (formerly `smatch-linux33-warnings`) and gives the manuscript title as *“Bounding Static-Analysis Drift in Linux: Smatch Across 14 Years”*. This checklist still shows the R6 title and the older repository names; compare both with `paper/main.tex` before pasting anything into the portal.

### Submission path

```mermaid
flowchart TD
    A["1 GitHub web UI<br/>private to public + rename"] --> B["2 Optional: update repo URL in paper/main.tex<br/>rebuild + re-tag esl-r6"]
    B --> C["3 Re-check PDF<br/>pdfinfo Pages = 4, no ??"]
    C --> D{"§2 mandatory rules<br/>all 7 satisfied?"}
    D -- "yes" --> E["4 IEEE Author Portal<br/>Traditional route, no Open Access"]
    D -- "no" --> B
    E --> F["5 Paste §3 metadata, abstract<br/>§4 index terms, §5 disclosure"]
    F --> G["6 Paste §6 cover letter<br/>upload paper/main.pdf"]
    G --> H["Later, at Minor Revision:<br/>§8 video graphical abstract"]
```

### Headline numbers the letter reports (from the §3 abstract)

**14-year fate of the 971 v3.3-rc4 distinct sites** — the five groups add up to 971 (산출).

```mermaid
pie showData title 971 v3.3-rc4 sites in Linux 7.4 (from §3 abstract)
    "Files removed or moved" : 256
    "Functions absent" : 110
    "Outside both x86_64 2026 scopes" : 440
    "Re-testable in fully checked files" : 162
    "In two partially checked files" : 3
```

| Measure | 2012 (v3.3-rc4) | 2026 (Linux 7.4) | Source |
|---|---:|---:|---|
| Sites per 1,000 files | 173.8 | 392.7 (×2.26) | §3 abstract |
| Sites per 1,000 files, matched scope | 129.6 | 465.1 | §3 abstract |
| Null-pointer share of sites | 49.6% | 4.8% | §3 abstract |
| Sites reported as error | 62.1% | 19.5% | §3 abstract |
| Re-testable sites that persist | — | 27 / 162 (16.7%) | §3 abstract |

```mermaid
xychart-beta
    title "Smatch site density per 1,000 checked files (from §3 abstract)"
    x-axis [ "2012 all", "2026 all", "2012 matched", "2026 matched" ]
    y-axis "Sites per 1,000 files" 0 --> 500
    bar [173.8, 392.7, 129.6, 465.1]
```

> [!TIP]
> The cover letter (§6) is folded below — expand it to copy the full text.

---


> **R6 (R5-review fixes + research-tone revision)**: no new measurement. Applies the
> independent R5 review (W1 ISA-only breakdown, W5 wording, W4 generalisation bound,
> D1 AI disclosure, W6 Fig. 1(b) label) and the author's research-tone revision with
> page 4 filled (94–95%, columns balanced). Title unchanged
> (*“Bounding Static-Analysis Drift Across Linux Kernel Releases: An Empirical Study of
> Smatch on x86_64 and ARM64”*); tag **`esl-r6`**. Abstract, disclosure and $ are the
> R6 text below (re-copied from `paper/main.tex`). Suggested short repository name for
> the rename: **`smatch-linux-drift`**.

> ## ⚠️ First item — do this in the GitHub web UI **before** pressing Submit
>
> 1. **Switch `leemgs/smatch-linux33-warnings` from private to public.**
> 2. **Rename it to `smatch-linux-drift`** (Settings → Repository name).
>    The app token got HTTP 403 on `gh repo rename`, so this has to be done in the
>    browser. GitHub redirects the old URL (`.../smatch-linux33-warnings`) to the new
>    one, so the URL printed in the manuscript keeps resolving; the annotated tag
>    `esl-r6` moves with the repository.
> 3. Optionally, after the rename, replace the URL/name in `paper/main.tex`
>    (Acknowledgement → *Data and Code Availability*) with `smatch-linux-drift`,
>    rebuild, and re-tag `esl-r6` — the text currently says the repository is
>    "available to reviewers during review and public no later than acceptance", which
>    is accurate in both states.
>
> This revision did **not** change repository visibility or the repository name.

* **Manuscript**: “Bounding Static-Analysis Drift Across Linux Kernel Releases: An Empirical
  Study of Smatch on x86_64 and ARM64”
* **Author**: Geunsik Lim (Sungkyunkwan University, Suwon, Republic of Korea; leemgs@g.skku.edu)
* **Repository**: `leemgs/smatch-linux33-warnings` (→ `smatch-linux-drift`),
  release tag **`esl-r6`**, MIT License
* **Status**: **prepared, NOT submitted.** Nothing was submitted to the IEEE Author
  Portal from this workspace.
* **PDF to upload**: `paper/main.pdf` (4 pages), exported copy:
  `/workspace/downloads/2026-12-26-ESL/smatch-r6-esl.pdf`
  (SHA-256 in `paper/SHA256` of the same folder, see §7)

## 1. Venue and cost terms (Traditional route — ₩0)

| Item | Rule |
|---|---|
| Venue | IEEE Embedded Systems Letters (ESL) — hybrid journal |
| Route | **Traditional (subscription) submission = $0 (₩0)**, no open-access APC |
| Open Access | **Do NOT select Open Access** (that carries an APC and is not needed) |
| Page limit | **4 pages maximum** including ALL figures, tables, and references (IEEEtran two-column, 10 pt) |
| Overlength | $125/page only after acceptance if >4 pages; initial submissions >4 pages are returned without review |
| Keywords | Up to **5** |
| Mandatory | Clear English; qualitative and/or quantitative comparison with closely related prior work; **Acknowledgments must include the AI Usage Disclosure** |

## 2. Mandatory-rule verification (all checked on the final PDF)

| # | Rule | Where satisfied | Verified |
|---|---|---|---|
| 1 | ≤ 4 pages including figures, tables, references | `paper/main.pdf`: **exactly 4 pages** | ✅ |
| 2 | ≤ 5 Index Terms | 5 terms (§4 below) | ✅ |
| 3 | Comparison with closely related prior work | Sec. II + Table I (Smatch, Sparse, Coccinelle, Coverity, Clang SA, KASAN, this study; per-1k column, N/R where no common denominator) | ✅ |
| 4 | Acknowledgments include AI Usage Disclosure (tool + role) | Acknowledgment, *AI Usage Disclosure* (§5 below) | ✅ |
| 5 | Ethics: no fabricated numbers/experiments/citations | every number regenerated by the scripts from `data/raw/` (SHA-256 pinned); `python3 scripts/test_parser.py` passes; limitations in Sec. V | ✅ |
| 6 | No overfull boxes / undefined refs / `??` | `paper/main.log`: 0 overfull, 0 undefined; 0 `??` in PDF text; page 4 columns balanced (left 748.3 pt, right 732.1 pt of 748 pt text height) | ✅ |
| 7 | Reproducibility claim consistent with access | Data and Code Availability says "available to reviewers during review and public no later than acceptance" — accurate while private **and** after the public switch | ✅ |

## 3. Metadata to paste into the portal

| Field | Value |
|---|---|
| Title | Bounding Static-Analysis Drift Across Linux Kernel Releases: An Empirical Study of Smatch on x86_64 and ARM64 |
| Author | Geunsik Lim |
| Affiliation | Sungkyunkwan University, Suwon, Republic of Korea |
| E-mail | leemgs@g.skku.edu |
| Manuscript type | Research Letter (4 pages) |
| Subject area | Verification, Testing, Static Analysis / OS, Middleware, Kernel |
| Submission route | **Traditional (non-Open Access)** — APC $0 |
| Conflicts of interest | None |
| Commitment | Not published or under consideration elsewhere |

### Abstract (plain text, as in the PDF)

Static-analysis warnings are a direct record of what a checker reports; unlike curated
bug counts, the raw stream exposes the analysis pipeline itself. We study Smatch on
Linux longitudinally and across architectures: an archived v3.3 release-candidate
stream (February 2012; 971 distinct sites at rc4) and Linux 7.4 anchors (20 December
2026, Smatch b8652e7d): x86_64 defconfig (2,977 files; 1,169 sites) and an embedded
ARM64 scope (15 directories; 1,884 files; 587 sites). Within a cycle it is almost
frozen: 876 of 897 function-level diagnostics (97.7%; CI 96.4–98.5%) persist across
all three snapshots; two of 13 disappearances match verified fixes. Across endpoints
it drifts: density is 2.26 times higher (173.8→392.7 per 1,000 files; matched
129.6→465.1), null-pointer is 4.8% versus 49.6%, dead-code (38.5%) and logic/other
(41.0%) lead, and 19.5% of sites are error versus 62.1%—partly checker-driven (9 of 28
2012 templates recur). Of the 971 sites, 256 (26.4%) lie in files removed or moved,
110 (11.3%) in absent functions, 440 (45.3%) outside both x86_64 2026 scopes; of the
162 re-testable sites in fully checked files (3 more in two partially checked files),
27 (16.7%) persist—24/54 dead-code against 3/60 null-pointer, and 19/46 against 2/31
within shared templates. Across ISAs the stream is nearly invariant: on the 303 shared
files, 222 of 255 sites (87.1%) are identical; the embedded driver directories of the
ARM64 scope (1,453 files) carry 225.1 sites per 1,000 files. Re-checks reproduced all
91 x86_64 (108 files) and 66 ARM64 sites (110 files).

## 4. Index Terms (5, alphabetical)

1. empirical study
2. Linux kernel
3. Smatch
4. software verification
5. static analysis

## 5. AI Usage Disclosure (exact text in the manuscript)

> *AI Usage Disclosure:* A large-language-model-based AI assistant was used to support
> analysis-script verification, table and figure formatting, and language editing
> across Sections I–VI; the author reviewed all code, data, and outputs and takes
> full responsibility for the content.

*Conflicts of Interest:* The author declares no competing interests.

*Data and Code Availability:* Archive, 2026 run records (`data/raw/linux74/`,
`data/raw/linux74-arm64/`), scripts, tables, figures, source:
`https://github.com/leemgs/smatch-linux33-warnings` (tag `esl-r6`), MIT License;
available to reviewers during review and public no later than acceptance.

## 6. Cover letter (draft — ready to paste)

<details>
<summary>Cover letter draft — full text, ready to paste</summary>


> Dear Editor-in-Chief, IEEE Embedded Systems Letters,
>
> Please consider the enclosed 4-page letter, **“Bounding Static-Analysis Drift
> Across Linux Kernel Releases: An Empirical Study of Smatch on x86_64 and ARM64,”** by Geunsik Lim
> (Sungkyunkwan University), for publication in IEEE Embedded Systems Letters.
>
> Smatch is a widely used static-analysis tool for the Linux kernel, yet the raw
> warning stream it produces is rarely published in a re-derivable form; to our
> knowledge, none has been tracked over a year-scale span. This letter reports a
> reproducible longitudinal study of Smatch diagnostics on Linux v3.3 release
> candidates (February 2012; 5,567–5,586 checked C files per snapshot; 971 distinct
> sites at rc4) and a freshly executed 2026 anchor on Linux 7.4 (20 December 2026)
> with Smatch commit `b8652e7d` under `x86_64_defconfig` (2,977 completed files,
> 1,169 distinct sites, 392.7 sites per 1,000 files, ×2.26 the 2012 rate). Within
> the release cycle the 2012 stream is almost frozen (876 of 897 function-level
> diagnostics, 97.7%, persist across all three snapshots), whereas across the two
> measured endpoints the stream differs: the reported mix is led by dead-code
> (38.5%) and logic/other (41.0%) where null-pointer was 49.6% and is 4.8%, and
> 80.1% of diagnostics are now `warn` — partly checker evolution (9 of 28 2012
> templates recur in 2026). Of the 971 v3.3-rc4 sites we classify the 14-year fate
> in 7.4: 256 (26.4%) in files removed or moved, 110 (11.3%) in functions whose
> symbol is gone, 440 (45.3%) outside both x86_64 2026 scopes, and of 162 fully re-tested sites 27
> (16.7%) persist and 135 (83.3%) are no longer reported; the class gap survives
> within templates present in both years (19/46 vs 2/31). A `C=2` determinism
> re-check reproduced 91 of 91 sites (108 files; 3.6% of files, 7.8% of sites). A
> second 2026 anchor cross-compiles the same tarball for ARM64 over 15 embedded driver
> directories (arm64 defconfig; 1,884 files, 587 sites, 311.6 per 1,000 files), and on
> the 303 files completed under both defconfigs 222 of 255 sites (87.1%) are identical
> across x86_64 and ARM64.
>
> The letter positions these results against related tools and studies (Sparse,
> Coccinelle, Coverity, the Clang Static Analyzer, KASAN, and prior Linux fault
> studies) in Section II and Table I, and states threats to validity honestly.
>
> The manuscript is 4 pages including 1 figure (3 panels), 4 tables, and 15
> references, with 5 index terms. It has not been published or submitted elsewhere.
>
> **Submission route and cost.** I am submitting through the **Traditional
> (non-Open Access)** route; no open-access APC is requested, and Open Access will
> not be selected.
>
> **AI usage disclosure** (also in the Acknowledgment): A large-language-model-based
> AI assistant was used to support analysis-script verification, table and figure
> formatting, and language editing across Sections I–VI; the author reviewed all
> code, data, and outputs and takes full responsibility for the content.
>
> **Data and code availability.** The raw archived logs, the 2026 run records, the
> parser, the derived tables, the figures, and the manuscript source are in
> `https://github.com/leemgs/smatch-linux33-warnings` (tag `esl-r6`, MIT License).
> The repository is available to the editors and reviewers during review and will
> be public no later than acceptance.
>
> Sincerely,
> Geunsik Lim
> Sungkyunkwan University, Suwon, Republic of Korea
> leemgs@g.skku.edu

</details>


## 7. Files to upload / keep

| File | Purpose |
|---|---|
| `paper/main.pdf` | 4-page manuscript to upload (SHA-256 recorded in `paper/SHA256`) |
| `/workspace/downloads/2026-12-26-ESL/smatch-r6-esl.pdf` | exported copy of the same PDF for the user |
| `/workspace/downloads/2026-12-26-ESL/review-smatch-r5-esl.md` | R5 blind review that R6 answers |
| `notes/r6-review-and-tone-update.md` | R6 change log (repository side) |

Before upload re-check: `pdfinfo paper/main.pdf | grep Pages` → 4; search the PDF for
`??` → none.

## 8. Video Graphical Abstract (needed only when the paper enters Minor Revision)

ESL requires a video graphical abstract (video + caption ≤ 1,800 characters +
overlay image) at the Minor Revision stage. Outline (not produced yet):

* **Length**: 15–30 s, silent or with a short English narration; 16:9 or 4:3.
* **Overlay/first frame**: Fig. 1(a)(b)(c) panel combined into one 1920×1080 still
  (title, the three numbers 97.7% · 16.7% · ×2.26).
* **Storyboard**
  1. 0–5 s — title card: Linux v3.3-rc (2012) → Linux 7.4 (2026) × Smatch `b8652e7d`.
  2. 5–12 s — 2012 stream is almost frozen: 876/897 (97.7%) persist across three
     snapshots; two of 13 disappearances match upstream fixes.
  3. 12–20 s — 14 years later: density ×2.26 (173.8 → 392.7 per 1k); mix shifts,
     partly checker-driven (9 of 28 templates recur; null-pointer 49.6% → 4.8%).
  4. 20–27 s — 14-year fate of the 971 sites: 27/162 (16.7%) persist, 135/162
     (83.3%) no longer reported, within-template gap 19/46 vs 2/31.
  5. 27–30 s — one line: pinned checker revision + raw logs + determinism re-check.
* **Caption (≤ 1,800 chars, draft)**
  > Fourteen years of Smatch warnings on Linux: the 2012 v3.3 release-candidate
  > stream (971 distinct sites) is almost frozen within the cycle (876 of 897
  > function-level diagnostics, 97.7%, persist across three snapshots), yet across
  > the two measured endpoints (v3.3-rc4, 2012 vs Linux 7.4, 20 December 2026,
  > Smatch b8652e7d) the stream differs: site density is 2.26 times higher (173.8
  > → 392.7 per 1,000 checked files; matched scope 129.6 → 465.1), null-pointer is
  > 4.8% of sites versus 49.6%, dead-code (38.5%) and logic/other (41.0%) lead, and
  > 19.5% of sites are reported error versus 62.1% — partly checker-driven (9 of
  > 28 2012 templates recur in 2026). Of the 971 sites, 256 lie in files removed
  > or moved, 110 in functions whose symbol is gone, 440 out of scope, and of the
  > 162 re-testable sites in fully checked files 27 (16.7%) persist and 135
  > (83.3%) are no longer reported; the class gap remains within templates present
  > in both years (19/46 for “ignoring unreachable code.” vs 2/31 for “we
  > previously assumed ‘X’ could be null”). A C=2 determinism re-check reproduced
  > 91 of 91 sites (108 files, 3.6%; 91 sites, 7.8%). Every number is regenerated
  > from archived logs and run records (tag esl-r6, MIT License).
* **Tools**: the same figure pipeline (`scripts/make_figures.py`, Fig. 1 assets) can
  be exported as PNG frames for the video; no new measurement is required.

## 9. Optional next steps after submission (not part of R4)

* Stratified hand-label sample (e.g. 50–100 diagnostics, 2 raters) to report a
  sampled false-positive rate (review BP-10).
* Catch-all 2026 scope beyond the six 2012 core directories to raise the re-testable
  share above 17%.
* A DOI archive (Zenodo) of tag `esl-r6` once the repository is public.
