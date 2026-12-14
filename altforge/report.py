"""Summaries and text/JSON/Markdown reports for a scan."""
from __future__ import annotations

import json
from collections import Counter

from .scanner import ImageRef
from .suggest import suggest_alt


def summarize(refs: list[ImageRef]) -> dict:
    counts = Counter(r.status for r in refs)
    total = len(refs)
    good = counts["ok"] + counts["decorative"]
    return {"total": total, "ok": counts["ok"], "decorative": counts["decorative"],
            "missing": counts["missing"], "empty": counts["empty"],
            "weak": counts["weak"],
            "score": round(100 * good / total) if total else 100}


def _rows(refs, suggestions):
    for r in refs:
        yield r, (suggestions or {}).get(id(r)) or (suggest_alt(r) if r.is_issue else "")


def render_text(refs, suggestions=None) -> str:
    s = summarize(refs)
    lines = [f"altforge: {s['total']} images, score {s['score']}/100 "
             f"({s['ok']} ok, {s['decorative']} decorative, "
             f"{s['missing']} missing, {s['empty']} empty, {s['weak']} weak)"]
    for r, suggestion in _rows(refs, suggestions):
        if r.is_issue:
            lines.append(f"  {r.path}:{r.line} [{r.status}] {r.src}")
            lines.append(f"      suggested alt: {suggestion}")
    return "\n".join(lines)


def render_markdown(refs, suggestions=None) -> str:
    s = summarize(refs)
    lines = ["# Alt text audit", "",
             f"**Score: {s['score']}/100** across {s['total']} images "
             f"({s['ok']} ok, {s['decorative']} decorative, {s['missing']} missing, "
             f"{s['empty']} empty, {s['weak']} weak).", ""]
    issues = [(r, sug) for r, sug in _rows(refs, suggestions) if r.is_issue]
    if not issues:
        lines.append("No alt text issues found.")
    else:
        lines += ["| File | Line | Problem | Image | Suggested alt |",
                  "| --- | --- | --- | --- | --- |"]
        for r, suggestion in issues:
            lines.append(f"| {r.path} | {r.line} | {r.status} | `{r.src}` | {suggestion} |")
    return "\n".join(lines) + "\n"


def render_json(refs, suggestions=None) -> str:
    items = []
    for r, suggestion in _rows(refs, suggestions):
        item = r.to_dict()
        if r.is_issue:
            item["suggested_alt"] = suggestion
        items.append(item)
    return json.dumps({"summary": summarize(refs), "images": items}, indent=2)
