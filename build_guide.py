"""Build the complete printable guide in multiple passes so TOC and index pages resolve."""
import json
import os
import re
import time

import pymupdf as fitz
from reportlab.platypus import NextPageTemplate, PageBreak, Spacer

from guide_config import INDEX_KEYS, TOC_ITEMS
from guide_lib import GuideDoc
from content_start import quick_find_page, toc_page
from content_expert_power import expert_power_chapter
from content_expert_storage import memory_expert_pages, storage_expert_pages
from content_recovery_extra import recovery_extra_pages
from content_bsod_boot import chapter_bsod
from content_bsod_extra import bsod_extra_pages
from content_expert_kernel_boot import kernel_verifier_pages, boot_expert_chapter
from content_boot_extra import boot_extra_pages
from content_update import chapter_update
from content_update_extra import update_extra_pages
from content_error_vault import chapter_error_vault
from content_commands import chapter_commands
from content_power_board import power_extra_pages, board_extra_pages
from content_expert_board_mac import board_advanced_pages, mac_expert_pages
from content_software_extra import software_extra_pages
from content_expert_software import software_expert_chapter
from content_parts import chapter_parts
from content_appendix import chapter_drivers

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
BUILD_DIR = os.path.join(BASE_DIR, "build")
FINAL_NAME = "Computer-Repair-Field-Guide-Bench-Reference.pdf"
FINAL_PATH = os.path.join(BASE_DIR, FINAL_NAME)


def make_story(pages):
    story = [NextPageTemplate("body"), PageBreak()]
    story += toc_page(pages) + [PageBreak()]
    story += quick_find_page(pages)
    story += expert_power_chapter(pages)
    story += power_extra_pages(pages)
    story += memory_expert_pages(pages)
    story += storage_expert_pages(pages)
    story += recovery_extra_pages(pages)
    story += chapter_bsod(pages)
    story += bsod_extra_pages(pages)
    story += kernel_verifier_pages(pages)
    story += boot_expert_chapter(pages)
    story += boot_extra_pages(pages)
    story += chapter_update(pages)
    story += update_extra_pages(pages)
    story += chapter_error_vault(pages)
    story += chapter_commands(pages)
    story += board_extra_pages(pages)
    story += board_advanced_pages(pages)
    story += mac_expert_pages(pages)
    story += software_expert_chapter(pages)
    story += software_extra_pages(pages)
    story += chapter_parts(pages)
    story += chapter_drivers(pages)
    story += [NextPageTemplate("back"), PageBreak(), Spacer(1, 1)]
    return story


FAST_ROUTE = [
    ("Dead board / no POST", "post_fix"),
    ("Bug check / crash dump", "bsod_read"),
    ("UEFI / boot repair", "uefi_repair"),
    ("Update servicing failure", "wu_advanced"),
    ("Drive errors / NVMe", "drive_diag"),
    ("Encrypted volume", "encrypted_drives"),
    ("Board-level fault", "board_schematic"),
    ("Mac firmware / DFU", "mac_firmware"),
]


def _spans(page):
    """Return (text, rect) for each text span on a page."""
    out = []
    for block in page.get_text("dict")["blocks"]:
        if block["type"] != 0:
            continue
        for line in block["lines"]:
            for span in line["spans"]:
                text = span["text"].strip()
                if text:
                    out.append((text, fitz.Rect(span["bbox"])))
    return out


def _one_span(spans, text, page_name):
    found = [rect for label, rect in spans if label == text]
    if len(found) != 1:
        raise SystemExit(f"Expected one {text!r} label on {page_name}, found {len(found)}")
    return found[0]


def _add_link(page, rect, target_page):
    """Link rect to a 1-based page number."""
    page.insert_link({"kind": fitz.LINK_GOTO, "from": rect, "page": target_page - 1,
                      "to": fitz.Point(0, 0), "zoom": 0})


REF_RE = re.compile(r"\b(pages?|p\.)\s*(\d+)(?:\s*[–—-]\s*\d+)?", re.I)
TRAIL_RE = re.compile(r"\b(pages?|p\.)\s*$", re.I)
LEAD_RE = re.compile(r"^\s*(\d+)")
URL_RE = re.compile(r"https?://[A-Za-z0-9._~:/?#\[\]@!$&'()*+,;=%-]+")
URL_LEAD_RE = re.compile(r"[A-Za-z0-9._~:/?#\[\]@!$&'()*+,;=%-]+")


def _lines(page):
    """Return the characters of each line, for exact substring rects."""
    out = []
    for block in page.get_text("rawdict")["blocks"]:
        if block["type"] != 0:
            continue
        for line in block["lines"]:
            chars = [c for span in line["spans"] for c in span["chars"]]
            if chars:
                out.append(chars)
    return out


