# DOI / Reference Verification Report — IEEE Embedded Systems Letters

**Manuscript:** IEEE-ESL-Dec-26-1206  
**Title:** Bounding Static-Analysis Drift in Linux: Smatch Across 14 Years  
**Author:** Geunsik Lim  
**Repository:** `leemgs/linux-smatch-drift` (baseline commit `e2b9284`)  
**Verification date:** December 31, 2026 (all "Accessed" dates in the manuscript use this date)  
**Trigger:** IEEE ESL Editorial Office notice of unsubmission (2026-12-30 19:45 UTC / 2026-12-31 04:45 KST, Gmail id `1a2c87ca39a1e7fd`) listing 11 references that "cannot be verified by DOI" and asking the author to "verify these are accurate and update any that need updating before resubmission."

## 1. Summary

* All 11 flagged references were re-verified live against Crossref (`api.crossref.org`), publisher pages (ACM, USENIX, HAL), the Linux Kernel Archive, kernel.org, docs.kernel.org, GitHub (API), and the original PDF/slide files.
* **2 flagged references have a real DOI** (both ACM): Engler *et al.* 2001 (SOSP) and Bessey *et al.* 2010 (Commun. ACM). Both DOIs were resolved through the Crossref works API and the returned metadata (authors, title, venue, volume/issue, pages, year) matched the manuscript entry. They are now printed in the references as `doi: ...`.
* **4 flagged references are papers/slides without any DOI** (USENIX ATC '24, USENIX ATC '18, LinuxCon North America 2015 slides, Linux Symposium 2011). No DOI exists for these items; a verified official URL is given instead, with `[Online]. Available: ... Accessed: Dec. 31, 2026.`
* **5 flagged references are web/blog/repository/documentation/mailing-list items** that never had a DOI. All had an existing URL; each URL was checked live (HTTP 200 or direct content fetch) and an accessed date was added.
* No title, author, venue, page, or year error was found in any of the 11 entries. No entry was removed or replaced.
* **No DOI was invented.** Items without a DOI are reported as "DOI none (web/non-DOI source)".
* The rebuilt 4-page PDF is still **exactly 4 pages** (IEEE ESL limit), 0 overfull boxes, 0 undefined references, 0 `??`.

## 2. Item-by-item verification (the 11 references named by IEEE ESL)

