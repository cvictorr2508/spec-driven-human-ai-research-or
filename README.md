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

## ITOR LaTeX edition

The [ITOR LaTeX manuscript](formats/m04-itor.pdf) uses the journal's official class. The revision uses the vendored APA 7th edition CSL style for citations and references in all formats. The [format comparison](appendix/itor-format.md) documents the adaptation. The Quarto project and deployment follow the structure used in [quarto-sbc](https://github.com/cvictorr2508/quarto-sbc/tree/88eaa11eeee9f86cd8594466e4644b321c8d7b75).

Build the ITOR edition with Quarto and pdfLaTeX. Supply the original `itor.zip` and a writable destination.

```sh
python scripts/build_itor.py /path/to/itor.zip /path/to/itor-build
```

When changing the manuscript, regenerate the journal PDF and copy it into `formats/m04-itor.pdf` before publishing. The Pages workflow checks that the deployed copy matches the repository artifact and that the manuscript page links to it. [ITOR author guidelines](https://onlinelibrary.wiley.com/page/journal/14753995/homepage/forauthors.html) · [ITOR macro ZIP](https://onlinelibrary.wiley.com/pb-assets/assets/14753995/itor-1778264085460.zip).

## Earlier Wiley LaTeX edition

The [generic Wiley working PDF](formats/m04-wiley.pdf) preserves the earlier comparison version. It uses the publisher-wide `WileyDesign.zip`, SHA-256 `23c66ffb5491b0a228e47b7cf2f5247d878c71cdf7bcfb27913ebc376c765935`. Its manuscript content corresponds to [e5b3e7b](https://github.com/cvictorr2508/spec-driven-human-ai-research-or/commit/e5b3e7bb819a9995d80748718a36811e08eed615). To rebuild that edition, render the corresponding Quarto source and run the Wiley exporter. The required Wiley class dependencies include `dashrule`, `stix2-type1`, `tikzpagenodes`, `ifoddpage` and `boites`. [Wiley Author Services](https://authors.wiley.com/author-resources/Journal-Authors/Prepare/latex-template.html).

```sh
python scripts/build_wiley.py /path/to/WileyDesign.zip /path/to/wiley-build
```
