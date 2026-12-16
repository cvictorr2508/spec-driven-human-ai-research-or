"""Compile the Quarto manuscript with the official generic Wiley USG class."""

import argparse
import hashlib
import re
import shutil
import subprocess
from pathlib import Path, PurePosixPath
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
WILEY_SHA256 = "23c66ffb5491b0a228e47b7cf2f5247d878c71cdf7bcfb27913ebc376c765935"

HEADER = r"""
\documentclass[HARVARD]{USG}
\pdfmapfile{+stix2.map}
\usepackage{longtable,array,needspace}
\hypersetup{pdfsubject={Working manuscript compiled with the generic Wiley template}}
\usepackage[T1]{fontenc}
\graphicspath{{./images/}}
\providecommand{\tightlist}{\setlength{\itemsep}{0pt}\setlength{\parskip}{0pt}}
\providecommand{\pandocbounded}[1]{\resizebox{\linewidth}{!}{#1}}
\newenvironment{CSLReferences}[2]
  {\begin{list}{}{\setlength{\leftmargin}{1.4em}\setlength{\itemindent}{-1.4em}}}
  {\end{list}}
\providecommand{\CSLBlock}[1]{#1}
\providecommand{\CSLIndent}[1]{#1}
\setlength{\emergencystretch}{3em}
\setcounter{secnumdepth}{3}
\articletype{WORKING MANUSCRIPT}
\journal{Working manuscript}
\copyyear{2026}
\articledoi{}
\received{}\revised{}\accepted{}
\historydates{}
\startpage{1}
\makeatletter
\def\@@articletype{\textbf{WORKING MANUSCRIPT}}
\def\oddfoot@titlepage@box{\hbox to \textwidth{\footnotesize Working manuscript\hfill\thepage}}
\newenvironment{wileyinlinefigure}
  {\par\noindent\begin{minipage}{\linewidth}\captionsetup{type=figure}}
  {\end{minipage}\par}
\makeatother
\begin{document}
"""


def copy_class(archive, target):
    if hashlib.sha256(archive.read_bytes()).hexdigest() != WILEY_SHA256:
        raise SystemExit("The ZIP differs from the documented WileyDesign archive.")
    with ZipFile(archive) as package:
        layout = next(PurePosixPath(name).parent for name in package.namelist() if name.endswith("/USG.cls"))
        for name in package.namelist():
            path = PurePosixPath(name)
            if path.parent == layout and path.suffix.lower() in {".cls", ".sty", ".bst"}:
                # The archive uses an uppercase name for a lowercase package dependency.
                filename = path.name.lower() if path.name.upper() == "LETTERSP.STY" else path.name
                (target / filename).write_bytes(package.read(name))
            if path.parent == layout / "images" and path.suffix.lower() in {".pdf", ".eps"}:
                image_dir = target / "images"
                image_dir.mkdir(exist_ok=True)
                (image_dir / path.name).write_bytes(package.read(name))


def adapted_source(generated):
    title = re.search(r"\\title\{([^{}]+)\}", generated).group(1)
    abstract = re.search(r"\\begin\{abstract\}\s*(.*?)\\end\{abstract\}", generated, re.S)
    keywords = re.search(r"pdfkeywords=\{([^{}]+)\}", generated).group(1)
    body, _ = generated[abstract.end():].rsplit(r"\end{document}", 1)
    body = re.sub(r"\\textbf\{Keywords\}.*?(?=\n\s*\n)", "", body, count=1, flags=re.S)
    body = re.sub(r"(?m)^\\setstretch\{[^{}]*\}\s*$", "", body)
    body = body.replace(r"\begin{figure}", r"\begin{wileyinlinefigure}")
    body = body.replace(r"\end{figure}", r"\end{wileyinlinefigure}")
    # Keep the compact, single-line-column tables together while letting
    # the longer paragraph-column tables break across pages normally.
    body = re.sub(r"(?m)^\\begin\{longtable\}\[\]\{@\{\}[lcr]+@\{\}\}$",
                  lambda match: r"\Needspace{12\baselineskip}" + "\n" + match.group(), body)
    body = re.sub(r"\\bibitem\[\\citeproctext\]\{([^{}]+)\}", r"\\item[]\\hypertarget{\1}{}", body)
    front = (r"\title{" + title + "}\n" +
             r"\hypersetup{pdftitle={" + title + "}}\n" +
             r"\author{Author details pending}" + "\n" +
             r"\keywords{" + keywords.replace(", ", " | ").replace("\n", " ") + "}\n" +
             r"\abstract[ABSTRACT]{" + abstract.group(1) + "}\n" + r"\maketitle" + "\n")
    return HEADER + front + body + "\\end{document}\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("output_dir", type=Path)
    args = parser.parse_args()
    destination = args.output_dir.resolve()
    destination.mkdir(parents=True, exist_ok=True)
    copy_class(args.archive, destination)
    exported = ROOT / "_manuscript" / "_tex" / "index.tex"
    if not exported.is_file():
        exported = ROOT / "index.tex"
    (destination / "m04-wiley.tex").write_text(adapted_source(exported.read_text(encoding="utf-8")),
                                               encoding="utf-8", newline="\n")
    shutil.copytree(ROOT / "figures", destination / "figures", dirs_exist_ok=True)
    shutil.copyfile(ROOT / "references.bib", destination / "references.bib")
    for _ in range(2):
        result = subprocess.run(["pdflatex", "-halt-on-error", "-interaction=nonstopmode", "m04-wiley.tex"],
                                cwd=destination, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
        if result.returncode:
            raise SystemExit(result.stdout.decode(errors="replace")[-6500:])
    print(destination / "m04-wiley.pdf")


if __name__ == "__main__":
    main()
