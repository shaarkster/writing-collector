#!/usr/bin/env python3
"""guide_pdf.py: docs/user-guide.md and its pictures as one PDF.

    python3 docs/guide_pdf.py [-o FILE.pdf]

Writes build/writing-collector-user-guide-vN.pdf, N the package's version
(build.py's VERSION), which is also on the first page and at the foot of every
page.  Stops if the guide's text names another version.  Needs Markdown and
WeasyPrint: pip install markdown weasyprint
"""
import argparse, os, re, sys
import markdown
from weasyprint import HTML

DOCS = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(DOCS)
sys.path.insert(0, ROOT)
import build

CSS = """
@page { size: letter; margin: 20mm 22mm 22mm;
  @bottom-left { content: "Writing Collector user guide, version %d"; font: 8.5pt sans-serif; color: #555 }
  @bottom-right { content: counter(page) " of " counter(pages); font: 8.5pt sans-serif; color: #555 } }
body { font: 10.5pt/1.5 "Noto Sans", "DejaVu Sans", sans-serif; color: #1a1a1a }
h1 { font-size: 23pt; line-height: 1.2; margin: 0 0 4mm }
h2 { font-size: 15pt; margin: 8mm 0 2mm; break-after: avoid }
p, ul, ol { margin: 0 0 3mm; orphans: 3; widows: 3 }
.keep, table { break-inside: avoid }
img { display: block; width: 56mm; margin: 1mm 0 3mm }
img[src$="small-screen.png"] { width: 42mm }
table { border-collapse: collapse; width: 100%%; margin: 0 0 4mm }
tr { break-inside: avoid }
th, td { border: .5pt solid #bbb; padding: 1.5mm 2.5mm; text-align: left; vertical-align: top }
th { background: #eee }
a { color: #1a4f8a; text-decoration: none }
"""


def page(text, version):
    """The guide's Markdown as HTML that needs no other file of docs/."""
    named = re.search(r"\bversion (\d+) of the Writing Collector", text)
    if not named or int(named[1]) != version:
        sys.exit("guide_pdf.py: the guide does not say it is for version %d" % version)
    text = re.sub(r"## More about it\n.*?(?=^\*The handwriting)", "", text, flags=re.S | re.M)
    left = re.findall(r"\]\((?!https?:|#)([^)]*)\)", text)
    if left:
        sys.exit("guide_pdf.py: links that a PDF cannot follow: " + ", ".join(left))
    body = markdown.markdown(text, extensions=["tables", "toc", "sane_lists"], tab_length=3)
    # each picture on the same page as the paragraph or list before it
    body, kept = re.subn(r"(?:<p>(?:(?!</p>).)*</p>|<ol>(?:(?!</?ol>).)*</ol>)\s*<p><img [^>]*></p>", r'<div class="keep">\g<0></div>', body, flags=re.S)
    if kept != body.count("<img "):
        sys.exit("guide_pdf.py: a picture has no paragraph or list before it")
    return ('<!DOCTYPE html><html lang="en"><head><meta charset="utf-8">'
            "<title>Writing Collector user guide, version %d</title><style>%s</style></head><body>%s</body></html>"
            % (version, CSS % version, body))


def main():
    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    p.add_argument("-o", "--output", default=os.path.join(
        ROOT, "build", "writing-collector-user-guide-v%d.pdf" % build.VERSION))
    out = p.parse_args().output
    with open(os.path.join(DOCS, "user-guide.md"), encoding="utf-8") as f:
        html = page(f.read(), build.VERSION)
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    HTML(string=html, base_url=DOCS + os.sep).write_pdf(out)
    print("guide_pdf.py: %d bytes -> %s" % (os.path.getsize(out), out))


if __name__ == "__main__":
    main()
