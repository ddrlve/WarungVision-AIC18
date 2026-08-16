# docs

Methodology documentation and AIC COMPFEST 18 competition reference material.

## Contents

```
METODOLOGI.md                          dataset strategy, model development flow, code
                                        integration flow (tracked in git)
[AIC] AI Innovation Challenge.pdf      competition rulebook (local reference only, not
                                        tracked in git, see .gitignore)
Laporan_Timnya Olip - Lisa Olivia.pdf  unrelated academic paper (retail CCTV behavior
                                        analysis) that happens to sit in this folder;
                                        not an AIC submission template, local reference
                                        only, not tracked in git
Proposal_AIC_COMPFEST.docx             qualifying-round proposal, editable source
                                        (local working file, not tracked in git)
Proposal_AIC_COMPFEST.pdf              qualifying-round proposal, submission-ready export
                                        (local working file, not tracked in git)
```

`METODOLOGI.md` is the primary reference for why the WarungVision pipeline is shaped as
Detection + Embedding Retrieval (not a closed-set classifier), which dataset powers each
stage (SKU-110K for detection, RPC for embedding), and how the models trained on Kaggle get
integrated into the backend/frontend services. Read it before changing the core
architecture in `backend/app/`.

The rulebook requires the qualifying-round proposal as a PDF, max 20 pages excluding
cover, bibliography, and appendix, covering: group name and innovation title, background,
development goals and benefits, methodology (dataset flow, per-feature model development
flow, code integration flow), alternative methods considered, and a conclusion. The
submission deadline is 25 August 2026, 23:55 WIB, alongside the GitHub repo link, a Proof
of Work video, and a promotional video, per the rulebook.

The PDF and DOCX files here are working references, not distributed through git (see the
`docs/*.pdf` / `docs/*.docx` rules in the repo-root `.gitignore`); only `METODOLOGI.md` and
this `README.md` are tracked.
