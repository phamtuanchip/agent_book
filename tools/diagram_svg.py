"""Render the manuscript's fixed-width sequence diagrams as standalone SVG."""
from html import escape
from pathlib import Path
import re

CAPTIONS = {
    "harness-va-hop-dong-tool": "Từ chối trước khi đọc dịch vụ đích",
    "intro-tu-cau-hoi-den-cong-viec": "Từ yêu cầu đối soát đến bản nháp chờ duyệt",
    "chon-tang-claude": "Trình tự của một lượt gọi công cụ",
    "doc-tai-lieu-co-can-cu": "Tìm căn cứ và kiểm điều kiện áp dụng",
    "tu-quan-sat-den-ban-nhap": "Hai phiên cùng đọc một bản nháp",
    "review-code-phong-thu": "Hai nhiệm vụ review độc lập",
    "van-hanh-va-lua-chon": "Các trạng thái của hồ sơ",
}


def render(source: str, slug: str, destination: Path) -> str:
    if slug not in CAPTIONS:
        return source
    caption = CAPTIONS[slug]
    match = re.search(r"^```text\n(.+?)\n```", source, re.MULTILINE | re.DOTALL)
    if not match:
        raise ValueError(f"Missing diagram in {slug}")
    lines = match.group(1).splitlines()
    width = max(len(line) for line in lines) * 9 + 24
    height = len(lines) * 24 + 20
    labels = "".join(f'<text x="12" y="{24+i*24}">{escape(line)}</text>' for i,line in enumerate(lines))
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" '
           f'role="img" aria-labelledby="title"><title id="title">{escape(caption)}</title>'
           f'<rect width="{width}" height="{height}" rx="5" fill="#fbf3e4"/>'
           '<g font-family="Consolas,monospace" font-size="14" xml:space="preserve" fill="#322b25">'
           f'{labels}</g></svg>')
    name = slug + ".svg"
    (destination / name).write_text(svg,encoding="utf-8")
    figure = f'<figure><img src="{name}" alt="{escape(caption)}"><figcaption>{escape(caption)}</figcaption></figure>'
    return source[:match.start()] + figure + source[match.end():]
