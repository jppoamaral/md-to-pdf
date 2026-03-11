"""
Approach 1: Markdown → HTML → PDF
Uses: markdown + weasyprint

Install dependencies:
    pip install markdown weasyprint

Usage:
    python md_to_pdf_html.py input.md output.pdf
    python md_to_pdf_html.py input.md              # outputs input.pdf
"""

import sys
import os
import markdown
from weasyprint import HTML, CSS

# ── Stylesheet ────────────────────────────────────────────────────────────────
CSS_STYLES = """
    @page {
        margin: 2.5cm 2cm;
        @bottom-right { content: counter(page); font-size: 10pt; color: #888; }
    }
    body {
        font-family: "Georgia", serif;
        font-size: 12pt;
        line-height: 1.7;
        color: #222;
        max-width: 100%;
    }
    h1, h2, h3, h4, h5, h6 {
        font-family: "Helvetica Neue", Arial, sans-serif;
        color: #111;
        margin-top: 1.4em;
        margin-bottom: 0.4em;
        line-height: 1.2;
    }
    h1 { font-size: 26pt; border-bottom: 2px solid #ddd; padding-bottom: 6px; }
    h2 { font-size: 18pt; border-bottom: 1px solid #eee; padding-bottom: 4px; }
    h3 { font-size: 14pt; }
    p  { margin: 0.6em 0; }
    a  { color: #0057b8; text-decoration: none; }
    code {
        font-family: "Courier New", monospace;
        font-size: 10pt;
        background: #f4f4f4;
        border: 1px solid #ddd;
        border-radius: 3px;
        padding: 1px 4px;
    }
    pre {
        background: #f8f8f8;
        border: 1px solid #ddd;
        border-left: 4px solid #0057b8;
        border-radius: 4px;
        padding: 12px 16px;
        overflow-x: auto;
        font-size: 10pt;
        line-height: 1.5;
    }
    pre code { background: none; border: none; padding: 0; }
    blockquote {
        border-left: 4px solid #ccc;
        margin: 1em 0;
        padding: 0.5em 1em;
        color: #555;
        background: #fafafa;
    }
    table {
        border-collapse: collapse;
        width: 100%;
        margin: 1em 0;
        font-size: 11pt;
    }
    th, td { border: 1px solid #ccc; padding: 8px 12px; text-align: left; }
    th { background: #f0f0f0; font-weight: bold; }
    tr:nth-child(even) { background: #f9f9f9; }
    img { max-width: 100%; height: auto; }
    hr  { border: none; border-top: 1px solid #ddd; margin: 1.5em 0; }
    ul, ol { margin: 0.5em 0; padding-left: 2em; }
    li { margin: 0.25em 0; }
"""

# ── Markdown extensions ───────────────────────────────────────────────────────
MD_EXTENSIONS = [
    "fenced_code",   # ```lang ... ``` blocks
    "tables",        # GFM-style tables
    "toc",           # [TOC] table of contents
    "attr_list",     # {.class #id} attributes
    "def_list",      # definition lists
    "footnotes",     # [^1] footnotes
    "codehilite",    # syntax highlighting (needs Pygments)
    "smarty",        # smart quotes / dashes
    "nl2br",         # newlines → <br>
]


def convert(md_path: str, pdf_path: str) -> None:
    if not os.path.isfile(md_path):
        raise FileNotFoundError(f"Input file not found: {md_path}")

    with open(md_path, encoding="utf-8") as f:
        md_text = f.read()

    # Try codehilite; fall back silently if Pygments is missing
    try:
        import pygments  # noqa: F401
        extensions = MD_EXTENSIONS
        ext_configs = {"codehilite": {"css_class": "highlight", "linenums": False}}
    except ImportError:
        extensions = [e for e in MD_EXTENSIONS if e != "codehilite"]
        ext_configs = {}

    html_body = markdown.markdown(md_text, extensions=extensions,
                                  extension_configs=ext_configs)

    full_html = f"""<!DOCTYPE html>
<html lang="en">
<head><meta charset="utf-8"><title>{os.path.basename(md_path)}</title></head>
<body>{html_body}</body>
</html>"""

    HTML(string=full_html, base_url=os.path.dirname(os.path.abspath(md_path))).write_pdf(
        pdf_path,
        stylesheets=[CSS(string=CSS_STYLES)],
    )
    print(f"✅  PDF written to: {pdf_path}")


# ── CLI entry-point ───────────────────────────────────────────────────────────
if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python md_to_pdf_html.py <input.md> [output.pdf]")
        sys.exit(1)

    md_file  = sys.argv[1]
    pdf_file = sys.argv[2] if len(sys.argv) >= 3 else os.path.splitext(md_file)[0] + ".pdf"
    convert(md_file, pdf_file)
