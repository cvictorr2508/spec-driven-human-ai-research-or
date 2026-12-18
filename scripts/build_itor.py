"""Build an ITOR working manuscript from Quarto and the journal's supplied ZIP."""

import argparse
import hashlib
import re
import shutil
import subprocess
from pathlib import Path
from zipfile import ZipFile


ROOT = Path(__file__).resolve().parents[1]
ITOR_SHA256 = "b92bcbce60f371f23a3c724bd235ba6e5760d280765c002f1e7c7e2db379e653"
JOB = "m04-itor"
WORKFLOW_FIGURE = "human-ai-workflow.png"
HEADER = r"""
\makeatletter
\let\itor@kernelenddocument\enddocument
\makeatother
\documentclass{itor}
\makeatletter
% Retain current LaTeX and Natbib end-of-document hooks with the 2015 class.
\let\enddocument\itor@kernelenddocument
\AddToHook{enddocument/afterlastpage}{%
  \if@filesw
    \begingroup
      \advance\c@page\m@ne
      \immediate\write\@mainaux{\string\endpage{\thepage}}%
    \endgroup
  \fi}
\makeatother
\usepackage{array,booktabs,calc,longtable,needspace,etoolbox,float}
\usepackage{url}
\usepackage[hidelinks]{hyperref}
\urlstyle{same}
\newlength{\bibhang}
\setlength{\LTcapwidth}{\textwidth}
\AtBeginEnvironment{longtable}{\tablefont}
\providecommand{\tightlist}{\setlength{\itemsep}{0pt}\setlength{\parskip}{0pt}}
\setlength{\emergencystretch}{3em}
\makeatletter
% Printed GitHub footnotes need breakpoints within commit hashes.
\g@addto@macro\UrlBreaks{\do\0\do\1\do\2\do\3\do\4\do\5\do\6\do\7\do\8\do\9\do\a\do\b\do\c\do\d\do\e\do\f}
% Use the journal's title block with draft metadata in place of publisher metadata.
\renewcommand{\slugline}{{\small\centering\vspace*{-32pt}Working manuscript\par}}
\let\itor@originalplain\ps@plain
\def\ps@plain{\itor@originalplain\let\@oddfoot\@empty\let\@evenfoot\@empty}
\def\ps@headings{%
  \def\@evenhead{{\foliofont\thepage}\hfil{\rhfont M04 working manuscript}\hfil}%
  \def\@oddhead{\hfil{\rhfont M04 working manuscript}\hfil{\foliofont\thepage}}%
  \let\@evenfoot\@empty\let\@oddfoot\@empty}
\makeatother
\pagestyle{headings}
"""


def copy_journal_files(archive, destination):
    if hashlib.sha256(archive.read_bytes()).hexdigest() != ITOR_SHA256:
        raise SystemExit("The archive differs from the ITOR ZIP recorded in the format notes.")
    with ZipFile(archive) as package:
        (destination / "itor.cls").write_bytes(package.read("itor/itor.cls"))


