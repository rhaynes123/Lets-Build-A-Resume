#!/usr/bin/env python3
"""Make a plain, text-based, single-column PDF from a clean (tag-stripped) Markdown resume.

    python make_pdf.py First-Last-Resume.md [out.pdf] [--pages N]

One page by default. If the resume doesn't fit, the layout is tightened in small steps down to
a readable floor (9pt type, 0.5in margins). If it still doesn't fit, no PDF is written and the
script exits with code 3: cutting content is the person's decision, never this script's.
Pass --pages 2 only when the person has asked for a longer resume.

Uses pandoc (Markdown -> HTML) and headless Chrome/Chromium/Edge (HTML -> PDF). Real text,
standard fonts, no columns, tables, or images, so resume parsers read it the way people do.
"""
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from check_resume import TAG

# (font pt, margin in, line height), roomiest first; the last one is the floor
LAYOUTS = [(10.5, 0.7, 1.3), (10, 0.6, 1.25), (9.5, 0.55, 1.2), (9, 0.5, 1.15)]

CSS = """
@page {{ size: Letter; margin: {margin}in; }}
body {{ font-family: Arial, Helvetica, sans-serif; font-size: {font}pt; line-height: {lh}; color: #000; }}
h1 {{ font-size: {h1}pt; margin: 0 0 3pt; }}
h2 {{ font-size: {h2}pt; text-transform: uppercase; border-bottom: 1px solid #000; margin: {gap}pt 0 3pt; padding-bottom: 1pt; }}
h3 {{ font-size: {font}pt; margin: {gap2}pt 0 1pt; }}
p {{ margin: 1pt 0; }}
ul {{ margin: 1pt 0; padding-left: 16pt; }}
li {{ margin: 0.5pt 0; }}
a {{ color: #000; text-decoration: none; }}
"""

# emails and web addresses in text (not inside tags)
LINKLIKE = re.compile(r"(?<![\w\"'=/<])([\w.+-]+@[\w-]+(?:\.[\w-]+)+|(?:https?://)?(?:www\.)?[\w-]+(?:\.[\w-]+)*\.(?:com|org|net|io|dev|me)(?:/[\w./%-]*)?)(?![^<]*>)")

BROWSERS = [
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    "/Applications/Chromium.app/Contents/MacOS/Chromium",
    "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge",
    "google-chrome", "google-chrome-stable", "chromium", "chromium-browser", "msedge",
]


def find_browser():
    for b in BROWSERS:
        path = b if os.path.isabs(b) else shutil.which(b)
        if path and os.path.exists(path):
            return path
    sys.exit("No Chrome, Chromium, or Edge found. Install one, or open the .html this would make and Print > Save as PDF.")


def page_count(pdf):
    # ponytail: counts page objects in Chrome's uncompressed page tree; use pypdf if another engine is swapped in
    return len(re.findall(rb"/Type\s*/Page(?![s\w])", pdf.read_bytes()))


def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode:
        tail = (r.stderr or r.stdout).strip().splitlines()[-3:]
        sys.exit(f"{Path(cmd[0]).name} failed (exit {r.returncode}): " + " | ".join(tail))


def render(src, out, layout, tmp, browser):
    font, margin, lh = layout
    css, html = Path(tmp, "r.css"), Path(tmp, "r.html")
    css.write_text(CSS.format(font=font, margin=margin, lh=lh, h1=font + 7, h2=font + 1.5,
                              gap=font, gap2=font * 0.6))
    run(["pandoc", str(src), "-s", "--embed-resources", "-c", str(css),
         "--metadata", f"pagetitle={src.stem}", "-o", str(html)])
    # Chrome wraps at hyphens, and the wrapped hyphen drops out of the extracted text,
    # so a parser reads "jordan-\nrivera" as "jordanrivera". Keep links and emails unbroken.
    head, body = html.read_text().split("<body>", 1)
    html.write_text(head + "<body>" + LINKLIKE.sub(r'<span style="white-space:nowrap">\1</span>', body))
    run([browser, "--headless=new", "--disable-gpu", "--no-first-run",
         f"--user-data-dir={tmp}/profile", "--no-pdf-header-footer",
         f"--print-to-pdf={out}", html.as_uri()])
    if not out.exists() or out.stat().st_size == 0:
        sys.exit("PDF was not created.")
    return page_count(out)


def main(argv):
    max_pages = 1
    if "--pages" in argv:
        i = argv.index("--pages")
        value = argv[i + 1] if i + 1 < len(argv) else ""
        if not value.isdigit():
            sys.exit(f"--pages needs a number, e.g. --pages 2\n{__doc__}")
        max_pages = int(value)
        del argv[i:i + 2]
    if not argv or len(argv) > 2 or max_pages < 1:
        sys.exit(__doc__)
    if not shutil.which("pandoc"):
        sys.exit("pandoc not found. Install it (macOS: brew install pandoc), then run this again.")
    src = Path(argv[0]).resolve()
    out = Path(argv[1]).resolve() if len(argv) == 2 else src.with_suffix(".pdf")
    if TAG.search(src.read_text()):
        sys.exit(f"{src.name} still has fact tags; strip them first (check_resume.py --strip).")
    browser = find_browser()
    with tempfile.TemporaryDirectory() as tmp:
        trial = Path(tmp, "trial.pdf")
        for layout in LAYOUTS:
            pages = render(src, trial, layout, tmp, browser)
            if pages <= max_pages:
                shutil.move(trial, out)
                print(f"{out}  ({pages} page{'s' * (pages > 1)}, {layout[0]}pt type, {layout[1]}in margins)")
                return 0
    print(f"Doesn't fit on {max_pages} page(s) even at {LAYOUTS[-1][0]}pt type and {LAYOUTS[-1][1]}in "
          f"margins: {pages} pages. No PDF written. Ask the person what to cut, or rerun with "
          f"--pages {pages} if they want a longer resume.", file=sys.stderr)
    return 3


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
