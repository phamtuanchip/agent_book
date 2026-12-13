"""Check release files, chapter links, reference status, PDF text and cover."""
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit, unquote
import sys

import pymupdf
import requests

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs"
EXPECTED = "7931df4c1fa8068229bd1dc1467406120b0e944456dbaa887fb756697d77ccdd"


class Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.urls = set()

    def handle_starttag(self, tag, attrs):
        for key, value in attrs:
            if key in ("src", "href") and value:
                self.urls.add(value)


def check_url(url):
    response = requests.get(url, timeout=20, stream=True)
    with response:
        return response.status_code, url


def main():
    external = set()
    for p in OUT.glob("*.html"):
        parser = Links()
        parser.feed(p.read_text(encoding="utf-8"))
        for url in parser.urls:
            parts = urlsplit(url)
            if parts.scheme in ("https", "http"):
                external.add(url)
            elif parts.path:
                assert (OUT / unquote(parts.path)).is_file(), (p.name,url)
    assert sha256((OUT/"bia-khi-ai-khac-muc.png").read_bytes()).hexdigest() == EXPECTED
    with pymupdf.open(OUT/"phat-trien-agent-voi-claude.pdf") as pdf:
        assert len(pdf.get_toc()) >= 8
        assert all(p.get_text().strip() for p in pdf)
        page = pdf[0]
        assert page.get_image_info()
        cover_bottom = max(b[3] for b in page.get_text("blocks") if b[6]==0)
        box = page.get_image_info()[0]["bbox"]
        assert cover_bottom < box[1]+.32*(box[3]-box[1])
        print("PDF:",len(pdf),"pages,",len(pdf.get_toc()),"bookmarks,",
              sum(len(p.get_links()) for p in pdf),"links")
    print("Verified local links and final cover.")
    if "--online" in sys.argv:
        with ThreadPoolExecutor(max_workers=6) as pool:
            results = list(pool.map(check_url, sorted(external)))
        for status,url in results:
            print(status,url)
        assert all(status < 400 for status,_ in results)


if __name__ == "__main__":
    main()
