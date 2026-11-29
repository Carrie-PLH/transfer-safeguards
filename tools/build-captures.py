#!/usr/bin/env python3
"""Write site/captures.html: the capture history behind every page, by hash.

tools/retain-packet.py keeps every capture whose source text ever differed,
under tools/packets/history/<slug>/, with a manifest line for every check
whether or not it stored a file. tools/anchor.py hashes those files into dated
manifests in an externally timestamped chain. Until 2026-11-29 none of that
was visible to a reader: a change log said a source changed and the capture
behind the entry could not be named, let alone checked.

This page names them. For every page on the site it lists each retained
capture: the date, what the check found, the SHA-256 of the capture file, and
the first anchor manifest that carries that hash. The capture text itself is
not published (owner decision, 2026-11-29; /verify/ says how to ask for one).
What is published is enough to check one that has been sent: hash it, find
the hash here and in the linked manifest, and verify that manifest's
timestamps.

It is one page, not a block on each state page, on purpose. Where a renderer
exists the gate requires each state page to be byte-identical to a re-render
of its Markdown, and the nightly review adds manifest lines every night; a
block fed by them would fail that gate nightly. Each state page links to its
section here instead, and this page is allowed to trail.

Nothing here reads the clock. The page says the date of the newest check it
includes, so a rebuild with no new check writes the same bytes.

Usage:
  python3 tools/build-captures.py          write site/captures.html
  python3 tools/build-captures.py --check  exit 1 if a row on the page is false

--check does not fail for a page that is merely behind. It fails when a row
names a capture file that is missing, or prints a hash that is not that
file's hash: the things that would make the page say something untrue.
"""
import hashlib, html, json, os, re, subprocess, sys, tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
HISTORY = ROOT / "tools" / "packets" / "history"
ANCHORS = ROOT / "anchors"
PUBLISHED_ANCHORS = ROOT / "site" / "anchors"
SHELL = ROOT / "site" / "verify.html"      # header, footer and head are taken from it
PAGE = ROOT / "site" / "captures.html"
SEO_TOOL = ROOT.parent / "field-assembly-standard" / "tools" / "apply-seo-head.py"

BASE = "https://roomandrecourse.com"
NAME = "Room &amp; Recourse"
PLAIN = "Room & Recourse"


def unit_page(slug):
    """Display name and URL of the page a capture series belongs to, or None."""
    if slug == "federal":
        return "The federal floor", "/federal/"
    if (ROOT / "site" / "states" / f"{slug}.html").exists():
        return name_of(slug), f"/states/{slug}/"
    return None

MONTHS = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()
E = html.escape

# What each result means, in the words retain-packet.py's own account supports.
# None of them says a source changed: `drift` records that the page's
# quotations did not all match the capture, which a change of extraction can
# also cause, and the page's change log is where the cause is written down.
FOUND = {
    "baseline": "The text differed from the capture before it.",
    "confirmed": "The text differed from the capture before it. Every quotation on the page still matched.",
    "drift": "The page's quotations did not all match this capture. Kept, and the page not changed by the check.",
    "rebuild": "The page was rebuilt against this capture.",
    "accepted": "The page was rebuilt against this capture. A difference in how the document is read remains, and is recorded.",
}
# The first capture of a source set has no capture before it to differ from.
FIRST = {
    "baseline": "First capture retained.",
    "confirmed": "First capture retained. Every quotation on the page matched.",
    "drift": "First capture retained. The page's quotations did not all match it.",
    "rebuild": "First capture retained. The page was rebuilt against it.",
    "accepted": "First capture retained. The page was rebuilt against it. A difference in how the document is read remains, and is recorded.",
}


def short(iso):
    y, m, d = iso[:10].split("-")
    return f"{MONTHS[int(m) - 1]} {int(d)}, {y}"


def name_of(slug):
    words = slug.split("-")
    small = {"of", "the", "and"}
    return " ".join(w if w in small and i else w.capitalize() for i, w in enumerate(words))


def anchor_index():
    """(sha256, path) -> id of the first anchor manifest that carries it."""
    first = {}
    for m in sorted((ANCHORS / "manifests").glob("*.txt")):
        for line in m.read_text(encoding="utf-8", errors="replace").splitlines():
            if line.startswith("#") or "  " not in line:
                continue
            sha, path = line.split("  ", 1)
            first.setdefault((sha, path.strip()), m.stem)
    return first


def units():
    """(slug, display name, page URL) for every capture series with a page."""
    out = []
    for d in sorted(p for p in HISTORY.iterdir() if p.is_dir()):
        target = unit_page(d.name)
        if target:
            out.append((d.name,) + target)
    return out


