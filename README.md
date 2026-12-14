# altforge

Audit the alt text on every image in a Markdown or HTML project, and draft
better alt text for the ones that are missing, empty, or weak. Drafts come
from the filename and the surrounding heading by default (fully offline), or
from a vision model when you opt in with an API key.

## Why

Screen readers read alt text out loud. A missing `alt`, an empty one on a
meaningful image, or a lazy one like `alt="image"` makes a post or a docs
page worse for blind readers and worse for search. Blogs and portfolios
accumulate these quietly because nothing fails. altforge makes it a check
you can run locally or in CI, with a score and a suggested fix per image.

## What it checks

- **missing** — an HTML `<img>` with no `alt` attribute at all
- **empty** — a Markdown image with `![]()` (ambiguous, so flagged)
- **weak** — generic text (`image`, `photo of ...`), the filename repeated
  as alt text, or alt text under 3 characters
- **decorative** — HTML `alt=""`, which is the correct way to mark a
  decorative image, so it counts as good
- **ok** — everything else

Each issue comes with a suggested alt drafted from the image filename plus
the nearest heading above it, capped at 125 characters.

## Install

Python 3.11+, no third-party dependencies.

```bash
git clone https://github.com/GuillermoBarreto/altforge.git
cd altforge
pip install .
```

Or just run it from the checkout: `python -m altforge scan <path>`.

## Usage

```bash
# Scan a file or a whole directory tree
altforge scan content/
altforge scan content/post.md

# Machine-readable or paste-into-a-PR output
altforge scan content/ --format json
altforge scan content/ --format markdown

# CI gate: fail only below a score instead of on any issue
altforge scan content/ --fail-under 90
```

Example output on the bundled sample (`examples/sample-post.md`, which has
intentionally mixed alt text):

```text
altforge: 4 images, score 50/100 (1 ok, 1 decorative, 1 missing, 1 empty, 0 weak)
  sample-post.md:5 [empty] images/dashboard-latency-chart.png
      suggested alt: dashboard latency chart (Sample post (intentionally mixed alt text))
  sample-post.md:7 [missing] images/team-whiteboard.jpg
      suggested alt: team whiteboard (Sample post (intentionally mixed alt text))
```

Exit code is `1` when issues are found (or the score is under
`--fail-under`), `0` otherwise, so it drops straight into CI.

### Vision-model drafts (optional)

With `--ai`, altforge asks an OpenAI-compatible vision model to draft alt
text for flagged images that have an `http(s)` URL. The key is read from the
environment only — never from a flag or a file:

```bash
export OPENAI_API_KEY=...        # or ALTFORGE_API_KEY
export ALTFORGE_MODEL=gpt-4o-mini  # optional
export ALTFORGE_BASE_URL=https://api.openai.com/v1  # optional, any compatible API
altforge scan content/ --ai
```

If no key is set, or a request fails, altforge falls back to the offline
filename/heading suggestion and says so on stderr. The audit never crashes
because the model did.

## Development

```bash
python -m unittest discover -s tests -v
```

## Roadmap

- `--fix` mode that writes accepted suggestions back into the source files
- JSX/TSX `<img>` and `next/image` scanning
- Local image files sent to the vision model as data URLs
- Per-file scores and a baseline file for adopting altforge on a big site

## License

MIT — see [LICENSE](LICENSE).
