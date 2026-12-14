"""Draft alt text from the filename and surrounding heading, offline."""
from __future__ import annotations

import os
import re

from .scanner import ImageRef

NOISE = {"img", "image", "dsc", "pxl", "untitled",
         "final", "copy", "new", "v1", "v2", "v3"}
MAX_LEN = 125


def humanize_filename(src: str) -> str:
    """'images/team-at-whiteboard_2026.jpg' -> 'team at whiteboard'."""
    name = src.split("?")[0].rstrip("/").rsplit("/", 1)[-1]
    stem = os.path.splitext(name)[0]
    stem = re.sub(r"([a-z])([A-Z])", r"\1 \2", stem)
    words = [w.lower() for w in re.split(r"[-_\s]+", stem) if w]
    words = [w for w in words if w not in NOISE and not w.isdigit()
             and not re.fullmatch(r"\d{4}-?\d{2}-?\d{2}", w)]
    return " ".join(words)


def _cap(text: str) -> str:
    text = re.sub(r"\s+", " ", text).strip(" .")
    if len(text) <= MAX_LEN:
        return text
    return text[:MAX_LEN].rsplit(" ", 1)[0].strip(" .,")


def suggest_alt(ref: ImageRef) -> str:
    """Best offline draft: filename words, anchored by the section heading."""
    from_name = humanize_filename(ref.src)
    heading = ref.context.strip()
    if from_name and heading and heading.lower() not in from_name:
        return _cap(f"{from_name} ({heading})")
    if from_name:
        return _cap(from_name)
    if heading:
        return _cap(f"Illustration for: {heading}")
    return "Describe this image for someone who cannot see it"
