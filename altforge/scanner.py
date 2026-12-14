"""Find images in Markdown/HTML and classify their alt text quality."""
from __future__ import annotations

import os
import re
from dataclasses import asdict, dataclass
from pathlib import Path

MD_IMAGE = re.compile(r"!\[([^\]]*)\]\(\s*([^)\s]+)(?:\s+\"[^\"]*\")?\s*\)")
HTML_IMG = re.compile(r"<img\b[^>]*>", re.IGNORECASE)
ATTR = re.compile(r"(\w[\w-]*)\s*=\s*(?:\"([^\"]*)\"|'([^']*)')")
HEADING = re.compile(r"^#{1,6}\s+(.*?)\s*#*\s*$")
GENERIC = {"image", "img", "photo", "picture", "pic", "screenshot", "graphic",
           "untitled", "placeholder", "alt", "image of", "picture of", "photo of"}
SKIP_DIRS = {".git", "node_modules", "__pycache__", ".venv", "venv", "dist", "build"}
SUFFIXES = {".md", ".markdown", ".html", ".htm"}


@dataclass
class ImageRef:
    path: str
    line: int
    src: str
    alt: str | None
    kind: str  # "markdown" or "html"
    context: str = ""
    status: str = "ok"  # ok | decorative | missing | empty | weak

    def to_dict(self) -> dict:
        return asdict(self)

    @property
    def is_issue(self) -> bool:
        return self.status in {"missing", "empty", "weak"}


def _stem(src: str) -> str:
    name = src.split("?")[0].rstrip("/").rsplit("/", 1)[-1]
    return os.path.splitext(name)[0].lower()


def classify(alt: str | None, src: str, kind: str) -> str:
    """Classify one alt attribute. Empty alt in HTML means decorative (valid);
    empty alt in Markdown is ambiguous, so it is flagged."""
    if alt is None:
        return "missing"
    text = alt.strip()
    if not text:
        return "decorative" if kind == "html" else "empty"
    low = text.lower()
    if low in GENERIC or low.startswith(("image of ", "picture of ", "photo of ")):
        return "weak"
    if low.replace(" ", "-") == _stem(src) or low.replace(" ", "_") == _stem(src):
        return "weak"
    if len(text) < 3 or re.fullmatch(r"[\w.-]+\.(png|jpe?g|gif|webp|svg)", low):
        return "weak"
    return "ok"


def scan_text(text: str, path: str = "<text>") -> list[ImageRef]:
    refs: list[ImageRef] = []
    heading = ""
    for lineno, line in enumerate(text.splitlines(), start=1):
        m = HEADING.match(line.strip())
        if m:
            heading = m.group(1).strip()
        for match in MD_IMAGE.finditer(line):
            alt, src = match.group(1), match.group(2)
            refs.append(ImageRef(path, lineno, src, alt, "markdown", heading,
                                 classify(alt, src, "markdown")))
        for match in HTML_IMG.finditer(line):
            attrs = {a.lower(): (b if b is not None else c)
                     for a, b, c in ATTR.findall(match.group(0))}
            src = attrs.get("src", "")
            alt = attrs.get("alt")  # None when the attribute is absent
            refs.append(ImageRef(path, lineno, src, alt, "html", heading,
                                 classify(alt, src, "html")))
    return refs


def scan_path(root: str | Path) -> list[ImageRef]:
    """Scan a file or a directory tree (skipping vendored/build dirs)."""
    root = Path(root)
    if root.is_file():
        return scan_text(root.read_text(encoding="utf-8", errors="replace"), str(root))
    refs: list[ImageRef] = []
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = sorted(d for d in dirnames if d not in SKIP_DIRS)
        for name in sorted(filenames):
            if Path(name).suffix.lower() in SUFFIXES:
                p = Path(dirpath) / name
                refs.extend(scan_text(p.read_text(encoding="utf-8", errors="replace"),
                                      str(p.relative_to(root))))
    return refs
