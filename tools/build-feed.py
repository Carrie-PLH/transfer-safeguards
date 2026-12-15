#!/usr/bin/env python3
"""Write site/feed.xml, an Atom feed of the change record's issues and the homepage's
change-record section.

One entry per issue section on site/changes.html (a <section id="YYYY-MM">).
Each entry carries the issue's heading as its title, its first paragraph as
its summary, and a link to the issue's anchor on /changes/. An entry's date is
the date of the commit that first added that issue's section to
site/changes.html, so the feed says when an issue was published and nothing
else. An issue not yet committed takes today's date until it is.

The feed restates nothing the page does not already say. It quotes no source
and carries no change-log text beyond the issue's own opening paragraph.

The same pass rewrites the homepage's change-record section (added
2026-11-29), between the CHANGE-RECORD markers in site/index.html, from the
newest issue: its heading and its opening paragraph, word for word. Until then
the record was linked from the About page alone, so a reader arriving at the
homepage never learned that the site had caught a source changing.

Usage:
  python3 tools/build-feed.py          write site/feed.xml and the homepage section
  python3 tools/build-feed.py --check  exit 1 if either is stale
"""
import datetime, html, re, subprocess, sys
from pathlib import Path
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parent.parent
PAGE = ROOT / "site" / "changes.html"
FEED = ROOT / "site" / "feed.xml"
HOME = ROOT / "site" / "index.html"
BASE = "https://roomandrecourse.com"
TITLE = "Room & Recourse: the change record"
SUBTITLE = ("What moved across every page on this site, month by month: what the states "
            "changed in their own documents, what this project got wrong "
            "and corrected, and what was added.")
# The homepage section. BAND_NO is its section number; empty means this site's
# homepage carries no generated section and only the feed is written.
BAND_NO = "04"
BAND_CLASS = "section"
BAND_TAIL = "Every state page carries its own change log, and where a state changed wording a page quotes, the superseded wording is quoted beside the current."

SECTION = re.compile(r'<section[^>]*\bid="(\d{4}-\d{2})"[^>]*>(.*?)</section>', re.S)
BAND = re.compile(
    r"(<!-- CHANGE-RECORD:BEGIN[^>]*-->\n)(.*?)(<!-- CHANGE-RECORD:END -->)", re.S)
FIG = re.compile(
    r"(<!-- FIG:BEGIN[^>]*-->\n)(.*?)(<!-- FIG:END -->)", re.S)
DOCKET = re.compile(r'<dl class="docket">(.*?)</dl>', re.S)
ROW = re.compile(r"<div><dt>(.*?)</dt>\s*<dd>(.*?)</dd></div>", re.S)
LEAD = re.compile(r"<p[^>]*><strong>(.*?)</strong>\s*(.*?)</p>", re.S)


def plain(s):
    s = re.sub(r"<[^>]+>", "", s)
    return re.sub(r"\s+", " ", html.unescape(s)).strip()


def first_added(issue):
    out = subprocess.run(
        ["git", "log", "--reverse", "--format=%cI", "-S", f'id="{issue}"',
         "--", "site/changes.html"],
        cwd=ROOT, capture_output=True, text=True, check=True).stdout.split()
    if out:
        return datetime.datetime.fromisoformat(out[0]).astimezone(
            datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    return datetime.date.today().strftime("%Y-%m-%dT00:00:00Z")


def issues():
    """(issue, heading, opening paragraph as plain text, as HTML), newest first."""
    text = PAGE.read_text(encoding="utf-8")
    found = []
    for issue, body in SECTION.findall(text):
        h2 = re.search(r"<h2[^>]*>(.*?)</h2>", body, re.S)
        p = re.search(r"<p[^>]*>(.*?)</p>", body, re.S)
        if not h2 or not p:
            sys.exit(f"build-feed: issue {issue} has no <h2> or opening <p>")
        found.append((issue, plain(h2.group(1)), plain(p.group(1)),
                      p.group(1).strip()))
    if not found:
        sys.exit("build-feed: no issue sections found on site/changes.html")
    found.sort(key=lambda e: e[0], reverse=True)
    return found


def build():
    entries = [(i, t, s, first_added(i)) for i, t, s, _ in issues()]
    updated = max(e[3] for e in entries)
    lines = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        '<feed xmlns="http://www.w3.org/2005/Atom">',
        f"<title>{escape(TITLE)}</title>",
        f"<subtitle>{escape(SUBTITLE)}</subtitle>",
        f'<link rel="alternate" type="text/html" href="{BASE}/changes/"/>',
        f'<link rel="self" type="application/atom+xml" href="{BASE}/feed.xml"/>',
        f"<id>{BASE}/changes/</id>",
        f"<updated>{updated}</updated>",
        "<author><name>Field Assembly</name><uri>https://fieldassembly.net</uri></author>",
    ]
    for issue, title, summary, date in entries:
        url = f"{BASE}/changes/#{issue}"
        lines += [
            "<entry>",
            f"<title>{escape(title)}</title>",
            f'<link rel="alternate" type="text/html" href="{url}"/>',
            f"<id>{url}</id>",
            f"<published>{date}</published>",
            f"<updated>{date}</updated>",
            f"<summary>{escape(summary)}</summary>",
            "</entry>",
        ]
    lines.append("</feed>")
    return "\n".join(lines) + "\n"