def native_source(exported):
    title = re.search(r"\\title\{([^{}]+)\}", exported).group(1)
    author = re.search(r"\\author\{([^{}]+)\}", exported).group(1)
    abstract = re.search(r"\\begin\{abstract\}\s*(.*?)\\end\{abstract\}", exported, re.S)
    keywords = re.search(r"pdfkeywords=\{([^{}]+)\}", exported).group(1)
    citation_setup = re.search(
        r"(?ms)^% definitions for citeproc citations\n.*?^\\newcommand\{\\CSLIndent\}[^\n]*\n",
        exported,
    )
    if citation_setup is None:
        raise SystemExit("Export the manuscript with citeproc and the APA CSL style.")
    body, _ = exported[abstract.end():].rsplit(r"\end{document}", 1)
    body = body.replace(r"Figure~\ref{", r"Fig.~\ref{")
    body = re.sub(r"(?m)^\\pandocbounded\{\\includegraphics.*?\{figures/documentary-timeline\.png\}\}$",
                  lambda _: r"\includegraphics[width=134mm]{figures/documentary-timeline.pdf}", body)
    body = re.sub(r"(?m)^\\begin\{longtable\}\[\]\{@\{\}[lcr]+@\{\}\}$",
                  lambda match: r"\Needspace{12\baselineskip}" + "\n" + match.group(), body)
    appendix = re.search(r"\\section\{(Appendix A\.[^{}]+)\}\\label\{sec-appendix\}", body)
    if appendix is None:
        raise SystemExit("The Quarto export is missing the Appendix A heading.")
    front = (
        "\\begin{document}\n" + r"\title{" + title + "}\n"
        + r"\hypersetup{pdftitle={" + title + r"},pdfsubject={Working manuscript in the ITOR author template}}" + "\n"
        + r"\author{" + author + "}\n"
        + "\\affil{University of Brasilia, Brazil}\n"
        + "\\affil{ORCID: \\url{https://orcid.org/0000-0001-5913-2997}}\n"
        + "\\email{\\href{mailto:vrcelestino@unb.br}{vrcelestino@unb.br}}\n"
        + r"\begin{abstract}" + "\n" + abstract.group(1) + "\n" + r"\end{abstract}" + "\n"
        + r"\keywords{" + "; ".join(" ".join(key.split()) for key in keywords.split(",")) + "}\n"
        + r"\maketitle" + "\n"
    )
    appendix_heading = (
        r"\appsection{" + appendix.group(1) + r"}\label{sec-appendix}" + "\n"
        r"\renewcommand*{\theHtable}{appendix.\thesection.\arabic{table}}" + "\n"
        r"\renewcommand*{\theHfigure}{appendix.\thesection.\arabic{figure}}"
    )
    csl = citation_setup.group() + "\\AtBeginEnvironment{CSLReferences}{\\bibfont}\n"
    return (HEADER + csl + front + body[:appendix.start()] + appendix_heading
            + body[appendix.end():] + "\\end{document}\n")


def run(command, directory):
    result = subprocess.run(command, cwd=directory, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    if result.returncode:
        raise SystemExit(result.stdout.decode(errors="replace")[-4500:])


def export_manuscript(destination):
    # Export in a plain Quarto project. The manuscript project's LaTeX
    # bundler also manages the site output and is unnecessary for this build.
    staging = destination / "quarto-export"
    staging.mkdir(exist_ok=True)
    for name in ("index.qmd", "references.bib", "apa.csl"):
        shutil.copyfile(ROOT / name, staging / name)
    shutil.copytree(ROOT / "appendix" / "generated", staging / "appendix" / "generated",
                    dirs_exist_ok=True, ignore=shutil.ignore_patterns("*.ipynb", "*-preview.html", "*_files"))
    pictures = staging / "figures"
    pictures.mkdir(exist_ok=True)
    shutil.copyfile(ROOT / "figures" / "documentary-timeline.png", pictures / "documentary-timeline.png")
    shutil.copyfile(ROOT / "figures" / WORKFLOW_FIGURE, pictures / WORKFLOW_FIGURE)
    (staging / "_quarto.yml").write_text(
        "project:\n  render: [index.qmd]\nformat:\n  latex:\n    number-sections: true\n"
        "execute:\n  enabled: false\n", encoding="utf-8", newline="\n"
    )
    run(["quarto", "render", "index.qmd", "--to", "latex"], staging)
    return (staging / "index.tex").read_text(encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("output_dir", type=Path)
    parser.add_argument("--exported-tex", type=Path, help="Reuse a fresh Quarto LaTeX export with citeproc.")
    args = parser.parse_args()
    destination = args.output_dir.resolve()
    destination.mkdir(parents=True, exist_ok=True)
    copy_journal_files(args.archive, destination)
    exported = (args.exported_tex.read_text(encoding="utf-8") if args.exported_tex
                else export_manuscript(destination))
    (destination / f"{JOB}.tex").write_text(native_source(exported), encoding="utf-8", newline="\n")
    figures = destination / "figures"
    figures.mkdir(exist_ok=True)
    shutil.copyfile(ROOT / "figures" / "documentary-timeline.pdf", figures / "documentary-timeline.pdf")
    shutil.copyfile(ROOT / "figures" / WORKFLOW_FIGURE, figures / WORKFLOW_FIGURE)
    latex = ["pdflatex", "-halt-on-error", "-interaction=nonstopmode", f"{JOB}.tex"]
    for _ in range(2):
        run(latex, destination)
    print(destination / f"{JOB}.pdf")


if __name__ == "__main__":
    main()
