"""Build docs/Technical_Report.md, .html and .pdf from the template, transcripts and images.

Usage: python scripts/build_report.py  (PDF needs Google Chrome/Chromium on PATH; skipped otherwise)
"""
from __future__ import annotations

import base64
import re
import shutil
import subprocess
from pathlib import Path

import markdown

ROOT = Path(__file__).resolve().parent.parent
DOCS = ROOT / "docs"
TEMPLATE = DOCS / "report" / "Technical_Report.template.md"

CSS = """
body{font-family:'DejaVu Sans',Arial,sans-serif;font-size:10.5pt;line-height:1.45;max-width:980px;margin:auto;color:#111}
h1{font-size:24pt;color:#0b4f9c}h2{font-size:15pt;color:#0b4f9c;border-bottom:2px solid #0b4f9c;padding-bottom:3px;margin-top:26px}
h3{font-size:12pt;color:#1d3d63}h4{font-size:11pt;color:#1d3d63;margin-top:18px}
table{border-collapse:collapse;width:100%;margin:8px 0;font-size:9pt}th,td{border:1px solid #9aa9b9;padding:4px 6px;vertical-align:top;text-align:left}
th{background:#e3ecf7}code{font-family:'DejaVu Sans Mono',monospace;font-size:8.8pt;background:#f2f4f7;padding:0 2px}
pre{background:#f2f4f7;padding:8px;font-size:8.5pt;white-space:pre-wrap}img{max-width:100%;border:1px solid #ccd;margin-top:6px}
em{color:#333}.cover{text-align:center;padding-top:60px}.cover table{width:90%;margin:20px auto}
.pagebreak{page-break-after:always}.transcript{font-size:9pt;border-left:3px solid #0b4f9c;padding-left:10px;margin:8px 0}
sub{color:#666;font-size:7.5pt}hr{border:0;border-top:1px solid #ccd}
@page{size:A4;margin:16mm 14mm}
"""


def transcript(name: str) -> str:
    text = (DOCS / "transcripts" / f"{name}.md").read_text(encoding="utf-8")
    text = re.sub(r"^# (.*)$", r"### \1", text, count=1, flags=re.M)
    return f'<div class="transcript" markdown="1">\n\n{text}\n\n</div>\n'


def build_md() -> str:
    md = TEMPLATE.read_text(encoding="utf-8")
    md = md.replace("{{TRANSCRIPTS_CORE}}", "\n".join(transcript(f"UC{i}") for i in range(1, 6)))
    md = md.replace("{{TRANSCRIPTS_EDGE}}", "\n".join(transcript(f"EC{i}") for i in range(1, 5)))
    return md


def to_html(md: str) -> str:
    body = markdown.markdown(md, extensions=["tables", "fenced_code", "md_in_html"])

    def embed(m: re.Match) -> str:
        src = m.group(1)
        path = (DOCS / "report" / src).resolve()
        if not path.exists():
            return m.group(0)
        data = base64.b64encode(path.read_bytes()).decode()
        return f'src="data:image/png;base64,{data}"'

    body = re.sub(r'src="([^"]+\.png)"', embed, body)
    return f"<!doctype html><html><head><meta charset='utf-8'><title>Telehealth Setup Assistant - Technical Report</title><style>{CSS}</style></head><body>{body}</body></html>"


def to_pdf(html_path: Path, pdf_path: Path) -> bool:
    chrome = next((shutil.which(c) for c in ("google-chrome", "chromium", "chromium-browser", "chrome") if shutil.which(c)), None)
    if not chrome:
        print("Chrome not found - skipping PDF")
        return False
    subprocess.run([chrome, "--headless=new", "--disable-gpu", "--no-sandbox", "--no-pdf-header-footer",
                    f"--print-to-pdf={pdf_path}", html_path.as_uri()], check=True, capture_output=True, timeout=120)
    return pdf_path.exists()


def main() -> None:
    md = build_md()
    # the Markdown copy lives in docs/, so image paths are relative to docs/
    (DOCS / "Technical_Report.md").write_text(md.replace("](../", "]("), encoding="utf-8")
    html_path = DOCS / "Technical_Report.html"
    html_path.write_text(to_html(md), encoding="utf-8")
    ok = to_pdf(html_path, DOCS / "Technical_Report.pdf")
    print("wrote", DOCS / "Technical_Report.md", html_path, "and PDF" if ok else "")


if __name__ == "__main__":
    main()
