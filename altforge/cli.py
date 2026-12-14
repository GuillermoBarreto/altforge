"""Command line interface: `altforge scan <path>`."""
from __future__ import annotations

import argparse
import sys

from . import __version__
from .ai import VisionClient
from .report import render_json, render_markdown, render_text, summarize
from .scanner import scan_path
from .suggest import suggest_alt


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="altforge",
                                description="Audit image alt text in Markdown/HTML.")
    p.add_argument("--version", action="version", version=f"altforge {__version__}")
    sub = p.add_subparsers(dest="command", required=True)
    scan = sub.add_parser("scan", help="scan a file or directory")
    scan.add_argument("path", help="Markdown/HTML file or directory to scan")
    scan.add_argument("--format", choices=["text", "json", "markdown"], default="text")
    scan.add_argument("--ai", action="store_true",
                      help="draft alt text with a vision model (needs "
                           "ALTFORGE_API_KEY or OPENAI_API_KEY; http(s) images only)")
    scan.add_argument("--fail-under", type=int, default=None, metavar="SCORE",
                      help="exit 1 only if the score is below SCORE (0-100); "
                           "by default any issue exits 1")
    return p


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    refs = scan_path(args.path)
    suggestions: dict[int, str] = {}
    if args.ai:
        client = VisionClient.from_env()
        if client is None:
            print("altforge: --ai needs ALTFORGE_API_KEY or OPENAI_API_KEY; "
                  "using offline suggestions", file=sys.stderr)
        else:
            for r in refs:
                if r.is_issue:
                    try:
                        suggestions[id(r)] = client.describe(r.src, r.context)
                    except Exception as exc:  # fall back, never crash the audit
                        print(f"altforge: vision draft failed for {r.src}: {exc}",
                              file=sys.stderr)
                        suggestions[id(r)] = suggest_alt(r)
    render = {"text": render_text, "json": render_json,
              "markdown": render_markdown}[args.format]
    print(render(refs, suggestions))
    score = summarize(refs)["score"]
    if args.fail_under is not None:
        return 1 if score < args.fail_under else 0
    return 1 if any(r.is_issue for r in refs) else 0
