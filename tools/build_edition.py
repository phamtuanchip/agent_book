"""Build the Vietnamese reading edition. Requires Markdown and Chrome/Edge."""
import html
from pathlib import Path
import os
import shutil
import subprocess
import tempfile

import markdown
from diagram_svg import render

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs"
TITLE = "Phát triển Agent với Claude"
AUTHOR = "Pham Tuan"
CHAPTERS = ["loi-tua", "chuyen-xe-g07", "intro-tu-cau-hoi-den-cong-viec", "chon-tang-claude",
            "thuc-hanh-doi-soat", "ai-giu-phien-g07", "harness-va-hop-dong-tool", "doc-tai-lieu-co-can-cu",
            "tu-quan-sat-den-ban-nhap", "review-code-phong-thu", "van-hanh-va-lua-chon"]
COVER = "bia-khi-ai-khac-muc.png"
PDF = "phat-trien-agent-voi-claude.pdf"
CSS = """
:root{color-scheme:light dark;--paper:#fbf5e9;--ink:#322b25;--accent:#903e25}
*{box-sizing:border-box}body{margin:auto;padding:1.2rem;max-width:49rem;background:var(--paper);color:var(--ink);font:1.13rem/1.7 Georgia,serif}
h1,h2,nav,input,.cover-text{font-family:Arial,sans-serif}h1{line-height:1.14;font-size:clamp(2rem,6vw,3.4rem)}h2{line-height:1.3;margin-top:2rem}a{color:var(--accent);overflow-wrap:anywhere}img{max-width:100%;height:auto}.front{list-style:none;padding-left:0}article img{width:min(100%,21rem)}figure{margin:1rem 0}figure img{width:min(100%,36rem)}figcaption{font-size:.9em;font-style:italic}
nav{display:flex;gap:1.2rem;flex-wrap:wrap;margin:1rem 0}pre{white-space:pre-wrap;overflow-wrap:anywhere;background:#ded5c533;padding:1rem}code{font-size:.85em;overflow-wrap:anywhere}
table{width:100%;border-collapse:collapse;font-size:.89em}td,th{text-align:left;padding:.4em;border-bottom:1px solid #998979;vertical-align:top}
.cover{position:relative;width:min(100%,30rem);margin:1rem auto;color:#272019}.cover img{width:100%;display:block}.cover-text{position:absolute;left:7%;right:6%;top:3%;font-size:clamp(.95rem,3vw,1.3rem);line-height:1.1}.cover-text strong{display:block;font-size:clamp(1.85rem,6.6vw,2.75rem);margin-bottom:.35em}.pdf{font-weight:bold}input{font-size:1rem;padding:.55rem;max-width:100%}
@media(prefers-color-scheme:dark){:root{--paper:#24211f;--ink:#f3e9da;--accent:#f2aa86}}
@page{size:A4;margin:18mm}@media print{article + h1{break-before:page}article p:has(>img:only-child){break-after:avoid}body{--paper:white;--ink:#211e1b;--accent:#793c27;background:white;color:#211e1b;max-width:none;padding:0;font-size:11pt}nav,input{display:none}.cover{width:155mm;break-after:page;margin:0 auto}.cover-text strong{font-size:31pt}article{break-before:page}h2{break-after:avoid}pre,tr,img{break-inside:avoid}a{text-decoration:none}.cover img{width:100%}}
"""
def page(title, content):
    return ('<!doctype html><html lang="vi"><meta charset="utf-8">'
            '<meta name="viewport" content="width=device-width,initial-scale=1">'
            f'<title>{html.escape(title)}</title><link rel="stylesheet" href="book.css">'
            f'<body>{content}</body></html>')

def write(name, text):
    (OUT / name).write_text(text, encoding="utf-8")