| # | Ref | Bib key | Previous value in `references.bib` | Live verification result | Verified identifier / URL | Change made |
|---|-----|---------|------------------------------------|--------------------------|---------------------------|-------------|
| 1 | [1] | `engler2001` | Engler, Chen, Hallem, Chou, Chelf, "Bugs as deviant behavior: A general approach to inferring errors in systems code," Proc. 18th ACM SOSP, 2001, pp. 57–72. **No DOI.** | Crossref `10.1145/502034.502041`: title "Bugs as deviant behavior", authors Dawson Engler, David Yu Chen, Seth Hallem, Andy Chou, Benjamin Chelf; Proc. 18th ACM Symp. Operating Systems Principles (SOSP '01), Banff, Canada, Oct. 2001; pp. 57–72. Matches. | DOI: **10.1145/502034.502041** (ACM) | Added `note = {doi: 10.1145/502034.502041}` → prints "… pp. 57–72, doi: 10.1145/502034.502041." |
| 2 | [3] | `lissy2011` | Lissy, Laurière, Martineau, "Verifications around the Linux kernel," Proc. 2011 Linux Symposium, Ottawa, ON, Canada, 2011, pp. 37–46. No URL, no accessed date. | Official proceedings PDF (kernel.org, `ols2011-lissy1.pdf`) downloaded: 10 pages, first page numbered 37, last page 46; exact title "Verifications around the Linux kernel"; authors Alexandre Lissy, Stéphane Laurière, Patrick Martineau. HAL record `hal-01025772` (13th Linux Symposium) has **no DOI** (`doiId_s` empty). Blog/proceedings entry has no DOI. | **DOI: none.** URL: https://www.kernel.org/doc/ols/2011/ols2011-lissy1.pdf (HTTP 200; also archived at https://hal.science/hal-01025772) | Added `[Online]. Available: https://www.kernel.org/doc/ols/2011/ols2011-lissy1.pdf. Accessed: Dec. 31, 2026.` |
| 3 | [4] | `carpenter2015` | D. Carpenter, "Smatch static analysis tool overview," Oracle Linux Blog, Dec. 2015. URL present, **no accessed date**. | Page fetched live: title "Smatch Static Analysis Tool Overview", by Dan Carpenter, December 10, 2015, Oracle Linux Blog. Existing URL is correct and live (Oracle returns HTTP 403 to scripted `curl` due to bot protection, but the page content is served normally to a browser-class fetch). | **DOI: none** (blog). URL: https://blogs.oracle.com/linux/smatch-static-analysis-tool-overview-by-dan-carpenter | Added `Accessed: Dec. 31, 2026.` |
| 4 | [5] | `smatchdoc` | "Smatch documentation," `Documentation/smatch.rst`, Smatch project repository. URL present, no accessed date. | File exists in the upstream repository: GitHub API `repos/error27/smatch/contents/Documentation/smatch.rst` (blob `f209c8fb…`, 2,870 bytes); blob URL returns HTTP 200. Documentation has no DOI. | **DOI: none** (project documentation). URL: https://github.com/error27/smatch/blob/master/Documentation/smatch.rst | Added `Accessed: Dec. 31, 2026.` |
| 5 | [7] | `torvalds2012` | L. Torvalds, "Linux 3.3 release," Linux Kernel Mailing List, Mar. 2012. URL present, no accessed date. | Archive page fetched: "Linux-Kernel Archive: Linux 3.3 release — From: Linus Torvalds — Date: Sun Mar 18 2012 21:26:04 EST" (HTTP 200). Mailing-list message has no DOI. | **DOI: none** (LKML message). URL: https://lkml.iu.edu/hypermail/linux/kernel/1203.2/00881.html | Added `Accessed: Dec. 31, 2026.` |
| 6 | [9] | `smatch2026` | D. Carpenter and contributors, "Smatch repository, commit b8652e7d (branch devel)," GitHub, Nov. 2026. URL present, no accessed date. | GitHub API: commit `b8652e7d47daef1ff8e24ad23f2684d3ac284eab` dated 2026-11-12T06:18:19Z and is the head of branch `devel` (`commits/b8652e7d/branches-where-head` → `devel`). Description accurate. Repository URL HTTP 200. No DOI for the repository. | **DOI: none** (GitHub repository). URL: https://github.com/error27/smatch | Added `Accessed: Dec. 31, 2026.` |
| 7 | [10] | `sparsedoc` | "Sparse," Linux kernel documentation, `Documentation/dev-tools/sparse.rst`. URL present, no accessed date. | Page fetched live: "Sparse — The Linux Kernel documentation" (Linux Kernel 7.4.0 docs), HTML source `Documentation/dev-tools/sparse.rst` (HTTP 200). No DOI. | **DOI: none** (kernel documentation). URL: https://docs.kernel.org/dev-tools/sparse.html | Added `Accessed: Dec. 31, 2026.` |
| 8 | [12] | `suzuki2024` | K. Suzuki, K. Ishiguro, K. Kono, "Balancing analysis time and bug detection: Daily development-friendly bug detection in Linux," Proc. 2024 USENIX Annual Technical Conference (USENIX ATC '24), 2024, pp. 493–508. No URL. | USENIX official presentation page and embedded BibTeX: Keita Suzuki (Keio Univ.), Kenta Ishiguro (Hosei Univ.), Kenji Kono (Keio Univ.), 2024 USENIX ATC 24, Santa Clara, CA, July 2024, pp. 493–508, ISBN 978-1-939133-41-0. Matches. USENIX proceedings papers are not assigned DOIs (no Crossref record). | **DOI: none** (USENIX proceedings). URL: https://www.usenix.org/conference/atc24/presentation/suzuki (HTTP 200) | Added `[Online]. Available: https://www.usenix.org/conference/atc24/presentation/suzuki. Accessed: Dec. 31, 2026.` |
| 9 | [13] | `konovalov2015` | A. Konovalov, D. Vyukov, "Kernel address sanitizer (KASAN): A fast memory error detector for the Linux kernel," LinuxCon North America, 2015. No URL. | Official Linux Foundation slide PDF downloaded: 49 slides, title "KernelAddressSanitizer (KASan) — a fast memory error detector for the Linux kernel", Andrey Konovalov and Dmitry Vyukov (Google), "LinuxCon North America 2015, July 18th 2015"; talk listed on the first author's site as LinuxCon North America, Seattle (Jul 18, 2015). No DOI for conference slides. | **DOI: none** (conference presentation slides). URL: https://events.static.linuxfound.org/sites/events/files/slides/LinuxCon%20North%20America%202015%20KernelAddressSanitizer.pdf (HTTP 200, `application/pdf`) | `howpublished` expanded to "LinuxCon North America, Seattle, WA, USA", `month = jul` added, and `[Online]. Available: <URL>. Accessed: Dec. 31, 2026.` added. |
| 10 | [14] | `lawall2018` | J. Lawall, G. Muller, "Coccinelle: 10 years of automated evolution in the Linux kernel," Proc. 2018 USENIX Annual Technical Conference (USENIX ATC '18), 2018, pp. 601–614. No URL. | USENIX official presentation page and embedded BibTeX: Julia Lawall and Gilles Muller (Sorbonne University/Inria/LIP6), 2018 USENIX ATC 18, Boston, MA, July 2018, pp. 601–614, ISBN 978-1-939133-01-4. Matches. USENIX papers have no DOI. | **DOI: none** (USENIX proceedings). URL: https://www.usenix.org/conference/atc18/presentation/lawall (HTTP 200) | Added `[Online]. Available: https://www.usenix.org/conference/atc18/presentation/lawall. Accessed: Dec. 31, 2026.` |
| 11 | [15] | `bessey2010` | Bessey, Block, Chelf, Chou, Fulton, Hallem, Henri-Gros, Kamsky, McPeak, Engler, "A few billion lines of code later: Using static analysis to find bugs in the real world," Commun. ACM, vol. 53, no. 2, pp. 66–75, 2010. **No DOI.** | Crossref `10.1145/1646353.1646374`: "A few billion lines of code later", Commun. ACM, vol. 53, no. 2, pp. 66–75, Feb. 2010; all 10 authors match the manuscript entry. Matches. | DOI: **10.1145/1646353.1646374** (ACM) | Added `note = {doi: 10.1145/1646353.1646374}` → prints "… pp. 66–75, 2010, doi: 10.1145/1646353.1646374." |

### Notes on items without a DOI

* **Lissy et al. 2011** — Linux Symposium proceedings (kernel.org / HAL) are not registered with Crossref; HAL record `hal-01025772` carries no DOI.
* **Suzuki et al. 2024** and **Lawall & Muller 2018** — USENIX Association does not assign DOIs to USENIX ATC papers; the official USENIX presentation URLs are the permanent citable links.
* **Konovalov & Vyukov 2015** — LinuxCon presentation slides have no DOI; the Linux Foundation slide PDF is the primary source.
* **Carpenter 2015 (blog)**, **Smatch documentation**, **Torvalds LKML message**, **Smatch GitHub repository**, **Linux kernel sparse documentation** — born-digital web/documentation/repository sources with no DOI; official URLs are given with `[Online]. Available: ... Accessed: Dec. 31, 2026.`

## 3. Files changed

| File | Change |
|------|--------|
| `paper/references.bib` | 11 flagged entries updated (2 DOI notes, 4 official URLs, 8 accessed dates; `konovalov2015` also got month/venue). No other entry touched. |
| `paper/main.tex` | Added `\usepackage{iftex}` + XeTeX-only `\usepackage{newtxtext}` guard in the preamble so the Tectonic/XeTeX build uses Times-clone text fonts (matching the pdfLaTeX IEEEtran layout and the 4-page limit); pdfLaTeX/Makefile path is unchanged. No body text changed. |
| `paper/main.pdf` | Rebuilt, 4 pages. SHA-256 `39f25ecac604b43b7c66f7ed575b99bc554ec1356d020d25e5a60be3953fe1cd`, 108,315 bytes. |
| `paper/SHA256` | Updated to the new `paper/main.pdf` SHA-256. |
| `doi_verification_report.md` | This report. |

## 4. Build verification

* Compiler: `/workspace/.tools/tectonic` (Tectonic, XeTeX; BibTeX run automatically). Log: 0 Overfull boxes, 0 undefined references/citations, no `??` in the PDF text.
* Page count: **4** (PyMuPDF), same as before; content ends at y ≈ 728 pt of 792 pt on page 4, inside the 4-page limit.
* Figures/tables/15 references all present; page 4 two columns balanced (left 728 pt / right 701 pt).
* IEEEtran bibliography style (`IEEEtran.bst`) ignores a BibTeX `doi` field, so DOI strings are placed in `note` and print in the reference text (verified in the PDF: refs [1] and [15] end with `doi: 10.1145/...`).

## 5. Resubmission notes for the IEEE ESL portal

1. Upload the rebuilt `paper/main.pdf` (4 pages, 108,315 bytes, SHA-256 `39f25eca…`); confirm the portal's PDF checker still reports 4 pages. Do not exceed 4 pages — the letter is at the limit (only ~20 pt of slack in the left column of p. 4).
2. The portal left the manuscript *unsubmitted*; the author needs to log in to the IEEE Author Portal / ScholarOne and complete the submission again (a new submission ID may be issued). Confirm the Traditional (non-Open Access, $0) route and the AI Usage Disclosure in the Acknowledgment.
3. For references with DOIs ([1] and [15]) the DOI is printed in the reference text. The other 9 flagged items genuinely have no DOI; their official URL + accessed date is printed instead, which is the IEEE reference style for online/non-DOI sources.
4. References [2] (Chou *et al.* 2001), [6] (Koyuncu *et al.* 2017) and [11] (Yoshimura & Kono 2016) were not flagged by the Editorial Office, but their Crossref-verified DOIs were added in the addendum round (Section 7): Chou 2001 `10.1145/502034.502042` (the canonical DOI; `10.1145/502039.502042` is a 301 redirect alias), Koyuncu 2017 `10.1145/3092703.3092713`, Yoshimura & Kono 2016 `10.2197/ipsjjip.24.573`.
5. Reference [8] (Linux 7.4 release, kernel.org tarball) was not flagged (it already carries an official URL); in the R8 round its duplicate date wording (`Dec. 2026, mainline, 20 December 2026`) was tidied to print a single date (`20 Dec. 2026, mainline`) — see Section 10.

## 6. Draft note to the Editorial Office (for the resubmission cover letter / reply)

> Dear Editorial Office,
>
> Thank you for your notice regarding manuscript IEEE-ESL-Dec-26-1206 ("Bounding Static-Analysis Drift in Linux: Smatch Across 14 Years"). We have verified all 11 references listed in your message against Crossref and the publishers' official pages and updated the manuscript before resubmission.
>
> * Two entries are ACM publications with registered DOIs, which are now included in the reference list: Engler et al., SOSP 2001, doi: 10.1145/502034.502041; Bessey et al., Commun. ACM 2010, doi: 10.1145/1646353.1646374.
> * Four entries are conference papers or presentation slides for which no DOI is assigned: Lissy et al., Linux Symposium 2011 (official proceedings PDF, kernel.org); Suzuki et al., USENIX ATC 2024 (official USENIX paper page); Konovalov and Vyukov, LinuxCon North America 2015 (official Linux Foundation slide PDF); and Lawall and Muller, USENIX ATC 2018 (official USENIX paper page). Each now gives the official URL with an accessed date (Dec. 31, 2026).
> * Five entries are web, documentation, repository, or mailing-list sources that have no DOI by nature (Carpenter's Oracle Linux Blog post, the Smatch documentation, Linus Torvalds' Linux 3.3 release message on LKML, the Smatch GitHub repository, and the kernel's sparse documentation). Their URLs have been re-checked and now include an accessed date (Dec. 31, 2026).
>
> All authors, titles, venues, and page numbers were confirmed against the original sources; no reference was removed or fabricated. The revised manuscript remains within the 4-page limit of IEEE Embedded Systems Letters.
>
> Sincerely,
> Geunsik Lim

## 7. Addendum: all 17 bib entries verified and pdfLaTeX build restored to 4 pages (2026-12-31, R7+)

The R7 commit updated only the 11 flagged entries and rebuilt `paper/main.pdf` with Tectonic/XeTeX. Two issues remained and were fixed in this addendum:

### 7.1 DOIs added for the remaining referenced papers (Crossref, live)

Every remaining entry of `paper/references.bib` was re-verified live (Crossref `api.crossref.org/works/<DOI>`, doi.org resolution, arXiv/GitHub/kernel.org/USENIX/ACM checks). No title, author, venue, year or page error was found. Verified DOIs were added as `note = {doi: ...}` to the three remaining cited papers (they now print in the reference list) and to the two uncited bib entries (kept in the bib for completeness; not printed because they are not cited):

| Bib key | Printed as | DOI (verified live) | Crossref check |
|---|---|---|---|
| `chou2001` | [2] | **10.1145/502034.502042** | SOSP '01, pp. 73–88, 2001, authors Chou, Yang, Chelf, Hallem, Engler. Note: the former alias 10.1145/502039.502042 returns HTTP 301 → this canonical DOI; the canonical record carries the page range 73–88. |
| `koyuncu2017` | [6] | **10.1145/3092703.3092713** | ISSTA 2017, pp. 237–248, 6 authors match. |
| `yoshimura2016` | [11] | **10.2197/ipsjjip.24.573** | J. Inf. Process. 24(3):573–582, 2016, Yoshimura & Kono match. |
| `palix2011` | (not cited) | **10.1145/1950365.1950401** | ASPLOS 2011, pp. 305–318, 6 authors match (added to bib only). |
| `johnson2013` | (not cited) | **10.1109/ICSE.2013.6606613** | ICSE 2013, pp. 672–681, 4 authors match (added to bib only). |

Other entries re-checked live in this round: the two R7 DOIs (Engler SOSP'01 `10.1145/502034.502041`, Bessey CACM `10.1145/1646353.1646374`), the 4 official URLs added by R7 (Lissy Linux Symposium PDF 200, Suzuki USENIX ATC '24 200, Lawall USENIX ATC '18 200, Konovalov LinuxCon slide PDF 200), the 5 web/doc sources (Torvalds LKML 200, Smatch doc blob 200, docs.kernel.org sparse 200, Smatch repo 200, linux-7.4 tarball 200), the Smatch commit `b8652e7d` (GitHub API: committer date 2026-11-12T06:22:17Z, head of branch `devel`) and the Oracle blog post (`carpenter2015`; Oracle returns 403 to scripted `curl` but the page was read live: title "Smatch Static Analysis Tool Overview", 10 December 2015, Dan Carpenter, Oracle Linux Blog).

### 7.2 pdfLaTeX build restored to 4 pages

The R7 edits (Accessed dates, 4 new URLs, 2 DOI notes) pushed the repository's default `make pdf` (pdfLaTeX + BibTeX, `paper/Makefile`) build to **5 pages**: the last two references ([14]–[15]) spilled onto page 5 (before R7 the same build was 4 pages, ending at y = 713.6 pt of 748.3 pt). The R7 4-page PDF had been produced with Tectonic/XeTeX + `newtxtext`.

To keep the manuscript within the 4-page IEEE ESL limit under the repository's default build (and under Tectonic), redundant wording was tightened in `paper/main.tex` (no number, table value, claim or citation removed; only wording such as "an eleven-file archive" → "an 11-file archive", "was used to support" → "supported", duplicated qualifiers, and caption/table notes shortened). The `iftex/newtxtext` preamble guard added by R7 is kept.

Build verification (pdfLaTeX, TeX Live via `/workspace/.TinyTeX/bin/x86_64-linux`):

* `pdflatex → bibtex → pdflatex → pdflatex`: **4 pages**, 0 Overfull, 0 undefined citations/references, 0 `??`; page 4 text ends at y = 728.6 pt (limit 748.3 pt; 20 pt slack), both columns balanced.
* Tectonic/XeTeX build of the same sources: **4 pages** (page 4 ends at y = 703.8 pt).
* All 15 printed references [1]–[15] present; DOIs print for [1], [2], [6], [11], [15]; URLs + accessed dates print for [3], [4], [5], [7], [9], [10], [12], [13], [14]; [8] keeps its kernel.org URL.
* `paper/main.pdf`: 178,261 bytes, SHA-256 `aab4de41b74a6057bf1c38b20d5b778435acb162d80381264adab5bd78c18a79`; `paper/SHA256` updated.

## 8. KASAN reference date clarification (2026-12-31)

Reference [13] retains its original slide URL and year (2015), but omits the month. The [original slide deck](https://events.static.linuxfound.org/sites/events/files/slides/LinuxCon%20North%20America%202015%20KernelAddressSanitizer.pdf) labels the date July 18, whereas the [Linux Foundation official event calendar](https://www.linuxfoundation.org/press/press-release/the-linux-foundation-announces-2015-events-schedule) lists LinuxCon North America in Seattle on August 17–19, 2015. Omitting the month avoids conflating the slide date with the conference dates. No other citation content or experimental result changed.

Rebuilt with pdfLaTeX/BibTeX: 4 pages, 15 printed references, all fonts embedded, no unresolved citations or overfull boxes. Updated PDF SHA-256: `11e1ec0962d558d030e902d6747e1ece9b9d40e287a05ede2e9fd1e50ab02a4d`.

## 9. AI tool disclosure clarification (2026-12-31)

The author confirmed Google Gemini for the previously disclosed research/manuscript preparation roles. OpenAI ChatGPT assisted with the editorial reference verification and correction; both tools are now named with distinct roles in Acknowledgment. No research claims or bibliography entries changed. The rebuilt PDF remains four pages with all 15 references and embedded fonts. Current PDF SHA-256: `296a8ca83a5798266123135c21785ce6d772ca7f3c47f4866747b9003a0782e1`.

## 10. Reference [8] date tidy and title update (2026-12-31, R8)

* Reference [8] (`linux74`) printed the release date twice ("Dec. 2026, mainline, 20 December 2026"). `month = dec` was changed to `month = {20 Dec.}` and the note now reads `mainline. [Online]. Available: ...`, so the entry prints once as "kernel.org, 20 Dec. 2026, mainline. [Online]. Available: https://cdn.kernel.org/pub/linux/kernel/v7.x/linux-7.4.tar.xz." (matching the style of [7]).
* All three remaining verified DOIs are printed in the manuscript: [2] `10.1145/502034.502042`, [6] `10.1145/3092703.3092713`, [11] `10.2197/ipsjjip.24.573` (Section 7).
* The author approved title option 2: the manuscript title is now "Bounding Static-Analysis Drift in Linux: Smatch Across 14 Years" (`\title` and hyperref `pdftitle` in `paper/main.tex`; README manuscript line updated).
* No research claim, number, table, or other reference changed. Rebuilt with pdfLaTeX/BibTeX: 4 pages, title renders on 2 lines, 15 printed references, 0 overfull boxes, 0 undefined citations/references, 0 `??`. Final `paper/main.pdf`: 177,876 bytes, SHA-256 `38a179c6c037fa1b3ba3671415fba268f651c6657a6d40c6c77027bcf0b79b11`; `paper/SHA256` updated.

## 11. AI Usage Disclosure wording trimmed (2026-12-31, R9)

* The author asked to remove the phrase "table and figure formatting," from the AI Usage Disclosure sentence in the Acknowledgment (`paper/main.tex`).
  * Before: `Google Gemini supported analysis-script verification, table and figure formatting, and language editing across Sections I--VI.`
  * After: `Google Gemini supported analysis-script verification and language editing across Sections I--VI.`
* No other sentence, number, title, table, or reference changed. Rebuilt with pdfLaTeX/BibTeX: 4 pages, 15 printed references, 0 overfull boxes, 0 undefined citations/references, 0 `??`. Final `paper/main.pdf`: 177,881 bytes, SHA-256 `97d119c0535adc03622c0dacde11cfe70eb5c6f06b18d4054240adea07a97e65`; `paper/SHA256` updated.