def _chars_rect(chars, start, end):
    part = chars[start:end]
    return fitz.Rect(min(c["bbox"][0] for c in part), min(c["bbox"][1] for c in part),
                     max(c["bbox"][2] for c in part), max(c["bbox"][3] for c in part))


def _pad(rect, amount=0.7):
    return fitz.Rect(rect.x0 - amount, rect.y0 - amount, rect.x1 + amount, rect.y1 + amount)


def _blocks(page):
    """Return blocks as lists of lines, with each line stored as its characters."""
    out = []
    for block in page.get_text("rawdict")["blocks"]:
        if block["type"] != 0:
            continue
        lines = []
        for line in block["lines"]:
            chars = [c for span in line["spans"] for c in span["chars"]]
            if chars:
                lines.append(chars)
        if lines:
            out.append(lines)
    return out


def _add_url_links(doc):
    """Make every printed http(s) address clickable, including wrapped URLs."""
    count = 0
    for pg in doc:
        for lines in _blocks(pg):
            for li, chars in enumerate(lines):
                text = "".join(c["c"] for c in chars)
                for m in URL_RE.finditer(text):
                    url = m.group(0)
                    segs = [(li, m.start(), m.end())]
                    end = m.end()
                    j = li + 1
                    # Join a URL that wraps to the next line of the same table cell only.
                    # A URL that starts mid-line (for example after "curl.exe -vk" in a
                    # command block) must never swallow the first word of the next command.
                    base_x = chars[0]["bbox"][0]
                    prev_bottom = max(c["bbox"][3] for c in chars)
                    while end == len(text) and j < len(lines):
                        nxt_chars = lines[j]
                        nxt = "".join(c["c"] for c in nxt_chars)
                        low = nxt.lower()
                        # A line that contains its own address starts the next link/cell item.
                        if "http://" in low or "https://" in low:
                            break
                        # A wrapped URL continuation is a single token with no spaces and no
                        # following text, left-aligned with the first line of the cell/paragraph.
                        first = next((c for c in nxt_chars if c["c"].strip()), None)
                        if first is None or abs(first["bbox"][0] - base_x) > 2.0:
                            break
                        nxt_top = min(c["bbox"][1] for c in nxt_chars)
                        if nxt_top - prev_bottom > 6.0 or nxt_top - prev_bottom < -1.0:
                            break
                        lead = len(nxt) - len(nxt.lstrip())
                        stripped = nxt.strip()
                        lm = URL_LEAD_RE.match(stripped)
                        if not lm or stripped[lm.end():].strip():
                            break
                        url += lm.group(0)
                        segs.append((j, lead, lead + lm.end()))
                        text = nxt
                        end = lead + lm.end()
                        prev_bottom = max(c["bbox"][3] for c in nxt_chars)
                        j += 1
                    while url and url[-1] in ".,;:":
                        url = url[:-1]
                        seg_i, seg_s, seg_e = segs[-1]
                        seg_e -= 1
                        if seg_e <= seg_s:
                            segs.pop()
                        else:
                            segs[-1] = (seg_i, seg_s, seg_e)
                    if not url:
                        continue
                    for seg_i, seg_s, seg_e in segs:
                        raw = _chars_rect(lines[seg_i], seg_s, seg_e)
                        cy = (raw.y0 + raw.y1) / 2
                        # Keep the box inside its text line so stacked wrapped pieces do not overlap.
                        rect = fitz.Rect(raw.x0 - 0.4, cy - 3.6, raw.x1 + 0.4, cy + 3.6)
                        pg.insert_link({"kind": fitz.LINK_URI, "from": rect, "uri": url})
                        count += 1
    return count


