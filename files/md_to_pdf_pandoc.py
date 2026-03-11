"""
Approach 2: Markdown → PDF via Pandoc (Tectonic backend)
Uses: pandoc  +  tectonic (lightweight LaTeX engine)

Install dependencies:
    # macOS
    brew install pandoc tectonic

    # Ubuntu / Debian
    sudo apt install pandoc
    curl --proto '=https' --tlsv1.2 -fsSL https://drop-sh.fullyjustified.net | sh

    # Windows  →  https://pandoc.org/installing.html  +  https://tectonic-typesetting.github.io

Usage:
    python md_to_pdf_pandoc.py input.md output.pdf
    python md_to_pdf_pandoc.py input.md              # outputs input.pdf

Pandoc variables (see https://pandoc.org/MANUAL.html#variables-for-latex):
    Edit the PANDOC_VARS dict below to customise the appearance.
"""

import sys
import os
import shutil
import subprocess
import tempfile

# ── Pandoc LaTeX variables ────────────────────────────────────────────────────
PANDOC_VARS: dict[str, str] = {
    "geometry:margin":  "2.5cm",
    "fontsize":         "12pt",
    "mainfont":         "Georgia",            # change to any installed font
    "monofont":         "Courier New",
    "linkcolor":        "blue",
    "urlcolor":         "blue",
    "toccolor":         "black",
    "colorlinks":       "true",
    "linestretch":      "1.25",
}

# Extra Pandoc flags (add/remove as needed)
PANDOC_FLAGS: list[str] = [
    "--pdf-engine=tectonic",       # lightweight LaTeX engine, handles Unicode & custom fonts
    "--syntax-highlighting=tango", # code-block syntax highlighting theme
    "--toc",                    # auto table of contents
    "--number-sections",        # numbered headings
    "--standalone",
]


def _check_pandoc() -> str:
    """Return the pandoc executable path, or raise if not found."""
    exe = shutil.which("pandoc")
    if exe is None:
        raise RuntimeError(
            "pandoc not found on PATH.\n"
            "  macOS:  brew install pandoc\n"
            "  Linux:  sudo apt install pandoc\n"
            "  Windows: https://pandoc.org/installing.html"
        )
    result = subprocess.run([exe, "--version"], capture_output=True, text=True)
    print(f"Using {result.stdout.splitlines()[0]}")
    return exe


def convert(md_path: str, pdf_path: str) -> None:
    if not os.path.isfile(md_path):
        raise FileNotFoundError(f"Input file not found: {md_path}")

    pandoc = _check_pandoc()

    cmd = [pandoc, md_path, "-o", pdf_path]
    for flag in PANDOC_FLAGS:
        cmd.append(flag)
    for key, val in PANDOC_VARS.items():
        cmd += ["-V", f"{key}={val}"]

    # Run from the file's directory so relative image paths resolve correctly
    cwd = os.path.dirname(os.path.abspath(md_path))
    result = subprocess.run(cmd, capture_output=True, text=True, cwd=cwd)

    if result.returncode != 0:
        print("❌  Pandoc error:\n", result.stderr, file=sys.stderr)
        sys.exit(result.returncode)

    print(f"✅  PDF written to: {pdf_path}")


# ── Optional: generate a YAML metadata header for the document ────────────────
def write_metadata_header(title: str, author: str = "", date: str = "") -> str:
    """
    Returns a YAML front-matter block you can prepend to your .md file:

        ---
        title: My Document
        author: João
        date: 2025-01-01
        ---
    """
    lines = ["---", f"title: \"{title}\""]
    if author: lines.append(f"author: \"{author}\"")
    if date:   lines.append(f"date: \"{date}\"")
    lines.append("---")
    return "\n".join(lines) + "\n\n"


# ── CLI entry-point ───────────────────────────────────────────────────────────
if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python md_to_pdf_pandoc.py <input.md> [output.pdf]")
        sys.exit(1)

    md_file  = sys.argv[1]
    pdf_file = sys.argv[2] if len(sys.argv) >= 3 else os.path.splitext(md_file)[0] + ".pdf"
    convert(md_file, pdf_file)
