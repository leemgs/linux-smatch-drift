# linux-smatch-drift docs

> Submission paperwork for the Smatch drift letter to IEEE Embedded Systems Letters (ESL). It records what to check, paste and upload on the Traditional route in the R6 snapshot; the research data, scripts and change logs live elsewhere in the repository.

> **Version boundary:** this index describes the archived R6 checklist, not the current author-portal status or latest approved manuscript. Later revisions and submission records must be verified independently.

![Dashboard of the archived R6 ESL checklist: 4 of 4 pages, 5 of 5 index terms, 7 of 7 mandatory rules recorded as verified; 14-year fate of the 971 sites and headline measures](figures/esl-r6-checklist-dashboard.svg)

<sub>📊 Snapshot dashboard of the archived R6 checklist (<a href="figures/make_figures.py"><code>figures/make_figures.py</code></a>), values from the checklist itself — a historical record under the version boundary above, not live portal status.</sub>

## At a glance

| Item | Value | Source |
|---|---|---|
| Documents | **1** (ESL submission checklist, R6) | this folder |
| Target venue | IEEE Embedded Systems Letters — Traditional route, $0 | checklist §1 |
| Release tag | `esl-r6` | checklist header; root README |
| Status at R6 snapshot | Prepared · not submitted **in that checklist** | historical checklist header; not live portal evidence |
| Mandatory-rule checks at R6 | 7 / 7 recorded as verified | checklist §2; recheck for later revisions |
| Related change logs | 5 R-notes + 1 superseded R3-era checklist in `notes/` | root README layout table |

## Structure map

```mermaid
flowchart LR
    RAW["data/raw/<br/>2012 archive + Linux 7.4 runs"] --> SCR["scripts/<br/>parser, tables, figures"]
    SCR --> PAPER["paper/main.tex<br/>paper/main.pdf, 4 pages"]
    NOTES["notes/r2 ... r6<br/>revision change logs"] --> PAPER
    PAPER --> CHK["docs/submission-esl-traditional-0usd.md<br/>rules, metadata, cover letter"]
    OLD["notes/esl-submission-checklist.md<br/>R3-era, superseded"] -.-> CHK
    CHK --> PORTAL["IEEE Author Portal<br/>Traditional route"]
```

## Revision timeline (release tags)

```mermaid
timeline
    title ESL manuscript revisions covered by this R6 checklist
    R3 esl-r3 : Linux 7.4 anchor + 14-year fate
    R4 esl-r4 : Best-Paper upgrade
    R5 esl-r5 : ARM64 embedded run + cross-architecture comparison
    R6 esl-r6 : R5 review fixes + research-tone revision
```

## Document catalog

| Document | What it contains | Date | Read it when |
|---|---|---|---|
| [submission-esl-traditional-0usd.md](submission-esl-traditional-0usd.md) | R6 checklist: first web-UI step, venue cost rules, 7 mandatory-rule checks, portal metadata, abstract, index terms, AI disclosure, cover letter, upload list, video-abstract outline | R6 (`esl-r6`) | right before submitting, or when ESL asks for a Minor Revision video |
| [figures/esl-r6-checklist-dashboard.svg](figures/esl-r6-checklist-dashboard.svg) | One-picture dashboard of the archived R6 checklist (rule/limit cards, 971-site fate donut, persistence, density and share bars); regenerate with [`make_figures.py`](figures/make_figures.py) | 2027-01-02 (R6 data) | for a quick look at what the R6 snapshot recorded |
| [`../notes/r6-review-and-tone-update.md`](../notes/r6-review-and-tone-update.md) | R6 change log (repository side) | R6 | to see what R6 changed |
| [`../notes/esl-submission-checklist.md`](../notes/esl-submission-checklist.md) | R3-era checklist, superseded by the file above | R3 | only for history |

## Where to start

1. **Before anything else** — the ⚠️ *First item* callout in the checklist (repository visibility and name).
2. **Confirm the PDF** — §2 rule table and the §7 re-check line (`pdfinfo` → 4 pages, no `??`).
3. **Fill the portal** — §3 metadata and abstract, §4 index terms, §5 disclosure text.
4. **Send** — §6 cover letter (folded) and §7 upload list.
5. **After review** — §8 video graphical abstract outline, §9 optional next steps.
