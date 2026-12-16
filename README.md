# Specification-driven human-supervised AI-assisted research in operations research

[Working manuscript and data on GitHub Pages](https://cvictorr2508.github.io/spec-driven-human-ai-research-or/)

This project examines how three related OR projects document the relationship between a scientific specification, an implementation, its verification, and a researcher's decision. The release combines a public PR inventory with a purposive episode audit. The manuscript is a working research version. The public record currently supports descriptive findings about verification, decisions and provenance.

## Evidence and methods

- [Documentary audit protocol](appendix/protocol.md)
- [Data dictionary and collection notes](appendix/README.md)
- [Episode register](appendix/data/episodes.csv) and [source register](appendix/data/evidence-sources.csv)
- [Editorial assessment](appendix/editorial.md)

## Rebuild

Use Python 3.10 or later and Quarto 1.9 with a TeX distribution that provides pdfLaTeX. Run these commands at the repository root.

```sh
python scripts/analyze.py
python scripts/prepare_word.py
quarto render
```

The analysis regenerates the PR screening tags and included manuscript tables from the frozen public CSV inputs. Use `python scripts/analyze.py --check` to verify that derived files match. The Word script generates a reference document from the Pandoc default and applies the journal's published page and body styles. Quarto writes the website, working PDF and editable Word manuscript to `_manuscript/`. The Actions workflow verifies, renders and deploys the same source from `main`.

The [timeline figure](figures/documentary-timeline.pdf) is available as a vector PDF. To regenerate it and the 600 dpi PNG used in the manuscript, run `python scripts/plot_timeline.py` with ReportLab and Poppler available.

The collector supports a new API snapshot. Use a separate output directory when reproducing the collection and specify the snapshot cut-off in UTC.

```sh
python scripts/collect_inventory.py --files --cutoff 2026-12-15T13:37:12Z --output snapshot-check
```

GitHub REST exposes PR descriptions, branch heads and changed paths as of retrieval. A later query can reconstruct the historical status using timestamps but can return updated live metadata. The frozen CSVs therefore serve as the analytical input. An authenticated GitHub connection provides the request quota needed for the full changed-path census.

## Template provenance

The project follows the Quarto Manuscript and deploy workflow structure used in [quarto-sbc](https://github.com/cvictorr2508/quarto-sbc/tree/88eaa11eeee9f86cd8594466e4644b321c8d7b75). The default PDF uses the journal's published page and type dimensions for working review.

The [Wiley LaTeX working PDF](formats/m04-wiley.pdf) was built from the manuscript using the official publisher-wide `WileyDesign.zip` retrieved from Wiley Author Services on 16 December 2026. The copy supplied by the researcher has the same SHA-256, `23c66ffb5491b0a228e47b7cf2f5247d878c71cdf7bcfb27913ebc376c765935`. The archive contains Wiley's standard `USG.cls` v6.0 in a folder labelled `OD-TwoColumn (Nov 2026)`. The exporter uses the original class and the author-date references generated from the Quarto source. Run it after `quarto render` and provide a writable output folder. TeX Live needs the dependencies loaded by the Wiley class, including `dashrule`, `stix2-type1`, `tikzpagenodes`, `ifoddpage` and `boites`.

```sh
python scripts/build_wiley.py /path/to/WileyDesign.zip /path/to/wiley-build
```

The Wiley PDF is a build artifact committed for GitHub Pages. This edition uses the manuscript content from [e5b3e7b](https://github.com/cvictorr2508/spec-driven-human-ai-research-or/commit/e5b3e7bb819a9995d80748718a36811e08eed615). When updating the Wiley edition, regenerate the PDF and copy it to `formats/m04-wiley.pdf`. The generic package and the ZIP linked by the ITOR author guidelines have separate download URLs. The journal's ZIP remained inaccessible in this audit. Equivalence with its submission example is unverified. [Wiley Author Services](https://authors.wiley.com/author-resources/Journal-Authors/Prepare/latex-template.html) · [ITOR author guidelines](https://onlinelibrary.wiley.com/page/journal/14753995/homepage/forauthors.html) · [ITOR macro ZIP](https://onlinelibrary.wiley.com/pb-assets/assets/14753995/itor-1778264085460.zip).
