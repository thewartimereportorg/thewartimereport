# The Wartime Report

Source of [thewartimereport.com](https://thewartimereport.com), an independent sourced record of active global conflicts, the 2026 Iran war, and their political and economic connections.

## How it works

All text lives in `content/`. A small Python program with no dependencies turns it into the website, and GitHub Pages serves the `main` branch. **Do not edit the generated HTML**; the next build overwrites it.

| Path | What it is |
| --- | --- |
| `content/conflicts/` | Active and archived conflict hubs (JSON), facts and documented cross-conflict connections |
| `content/timeline/` | Events by month (JSON), each with a source |
| `content/reports/` | Daily reports from Day 297 on (Markdown) |
| `content/legacy/` | Reports for Days 1 to 36, as corrected in December 2026 |
| `content/articles/` | Analysis, investigations and monthly chapters |
| `content/markets/` | Short market notes |
| `content/pages/` | About, corrections and the introduction |
| `content/facts.json` | Key figures on the Start here page |
| `content/site.json` | War phases, chart labels, redirects, withdrawn reports |
| `data/markets/` | Oil, fuel and market series from FRED |
| `tools/` | Builder, checks and publishing script |

`content/README.md` describes the file formats and the sourcing rules.

## Commands

```bash
python3 tools/build.py              # build the site
python3 tools/check.py              # check content, HTML and internal links
python3 tools/check.py --links-all  # also open every source link
python3 -m http.server              # preview at http://localhost:8000
tools/publish.sh "message"          # build, check, commit and publish
```

`publish.sh` stops without publishing if any check fails.

## Corrections

If you find an error, please [open an issue](https://github.com/thewartimereportorg/thewartimereport/issues). Past corrections are listed on the [corrections page](https://thewartimereport.com/pages/corrections.html).
