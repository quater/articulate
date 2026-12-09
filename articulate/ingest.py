"""Turn a source document into markdown for a project's brief.

Supported: .md .markdown .txt (as is) · .docx .odt .html .htm .rtf .epub (pandoc) · .pdf (pdftotext)
· .pptx (python-pptx: slide titles, text and speaker notes).
The original file is kept in projects/<name>/source/; its text goes into brief.md under "Source material".
"""
import shutil
from pathlib import Path

from .common import run

PANDOC = {".docx": "docx", ".odt": "odt", ".html": "html", ".htm": "html", ".rtf": "rtf", ".epub": "epub"}


def to_markdown(path):
    p = Path(path)
    ext = p.suffix.lower()
    if ext in (".md", ".markdown", ".txt", ""):
        return p.read_text(encoding="utf-8", errors="replace")
    if ext in PANDOC:
        return run(["pandoc", "-f", PANDOC[ext], "-t", "gfm", "--wrap=none", p]).stdout
    if ext == ".pdf":
        return run(["pdftotext", "-layout", "-enc", "UTF-8", p, "-"]).stdout
    if ext == ".pptx":
        return pptx_text(p)
    raise SystemExit(f"don't know how to read {ext} files; save it as .docx, .pdf, .pptx or .md")


def pptx_text(p):
    from pptx import Presentation
    out = []
    for i, slide in enumerate(Presentation(p).slides, 1):
        title = slide.shapes.title.text.strip() if slide.shapes.title is not None and slide.shapes.title.has_text_frame else ""
        out.append(f"## Slide {i}{': ' + title if title else ''}\n")
        for sh in slide.shapes:
            if sh.has_text_frame and sh != slide.shapes.title:
                for para in sh.text_frame.paragraphs:
                    t = "".join(r.text for r in para.runs).strip()
                    if t:
                        out.append(("  " * para.level) + f"- {t}")
            if getattr(sh, "has_table", False) and sh.has_table:
                for row in sh.table.rows:
                    out.append("| " + " | ".join(c.text.strip() for c in row.cells) + " |")
        if slide.has_notes_slide:
            notes = slide.notes_slide.notes_text_frame.text.strip()
            if notes:
                out.append(f"\n> Notes: {notes}")
        out.append("")
    return "\n".join(out)


def add_source(project_dir, src):
    """Copy src into project/source/ and append its text to brief.md. Returns the number of words added."""
    project_dir, src = Path(project_dir), Path(src)
    (project_dir / "source").mkdir(exist_ok=True)
    shutil.copy(src, project_dir / "source" / src.name)
    text = to_markdown(src).strip()
    brief = project_dir / "brief.md"
    body = brief.read_text(encoding="utf-8") if brief.exists() else "# Brief\n"
    marker = "## Source material"
    block = f"### From {src.name}\n\n{text}\n"
    if marker in body:
        head = body.split(marker)[0].rstrip()
        rest = body.split(marker, 1)[1].replace("{paste here}", "").strip()
        body = f"{head}\n\n{marker}\n\n{(rest + chr(10) + chr(10)) if rest else ''}{block}"
    else:
        body = f"{body.rstrip()}\n\n{marker}\n\n{block}"
    brief.write_text(body, encoding="utf-8")
    return len(text.split())