def rows_for(slug, anchored):
    lines = []
    mf = HISTORY / slug / "manifest.jsonl"
    if not mf.exists():
        return [], 0, None, None
    for raw in mf.read_text(encoding="utf-8").splitlines():
        if raw.strip():
            lines.append(json.loads(raw))
    rows, seen, kinds_seen = [], set(), set()
    for d in lines:
        if not d.get("stored") or d["capture"] in seen:
            continue
        f = HISTORY / slug / d["capture"]
        if not f.exists():
            continue
        seen.add(d["capture"])
        rel = f.relative_to(ROOT).as_posix()
        sha = hashlib.sha256(f.read_bytes()).hexdigest()
        kind = d.get("kind", "main")
        table = FOUND if kind in kinds_seen else FIRST
        kinds_seen.add(kind)
        rows.append({"date": d["date"], "kind": kind,
                     "found": table.get(d["result"], d["result"]), "path": rel, "sha": sha,
                     "anchor": anchored.get((sha, rel))})
    dates = sorted(d["date"] for d in lines)
    return rows, len(lines), (dates[0] if dates else None), (dates[-1] if dates else None)


def render():
    anchored = anchor_index()
    sections, toc, newest, n_rows, n_checks = [], [], "", 0, 0
    for slug, name, url in units():
        rows, checks, first, last = rows_for(slug, anchored)
        if not rows:
            continue
        newest = max(newest, last)
        n_rows += len(rows)
        n_checks += checks
        toc.append(f'<a href="#{E(slug)}">{E(name)}</a>')
        body = []
        for r in rows:
            if r["anchor"]:
                day = short(r["anchor"][:10])
                pub = PUBLISHED_ANCHORS / "manifests" / f'{r["anchor"]}.txt'
                anchor = (f'<a href="/anchors/manifests/{E(r["anchor"])}.txt">{day}</a>'
                          if pub.exists() else f'{day}, not yet in the published chain')
            else:
                anchor = "Not yet anchored"
            kind = "" if r["kind"] == "main" else f' <span class="dim">Source set: {E(r["kind"])}.</span>'
            body.append(
                f'        <tr data-capture="{E(r["path"])}"><td data-label="Captured">{short(r["date"])}</td>'
                f'<td data-label="What the check found">{E(r["found"])}{kind}</td>'
                f'<td data-label="SHA-256 of the capture file"><code class="sha">{r["sha"]}</code></td>'
                f'<td data-label="First anchored">{anchor}</td></tr>')
        other = checks - len(rows)
        count = (f'{checks} check{"" if checks == 1 else "s"}, {short(first)} to {short(last)}'
                 f' &middot; {len(rows)} retained capture{"" if len(rows) == 1 else "s"}'
                 + (f' &middot; {other} further check{"" if other == 1 else "s"} found the '
                    'text unchanged' if other > 0 else ''))
        sections.append(f'''    <div class="capture-unit" id="{E(slug)}">
      <h3><a href="{E(url)}">{E(name)}</a></h3>
      <p class="docket-note">{count}</p>
      <table class="claim-table capture-table">
        <thead><tr><th>Captured</th><th>What the check found</th><th>SHA-256 of the capture file</th><th>First anchored</th></tr></thead>
        <tbody>
{chr(10).join(body)}
        </tbody>
      </table>
    </div>''')
    main = f'''<main id="main">

<section class="section reveal">
  <div class="section-no"></div>
  <div>
    <h1>The capture history</h1>
    <p class="lede" style="margin-top:1.5rem;">Every page on this site is built from captures of its sources, and a capture is never overwritten. This page lists each retained capture behind each page: when it was made, what the check that made it found, and the SHA-256 of the capture file, which is the number the timestamped chain records.</p>
    <p class="mw" style="margin-top:1rem;">{n_rows} retained captures from {n_checks} checks, through {short(newest)}. This page is refreshed when the site is updated, so it can trail the newest check by some days.</p>
  </div>
</section>

<section class="section section--raise">
  <div class="section-no">01<small>Reading it</small></div>
  <div>
    <h2>What a row says</h2>
    <p class="mw">A capture is retained when the text of a page&rsquo;s sources differs from the capture before it. A check that finds the same text adds nothing to this list; those checks are counted above each table. What a source changed, in words, is in the page&rsquo;s own change log and in <a href="/changes/">the change record</a>. A row here does not say a source changed: a difference can also come from how a document was read, and the change log says which.</p>
    <p class="mw">The hash is of the capture file as retained. The last column is the date of the first anchor manifest that carries that hash, linked; <a href="/verify/">How to check this record</a> explains the chain behind it. The capture text itself is not published here. To get one, see <a href="/verify/#earlier">what a source said on an earlier date</a>; a capture that is sent can be hashed and matched against its row.</p>
  </div>
</section>

<section class="section">
  <div class="section-no">02<small>The captures</small></div>
  <div>
    <h2>By page</h2>
    <nav class="jump capture-jump" aria-label="Pages">
    {" ".join(toc)}
    </nav>
{chr(10).join(sections)}
  </div>
</section>

</main>'''
    shell = SHELL.read_text(encoding="utf-8")
    page = re.sub(r'<main id="main">.*?</main>', lambda m: main, shell, flags=re.S)
    page = re.sub(r"<title>.*?</title>", f"<title>The capture history — {NAME}</title>", page, count=1, flags=re.S)
    page = page.replace(f'href="{BASE}/verify/"', f'href="{BASE}/captures/"')
    desc = (f"Every retained capture behind every {PLAIN} page: its date, what the check found, "
            "the SHA-256 of the capture file, and the anchor manifest that timestamps it.")
    page = re.sub(r'(<meta name="description" content=")[^"]*(")',
                  lambda m: m.group(1) + E(desc) + m.group(2), page, count=1)
    style = ('<style>.capture-unit{margin-top:2.5rem}.capture-unit h3{margin-bottom:.3rem}'
             '.capture-table{max-width:none;table-layout:fixed}.capture-table th:nth-child(1){width:7.5rem}'
             '.capture-table th:nth-child(4){width:8rem}.capture-table th:nth-child(3){width:34%}'
             '.capture-table .sha{font-size:.7rem;word-break:break-all}'
             '.capture-table td{vertical-align:top}.capture-jump{flex-wrap:wrap;margin-bottom:1rem}'
             '@media (max-width:760px){.capture-table thead{display:none}'
             '.capture-table,.capture-table tbody,.capture-table tr,.capture-table td{display:block;width:auto}'
             '.capture-table tr{padding:.8rem 0;border-bottom:1px solid var(--hair,rgba(128,128,128,.3))}'
             '.capture-table td{border:0;padding:.15rem 0}'
             '.capture-table td::before{content:attr(data-label) ": ";font-size:.7rem;letter-spacing:.06em;'
             'text-transform:uppercase;opacity:.7;display:block}}</style>')
    page = page.replace("</head>", style + "\n</head>", 1)
    return seo_head(page), n_rows, n_checks


