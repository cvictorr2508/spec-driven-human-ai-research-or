"""Build a Pandoc reference DOCX with the published ITOR Word dimensions."""

import io
import shutil
import subprocess
from pathlib import Path
from xml.dom import minidom
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "itor-reference.docx"


def child(parent, tag):
    existing = next((node for node in parent.childNodes if node.nodeName == tag), None)
    if existing is not None:
        return existing
    node = parent.ownerDocument.createElement(tag)
    parent.appendChild(node)
    return node


def configure_styles(content):
    document = minidom.parseString(content)
    defaults = document.getElementsByTagName("w:docDefaults")[0]
    defaults_run = child(child(defaults, "w:rPrDefault"), "w:rPr")
    defaults_para = child(child(defaults, "w:pPrDefault"), "w:pPr")
    sizes = {"Title": 36, "Subtitle": 22, "Heading1": 28, "Heading2": 24}
    spacing = {"w:line": "276", "w:lineRule": "auto"}
    for key, value in spacing.items():
        child(defaults_para, "w:spacing").setAttribute(key, value)

    def font(run):
        fonts = child(run, "w:rFonts")
        for attribute in list(fonts.attributes.keys()):
            fonts.removeAttribute(attribute)
        for attribute in ("ascii", "hAnsi", "eastAsia", "cs"):
            fonts.setAttribute(f"w:{attribute}", "Times New Roman")
        return run

    font(defaults_run)
    for style in document.getElementsByTagName("w:style"):
        kind = style.getAttribute("w:type")
        if kind not in {"paragraph", "character", "table"}:
            continue
        name = style.getAttribute("w:styleId")
        if kind == "paragraph":
            paragraph = child(style, "w:pPr")
            for key, value in spacing.items():
                child(paragraph, "w:spacing").setAttribute(key, value)
            if name in {"Title", "Subtitle", "Heading1", "Heading2", "Caption", "TableCaption"}:
                child(paragraph, "w:keepNext").setAttribute("w:val", "1")
            if name == "Title":
                for border in list(paragraph.getElementsByTagName("w:pBdr")):
                    border.parentNode.removeChild(border)
        run = font(child(style, "w:rPr"))
        if kind == "paragraph" or kind == "table" or name == "DefaultParagraphFont":
            for tag in ("w:sz", "w:szCs"):
                child(run, tag).setAttribute("w:val", str(sizes.get(name, 22)))
        if name != "Hyperlink":
            color = child(run, "w:color")
            for attribute in list(color.attributes.keys()):
                color.removeAttribute(attribute)
            color.setAttribute("w:val", "000000")
    return document.toxml(encoding="utf-8")


def configure_page(content):
    document = minidom.parseString(content)
    for section in document.getElementsByTagName("w:sectPr"):
        size = child(section, "w:pgSz")
        size.setAttribute("w:w", "12240")
        size.setAttribute("w:h", "15840")
        size.setAttribute("w:orient", "portrait")
        margins = child(section, "w:pgMar")
        for side in ("top", "bottom", "left", "right"):
            margins.setAttribute(f"w:{side}", "1440")
        margins.setAttribute("w:gutter", "0")
    return document.toxml(encoding="utf-8")


def main():
    quarto = shutil.which("quarto")
    if quarto is None:
        raise SystemExit("Quarto is required to generate the Word reference document")
    binary = subprocess.check_output([quarto, "pandoc", "--print-default-data-file=reference.docx"])
    with ZipFile(io.BytesIO(binary)) as source, ZipFile(OUTPUT, "w") as destination:
        transforms = {"word/styles.xml": configure_styles, "word/document.xml": configure_page}
        for entry in source.infolist():
            content = source.read(entry)
            transform = transforms.get(entry.filename)
            destination.writestr(entry, transform(content) if transform else content)
    print(f"Generated {OUTPUT.name}")


if __name__ == "__main__":
    main()