def band():
    """The homepage's change-record section, from the newest issue.

    It repeats the issue's own opening paragraph and nothing else, so the
    homepage cannot say something about a month that the record does not.
    """
    issue, title, _, opening = issues()[0]
    return (
        f'<section class="{BAND_CLASS}" id="change-record">\n'
        f'  <div class="section-no">{BAND_NO}<small>The change record</small></div>\n'
        "  <div>\n"
        f"    <h2>What changed in {html.escape(title)}</h2>\n"
        f'    <p class="mw">{opening}</p>\n'
        f'    <p class="mw">{BAND_TAIL} <a href="/changes/#{issue}">The {html.escape(title)} issue</a> '
        'is the newest; <a href="/changes/">the change record</a> holds every issue, '
        'and an <a href="/feed.xml">Atom feed</a> carries each new one.</p>\n'
        "  </div>\n"
        "</section>\n")


def fig():
    """The homepage's Fig. 1 (added 2026-12-15): the first entry in the newest
    issue that has a docket, with its rows word for word.

    It restates nothing the issue does not already say: the label and the
    sentence under it are that entry's own opening, and every row, including
    a superseded wording struck through, is copied from its docket. An issue
    with no docket yields no figure.
    """
    issue, title, _, _ = issues()[0]
    body = next(b for i, b in SECTION.findall(PAGE.read_text(encoding="utf-8")) if i == issue)
    for m in DOCKET.finditer(body):
        rows = ROW.findall(m.group(1))
        lead = LEAD.findall(body[:m.start()])
        if not (rows and lead):
            continue
        label, what = lead[-1]
        mm = re.match(r"^(.*?[.!?])(?=\s+[A-Z]|$)", what.strip(), re.S)
        what = mm.group(1) if mm else what
        out = []
        for dt, dd in rows[:4]:
            dd = dd.strip()
            out.append('    <div class="row"><dt>' + dt.strip() + '</dt><dd>'
                       + ("<del>" + dd + "</del>" if dt.strip().startswith("Was") else dd) + "</dd></div>")
        return (
            '<section class="panel" aria-labelledby="fig-h">\n'
            f'  <div class="cols"><span>Fig. 1</span><span id="fig-h">{label.strip()} In the {html.escape(title)} issue of the change record.</span></div>\n'
            f'  <p class="what">{what.strip()}</p>\n'
            '  <dl class="ledger">\n' + "\n".join(out) + "\n  </dl>\n"
            f'  <p class="cap">Quoted word for word from the state\'s own publication. <a href="/changes/#{issue}">The full entry</a>, with what else changed that month, is in the change record.</p>\n'
            '</section>\n')
    return ""


def home_with_band():
    text = HOME.read_text(encoding="utf-8")
    if not BAND.search(text):
        sys.exit("build-feed: site/index.html has no CHANGE-RECORD markers")
    new = BAND.sub(lambda m: m.group(1) + band() + m.group(3), text)
    if FIG.search(new):
        new = FIG.sub(lambda m: m.group(1) + fig() + m.group(3), new)
    return text, new


if __name__ == "__main__":
    out = build()
    if "--check" in sys.argv:
        stale = []
        if not FEED.exists() or FEED.read_text(encoding="utf-8") != out:
            stale.append("feed.xml is stale")
        if BAND_NO:
            was, now = home_with_band()
            if was != now:
                stale.append("the homepage's change-record section is stale")
        if stale:
            print("; ".join(stale) + ": run python3 tools/build-feed.py")
            sys.exit(1)
        print("feed.xml" + (" and the homepage section match" if BAND_NO else " matches")
              + " site/changes.html")
    else:
        FEED.write_text(out, encoding="utf-8")
        print(f"wrote {FEED.relative_to(ROOT)} ({out.count('<entry>')} issues)")
        if BAND_NO:
            was, now = home_with_band()
            if was != now:
                HOME.write_text(now, encoding="utf-8")
            print("homepage change-record section "
                  + ("rewritten" if was != now else "already current"))