def seo_head(page):
    """The shared search block (Open Graph, Twitter, JSON-LD), rebuilt for this page.

    The shell's block describes /verify/. Until 2026-11-29 this tool copied it
    as it stood, so every run put /verify/'s title, description and URL into
    this page's link preview until someone ran apply-seo-head.py afterwards.
    That tool rewrites the block whole from the title, description and
    canonical the page states; tools/build-compare.py makes the same call.
    """
    if not SEO_TOOL.exists():
        raise SystemExit(f"{SEO_TOOL} is not checked out; the search block cannot be built")
    fd, tmp = tempfile.mkstemp(suffix=".html")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            f.write(page)
        r = subprocess.run([sys.executable, str(SEO_TOOL), "--site", ROOT.name,
                            "--rel", "captures.html", "--file", tmp],
                           capture_output=True, text=True)
        if r.returncode != 0:
            raise SystemExit("apply-seo-head.py failed:\n" + r.stdout + r.stderr)
        return Path(tmp).read_text(encoding="utf-8")
    finally:
        os.unlink(tmp)


def check():
    if not PAGE.exists():
        return ["site/captures.html is missing: run python3 tools/build-captures.py"]
    text = PAGE.read_text(encoding="utf-8")
    problems = []
    for path, sha in re.findall(r'<tr data-capture="([^"]+)">.*?<code class="sha">([0-9a-f]{64})</code>', text):
        f = ROOT / html.unescape(path)
        if not f.exists():
            problems.append(f"site/captures.html lists {path}, which is not on disk")
        elif hashlib.sha256(f.read_bytes()).hexdigest() != sha:
            problems.append(f"site/captures.html prints a hash for {path} that is not that file's")
    return problems


if __name__ == "__main__":
    if "--check" in sys.argv:
        problems = check()
        if problems:
            print("\n".join(problems[:20]))
            sys.exit(1)
        print("every capture row matches its file")
        sys.exit(0)
    page, n_rows, n_checks = render()
    PAGE.write_text(page, encoding="utf-8")
    print(f"wrote site/captures.html: {n_rows} retained captures from {n_checks} checks")