def add_navigation(pdf_path, pages):
    """Add Contents, Fast route, Quick Find, in-text page links, and bookmarks."""
    doc = fitz.open(pdf_path)
    last_page = len(doc)
    toc_no = pages["front_read"]
    qf_nos = [pages["front_quickfind"]]
    if "front_quickfind_2" in pages:
        qf_nos.append(pages["front_quickfind_2"])
    toc_page = doc[toc_no - 1]
    toc_spans = _spans(toc_page)
    qf_pages = [(n, doc[n - 1], _spans(doc[n - 1])) for n in qf_nos]

    # Contents rows.
    for anchor, title, _ in TOC_ITEMS:
        r = _one_span(toc_spans, title, f"page {toc_no}")
        _add_link(toc_page, fitz.Rect(44, r.y0 - 5.0, 378, r.y1 + 5.0), pages[anchor])

    # Fast route sidebar on the Contents page.
    for label, key in FAST_ROUTE:
        r = _one_span(toc_spans, label, f"page {toc_no}")
        _add_link(toc_page, fitz.Rect(413, r.y0 - 1.3, 540, r.y1 + 1.3), pages[key])

    # Quick Find rows, across one or more index pages.
    for label, key in INDEX_KEYS:
        for page_no, qf_page, qf_spans in qf_pages:
            found = [rect for text, rect in qf_spans if text == label]
            if found:
                r = found[0]
                if r.x0 < 290:
                    rect = fitz.Rect(44, r.y0 - 2.3, 282, r.y1 + 2.3)
                else:
                    rect = fitz.Rect(298, r.y0 - 2.3, 536, r.y1 + 2.3)
                _add_link(qf_page, rect, pages[key])
                break
        else:
            raise SystemExit(f"Quick Find label not found: {label!r}")

    # In-text "page NN", "pages NN", and "p. NN" references.
    # Skip Contents and Quick Find: their references are part of the row links above.
    ref_links = 0
    for page_index in range(1, last_page - 1):
        page_no = page_index + 1
        if page_no in {toc_no, *qf_nos}:
            continue
        pg = doc[page_index]
        pending_tail = None
        for chars in _lines(pg):
            text = "".join(c["c"] for c in chars)
            if chars[0]["bbox"][1] > 740:  # footer page label, not a reference
                pending_tail = None
                continue

            # Finish a reference whose number wrapped to this line.
            if pending_tail is not None:
                lm = LEAD_RE.match(text)
                if lm:
                    target = int(lm.group(1))
                    if 1 <= target <= last_page:
                        _add_link(pg, pending_tail, target)
                        _add_link(pg, _pad(_chars_rect(chars, lm.start(1), lm.end(1))), target)
                        ref_links += 2
                pending_tail = None

            for m in REF_RE.finditer(text):
                target = int(m.group(2))
                if 1 <= target <= last_page:
                    _add_link(pg, _pad(_chars_rect(chars, m.start(), m.end())), target)
                    ref_links += 1

            # "page" at the end of a line; the number is on the next line.
            tm = TRAIL_RE.search(text)
            if tm:
                pending_tail = _pad(_chars_rect(chars, tm.start(), tm.end()))

    url_links = _add_url_links(doc)

    outline = [
        [1, f"Front matter - {title}" if kind == "FM" else f"{kind}  {title}", pages[anchor]]
        for anchor, title, kind in TOC_ITEMS
    ]
    doc.set_toc(outline)

    tmp = pdf_path + ".tmp"
    doc.save(tmp, garbage=3, deflate=True)
    doc.close()
    os.replace(tmp, pdf_path)
    print(f"Navigation: {len(TOC_ITEMS)} Contents links, {len(FAST_ROUTE)} Fast route links, "
          f"{len(INDEX_KEYS)} Quick Find links, {ref_links} page-reference links, "
          f"{url_links} web links, {len(outline)} bookmarks")


def main():
    os.makedirs(BUILD_DIR, exist_ok=True)
    pages = {}
    tmp_pdf = os.path.join(BUILD_DIR, "pass.pdf")
    for attempt in range(1, 7):
        t0 = time.time()
        doc = GuideDoc(tmp_pdf)
        doc.build(make_story(pages))
        new_pages = dict(doc.pages)
        changed = new_pages != pages
        print(f"pass {attempt}: {len(new_pages)} anchors, stable={not changed}, {time.time() - t0:.1f}s", flush=True)
        pages = new_pages
        if not changed:
            break

    missing_toc = [k for k, _, _ in TOC_ITEMS if k not in pages]
    missing_idx = [k for _, k in INDEX_KEYS if k not in pages]
    print("missing TOC anchors:", missing_toc)
    print("missing index anchors:", missing_idx)
    if missing_toc or missing_idx:
        raise SystemExit("Fix missing anchors before the final build.")
    if len(INDEX_KEYS) % 2 != 0:
        print("note: index has an odd number of entries; the second column is one row shorter")

    doc = GuideDoc(FINAL_PATH)
    doc.build(make_story(pages))
    final_pages = dict(doc.pages)
    if final_pages != pages:
        moved = sorted(set(final_pages.items()) ^ set(pages.items()))
        print("WARNING: anchors moved on the final build:", moved[:10])
        raise SystemExit("Page map changed on final pass; rebuild needed.")
    add_navigation(FINAL_PATH, final_pages)
    with open(os.path.join(BUILD_DIR, "pages.json"), "w", encoding="utf-8") as fh:
        json.dump(final_pages, fh, indent=2, sort_keys=True)
    from build_search_index import main as build_search_site
    build_search_site(final_pages)
    print(f"FINAL: {FINAL_PATH}")
    print(f"Total anchors: {len(final_pages)}")
    for key, label, _ in TOC_ITEMS:
        print(f"  {key:18s} p{final_pages[key]:>2}  {label}")
    print("\nIndex:")
    for label, key in INDEX_KEYS:
        print(f"  p{final_pages[key]:>2}  {label} [{key}]")


if __name__ == "__main__":
    main()
