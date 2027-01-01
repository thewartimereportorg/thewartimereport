# Content format

All published text lives here; `tools/build.py` turns it into HTML. Never edit generated HTML by hand.

## timeline/YYYY-MM.json
A JSON list, oldest first:
`{"date":"2026-07-08","title":"Ceasefire collapses","summary":"One to three sentences.","category":"military|diplomacy|shipping|economy|politics|humanitarian","major":true,"conflicts":["iran-war"],"sources":[{"publisher":"Reuters","url":"https://..."}]}`

`major` is reserved for events a reader must know (about 3-6 a month). `conflicts` is an optional list of slugs from `content/conflicts/`.

## conflicts/<slug>.json
One JSON object per active or archived war/conflict (`slug` matches filename):
- Required keys: `slug`, `name`, `short_name`, `region`, `status` (`active` or `archived`), `started` (`YYYY-MM-DD`), `ended` (`null` or `YYYY-MM-DD`), `updated` (`YYYY-MM-DD`), `description` (<=160 chars), `parties` (list), `keywords` (list), `where_it_stands` (Markdown prose with inline source links), `facts` (list of `{value, label, detail, source, url}`), `connections` (list of `{target, kind, summary, source, url}` where `target` is another conflict slug, `global-economy`, or `global-politics`), and `archive_note` (required when `status` is `archived`).
- **Auto-pickup threshold:** add a new `content/conflicts/<slug>.json` when verified reporting confirms direct state-on-state military strikes or sustained multi-day organized armed clashes with casualties or displacement.
- **Auto-archive threshold:** switch `status` to `archived`, set `ended` and `archive_note` when a formal settlement, durable ceasefire, or cessation of military operations holds for 30 consecutive days with no renewed major clashes.

## articles/<slug>.md and reports/day-<N>.md
Front matter between `---` lines, one `key: value` per line, then Markdown.

Keys: `title`, `description` (max 160 characters), `date` (YYYY-MM-DD), `updated` (optional), `kind`
(`chapter`, `analysis`, `explainer`, `investigation` or `report`), and `day` for reports.
Chapters also need `month: YYYY-MM`.

Supported Markdown: `##`, `###`, paragraphs, `-` lists, `1.` lists, `>` quotes, tables, `**bold**`, `*italic*`,
`[text](url)`. No H1 (the title is used), no raw HTML, no images.

## Sourcing rules
- Every factual paragraph and list item carries at least one inline link to the page that supports it.
- Only link pages that were opened and that support the sentence. Link the specific article, never a homepage.
- Prefer wire services, major outlets, official data and primary documents. Wikipedia is for finding sources; it may
  be cited only when nothing better can be opened.
- Attribute claims by a belligerent ("the IRGC said"). If sources conflict, give both figures.
- If it cannot be sourced, leave it out.
- Day 1 is 2026-02-28. Day N = that date + (N-1).