def build():
    OUT.mkdir(exist_ok=True)
    for asset in (COVER, "architecture.svg", "g07-quyet-dinh.svg", "g07-he-sinh-thai.svg", "g07-session.svg"):
        shutil.copyfile(ROOT / "assets" / asset, OUT / asset)
    write("book.css", CSS)
    write(".nojekyll", "")
    for example in (ROOT / "examples").glob("*.py"):
        shutil.copyfile(example, OUT / example.name)
    cover = (f'<div class="cover"><img src="{COVER}" width="1024" height="1536" '
             'alt="Minh họa khỉ AI bằng nét khắc mực trên nền kem">'
             f'<div class="cover-text"><strong>{TITLE}</strong>{AUTHOR}</div></div>')
    nav = f'<nav><a href="index.html">Mục lục</a><a class="pdf" href="{PDF}">Tải PDF</a></nav>'
    sections, toc, printed = [], [], []
    for i, slug in enumerate(CHAPTERS):
        source = (ROOT / "chapters" / (slug + ".md")).read_text(encoding="utf-8")
        title = source.splitlines()[0][2:]
        body = markdown.markdown(render(source, slug, OUT).replace("../assets/", ""), extensions=["fenced_code", "tables"])
        article = f'<article id="{slug}">{body}</article>'
        sections.append(article)
        url = slug + ".html"
        toc.append(f'<li data-content="{html.escape(source, quote=True)}"><a href="{url}">{title}</a></li>')
        printed.append(f'<li><a href="#{slug}">{title}</a></li>')
        adjacent = []
        for pos, label in ((i-1, "Chương trước"), (i+1, "Chương sau")):
            if 0 <= pos < len(CHAPTERS):
                adjacent.append(f'<a href="{CHAPTERS[pos]}.html">{label}</a>')
        write(url, page(title, nav + article + '<nav>' + ' '.join(adjacent) + '</nav>'))
    search = """<label>Tìm trong sách <input id="q" type="search"></label>
<script>document.addEventListener('input',e=>{for(const li of document.querySelectorAll('li'))
li.hidden=!li.dataset.content.toLocaleLowerCase('vi').includes(e.target.value.toLocaleLowerCase('vi'))})</script>"""
    write("index.html", page(TITLE, cover + nav + sections[0] + '<h1>Mục lục</h1>' + search + '<ul class="front">' + toc[0] + '</ul><ol>' + ''.join(toc[1:]) + '</ol><h2>Mã thực hành</h2><p><a href="phien_g07.py" download>Lab G07</a> &middot; <a href="doi_soat.py" download>Đối soát CSV</a> · <a href="test_doi_soat.py" download>Test đối soát</a> · <a href="ban_nhap.py" download>Kho bản nháp</a> · <a href="test_ban_nhap.py" download>Test bản nháp</a></p><p>Bản tiếng Anh trong kho nguồn thuộc lần biên soạn trước.</p>'))
    chrome = next((p for p in [os.environ.get("CHROME_PATH"),shutil.which("chromium"),
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"] if p and Path(p).is_file()), None)
    if not chrome:
        raise RuntimeError("Set CHROME_PATH to a Chromium browser")
    with tempfile.TemporaryDirectory() as tmp:
        tmpdir = Path(tmp)
        for asset in [COVER,"book.css",*(p.name for p in OUT.glob("*.svg"))]:
            shutil.copyfile(OUT / asset,tmpdir / asset)
        src = tmpdir / "print.html"
        src.write_text(page(TITLE,cover+sections[0]+'<h1>Mục lục</h1><ul class="front">'+printed[0]+'</ul><ol>'+''.join(printed[1:])+'</ol>'+''.join(sections[1:])),encoding="utf-8")
        subprocess.run([chrome,"--headless=new","--disable-gpu","--no-pdf-header-footer",
            "--generate-pdf-document-outline","--allow-file-access-from-files",
            "--user-data-dir="+str(tmpdir / "profile"),"--print-to-pdf="+str(OUT / PDF),src.as_uri()],check=True,timeout=90)

if __name__ == "__main__":
    build()
