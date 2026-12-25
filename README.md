# Computer Repair Field Guide — Bench Reference

An expert-level, printable US Letter repair reference for PC and Mac bench work.
It covers power and POST, memory, storage and data recovery, BSOD analysis, UEFI
and boot repair, Windows update servicing, error codes, command reference,
board-level repair, Mac firmware, parts sources, and OEM portals.

The repo also holds the source files that build the PDF, and a small search site
that lets you find an error code and open the matching guide page.

## What is in this repo

| Path | Purpose |
| --- | --- |
| `Computer-Repair-Field-Guide-Bench-Reference.pdf` | The finished 88-page guide. |
| `build_guide.py` | Builds the PDF and its navigation, then calls the search index build. |
| `build_search_index.py` | Reads the finished PDF and writes `site/public/error-codes.js`. |
| `guide_config.py` | Contents list (`TOC_ITEMS`) and Quick Find index (`INDEX_KEYS`). |
| `guide_lib.py` | Shared layout, styles, tables, callouts, and page templates. |
| `content_*.py` | The guide text and tables, one module per chapter or topic group. |
| `assets/` | The fonts used in the PDF (Barlow, Barlow Condensed, JetBrains Mono). |
| `site/` | The error-code search site (Worker + static files). |
| `build/` | Build output (not committed): `pass.pdf`, `pages.json`, `build.log`. |

## Rebuild the PDF

Requirements: Python 3.10 or newer, `reportlab`, and `pymupdf`.

```bash
pip install reportlab pymupdf
python3 build_guide.py
```

The build takes a few minutes. It runs the layout in passes until the page numbers
stop changing, because the Contents and Quick Find pages must list the correct page
for every section. Then it adds internal links, page references, web links, and
bookmarks, and writes the result to `Computer-Repair-Field-Guide-Bench-Reference.pdf`.

It also writes:

- `build/pages.json` — the page number of every section anchor.
- `site/public/error-codes.js` — the search data built from the new PDF.
- `site/public/Computer-Repair-Field-Guide-Bench-Reference.pdf` — a copy of the PDF for the site.

The build stops with an error if any Contents or Quick Find anchor is missing, or if
the page map changes on the final pass. In that case, fix the anchor or content and
run the build again.

To keep a build log:

```bash
python3 build_guide.py > build/build.log 2>&1
```

To rebuild only the search data from the current PDF (for example after editing
`build_search_index.py`):

```bash
python3 build_search_index.py
```

This needs an existing `build/pages.json` for the guide references and page topics.

## How the build works

- `content_*.py` modules return ReportLab story lists. They get page numbers from a
  shared `pages` dict, keyed by anchor names such as `post_fix` or `ch07`.
- `guide_config.py` defines the chapter list and the Quick Find entries. Every key
  there must exist as an anchor in the content.
- `build_guide.py` measures the finished pages with PyMuPDF, adds link rectangles
  for Contents, Fast route, Quick Find, page references, and URLs, and sets the
  PDF bookmarks.
- `build_search_index.py` reads the error-code tables from the finished PDF. It
  merges split rows, repairs wrapped code names, splits numbered fixes into steps,
  and adds related guide pages via `PAGE_GUIDE_REFS`. Rows whose guide text is
  prose use `STEP_OVERRIDES`.

## Search site

The site is a small Cloudflare Worker that serves static files.

```
site/
  worker.js          Worker entry: returns env.ASSETS.fetch(request)
  manifest.json      Deploy manifest (entrypoint, modules, assetsDirectory: public)
  site.json          Site IDs and URLs
  public/
    index.html       Search page, PDF viewer panel, download link
    app.js           Search, ranking, result cards, and PDF page jumps
    styles.css       Page styles
    error-codes.js   Generated data: window.ERROR_CODES, window.GUIDE_TOPICS, window.GUIDE_PAGES
    Computer-Repair-Field-Guide-Bench-Reference.pdf   Copy for the viewer and download
```

How it works:

- `window.ERROR_CODES` is a list of entries with `code`, `name`, `meaning`, `fix`,
  `steps`, `fixIntro`, `refs`, `page`, and `section`. Each entry comes from a PDF
  error-code table row. `refs` are related guide pages, shown as links under the fix.
- `window.GUIDE_TOPICS` holds topic entries that are not error codes, such as the
  Windows password reset procedure.
- `window.GUIDE_PAGES` maps section anchors to PDF page numbers. The Quick links at
  the bottom of the page use these keys.
- `app.js` merges the topics and codes, builds a search text per entry, and ranks
  matches. Exact codes rank first, then patterns, names, meanings, steps, and guide
  reference labels. A result click opens the PDF in the viewer at the matching page.
- The PDF viewer is an `<iframe>` pointed at the PDF with a `#page=N` fragment.
  `Open in new tab` opens the full PDF.

When you change `app.js`, `styles.css`, `index.html`, or `error-codes.js`, bump the
`?v=` version string in `index.html` so browsers load the new files.

The site deploys from `site/manifest.json`. It is not deployed by `build_guide.py`.

## Notes

- The guide is for trained repair technicians. Confirm model-specific steps in the
  maker's service manual before you act.
- Password reset steps cover local Windows accounts only, and require a PC you own
  or have written permission to repair. Back up data and have the BitLocker recovery
  key before you start.
- The PDF uses US Letter pages and is made to be printed.
