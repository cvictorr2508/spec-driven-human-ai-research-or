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

The project follows the Quarto Manuscript and deploy workflow structure used in [quarto-sbc](https://github.com/cvictorr2508/quarto-sbc/tree/88eaa11eeee9f86cd8594466e4644b321c8d7b75). The local PDF extension uses the journal's published page and type dimensions for working review. The journal specifies a separate official macro package for LaTeX submissions. [ITOR author guidelines](https://onlinelibrary.wiley.com/page/journal/14753995/homepage/forauthors.html).
