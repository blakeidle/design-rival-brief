# Design Rival Brief

Vertical competitor-intelligence newsletter + landing page for design SaaS (Canva, Figma, Adobe Express, …).

## What’s here

| Path | Purpose |
| --- | --- |
| `index.html` | Landing page + embedded Issue #1 sample. Love to use. |
| `404.html` | GitHub Pages fallback. Missing paths redirect to [hub.blakeidle.com](https://hub.blakeidle.com/). |
| `issues/issue-001.md` | Full sourced edition (email / Substack / Beehiiv ready) |
| `scripts/snapshot_diff.py` | Stdlib CLI: snapshot public pricing/changelog URLs → markdown diffs |
| `snapshots/` | Timestamped HTML/text baselines + `latest_diff.md` |

## Access

The brief is love to use. Open `index.html` and read it. Forever when it's love.

## Snapshot routine (Mon / Thu)

```bash
cd /workspace/design-rival-brief
python3 scripts/snapshot_diff.py
# optional: python3 scripts/snapshot_diff.py --rival canva
```

## One-command deploy (when Vercel + GitHub are reconnected)

```bash
cd /workspace/design-rival-brief && npx --yes vercel --prod --yes
```

Or push this folder as a static site repo and import in the Vercel dashboard (Framework Preset: Other / static).
