# Review log — Room & Recourse

Append-only. One entry per review pass. Three results are possible for a page:

- **confirmed** — every source re-fetched and the page still traces to its
  packet; the checked date advances.
- **drift** — a source changed in a way the page's own text depends on. Page
  content is never edited by the pass; the drift is flagged for an owner
  session through `rr-state-page`.
- **unreachable** — the publisher could not be fetched by any transport
  available to the pass. Not a finding about the law, only about the transport.

## 2026-09-03 — rotation initialized

`tools/review-cursor.txt` did not exist and had never existed: no entry for it
in git history, and the working tree was clean, so it was not lost but never
written. Four pages carry retention manifests (iowa and virginia on 2026-09-02,
florida and new-york on 2026-09-03). Those four are not contiguous in the
alphabetical rotation and came two to a night rather than three, so they were
owner-named reviews rather than rotation passes, and a named review does not
advance the cursor. Nothing about the rotation's position was lost, because the
rotation had not started.

Cursor initialized to `alabama`, the alphabetically first published slug, per
the rule in `rr-state-review`. The next pass takes alabama, california and
colorado.

No page content was touched and no checked date was changed by this entry.

## 2026-09-04 — recipe backfill: delaware and washington (Room & Recourse exception)

Scheduled pass (portfolio-nightly-qc-review). tools/recipes/ holds 4 recipes
against 45 published state pages, so the Room & Recourse exception in the
pass's own instructions applies: this repo's slot was spent writing capture
recipes rather than running a review lap, and the review cursor (`alabama`)
is untouched.

**Delaware — recipe written and verified.** Source 1 (16 Del. Admin. Code §
3102) is served as a PDF from a `/api/AdminCode/...` path that looks
JSON-shaped but returns a PDF directly to plain curl (200, no browser
user-agent). pdftotext -layout matches the standing packet's own extraction
(plain/default mode loses the section-number tabular indentation); the
standing packet strips this 5-page document's repeated letterhead more
thoroughly than strip-running-headers manages on a document this short,
which is a cosmetic difference in non-quoted boilerplate, not a fidelity
risk. Sources 2 and 3 (DHCQ contact page, Ombudsman Program page) both use
`.entry-content` as scope, narrower than the standing packet's own capture
(which included site nav and sidebar menus) and confirmed to hold every
contact fact the page quotes. All five verification steps passed: lint
clean, two consecutive captures byte-identical, zero failures against both
states/delaware.md and site/states/delaware.html. Retained as a rebuild
(hash e1fa5277c73f0d37) and promoted.

**Washington — recipe written and verified.** Sources 1 and 2 (RCW 74.42.450,
WAC 388-97-0120) share `#contentWrapper` as scope despite otherwise using
different top-level wrapper classes across the RCW and WAC templates on
app.leg.wa.gov -- narrower than the alternative container on the RCW
template, which pulls in prev/next navigation and a metadata row this page
does not quote. Source 3 (the Ombudsman Program home page) needs `body`:
the phone, fax, TTY number and street address this page quotes all sit in
the site's global footer, outside the page's own `<main>` element, so body
is the narrowest honestly-stated scope that holds everything, matching how
the standing packet itself was captured. All five verification steps
passed: lint clean, two consecutive captures byte-identical, zero failures
against both states/washington.md and site/states/washington.html. Retained
as a rebuild (hash abee18e246f0b712) and promoted.

Neither recipe required a browser transport or any filter beyond
strip-zero-width/trim-lines/collapse-blank-runs (Delaware's PDF source
additionally needs strip-page-numbers and strip-running-headers). Both
states' standing packets were built by hand before either recipe existed;
this pass's recipes reproduce what those packets already said, verified
against the live sources rather than assumed unchanged.

`check-all.py`: 88 pages across 45 states checked against their full
evidence sets, no unexplained failures. `build-status.py`: baseline 44/51,
full 2/51 (delaware and washington now on recipes with a passing check;
florida, iowa, new-york and virginia already had recipes from before this
pass but are not all counted as "full" — that tracker's own criteria, not
touched here).

No queue entries opened.

Reviewer: scheduled pass (portfolio-nightly-qc-review), 2026-09-04.

## 2026-09-05 — working session (tooling), Florida re-captured

Not a review pass. Two capture.py defects the nightly passes had correctly
declined to patch were fixed in a reviewed session (FA-Q-20260904-08,
FA-Q-20260905-01), and Florida was re-captured to exercise both.

**florida — confirmed, promoted.** Captured unattended for the first time:
source 5 (F.A.C. chapter 65-2, served by flrules.org only as a legacy binary
.doc) now runs through capture.py's own extractor, which sniffs the Composite
Document Format header and converts with textutil. The hand `--supply`
workaround recorded in the 2026-09-05 packet is retired, and the recipe's note
for that source was rewritten to say what the tool now does. Recipe digest
unchanged (63c0a1b05d45); notes are outside the digest.

check-fidelity: 0 failures on both states/florida.md and
site/states/florida.html against the fresh capture. Retained and promoted,
hash 6ff0c4db9f3d5b24.

The retention tool's short-packet guard fired on sources 3 and 4
(3145 -> 2986 and 13708 -> 13576 characters) and the loss is the extract_html
fix, not source movement: myflfamilies.com's template carries developer
comments as markup — "Header injected", "LEFT NAV COLUMN", "MOBILE HAMBURGER
BUTTON", "FIX: type=\"button\" + pass this for aria-expanded updates" — which
the old walk appended as document text because bs4's Comment is a
NavigableString subclass, plus a hidden cookie-classification block. Every
removed line was diffed before promoting. No quotation on the page rested on
any of it.

Worth recording for the next reader: the portfolio-wide grep for the two
residue shapes named in FA-Q-20260904-08 (Westlaw's "anchor(", cdph.ca.gov's
SharePoint labels) found nothing in any standing packet, and Florida was
carrying a third shape none of those markers would have caught. The grep was
not a clean bill of health; a re-capture is.

Reviewer: working session, 2026-09-05.

## 2026-09-08 — recipe backfill: georgia (oldest hand-captured state)

Working session, not a rotation pass; the review cursor was not touched.
Georgia was taken first because it is the oldest hand-captured state
(2026-08-30) and CLAUDE.md's backfill guidance starts with the oldest.

**The blocker in the handoff did not exist.** The task was framed as
"rules.sos.ga.gov returns HTTP 403 to curl, so the drafted recipe's `curl`
transport will not work — change it to `web_fetch`." That reproduces, but
only against a user-agent this project does not send. The host refuses a
Chrome user-agent below roughly version 127 and serves the full page to
everything else. Bisected: Chrome/110 and /120 → 403; Chrome/127 — which
is exactly the string `capture.py` pins for `"user_agent": "browser"` —
/128, /130, /135, /140, curl's own default UA, an unrecognised UA of `"x"`,
and no User-Agent header at all → 200 with all 122,226 bytes. Neither
`--http1.1` nor a full browser header set changes the outcome in either
direction, so this is not the HTTP/2 refusal recorded for apps.azsos.gov.
The 2026-08-30 note "returns HTTP 403 to curl" was true of the request that
was made and false of the host; no transport change was needed and none was
made. Both sources capture unattended by plain curl.

Worth generalising: a "403 to curl" in a 2026-08-30 capture note is a claim
about one header set, and CLAUDE.md's transport list carries several of them.
Bisect the user-agent — including *upward*, against a stale-browser WAF rule —
before reaching for an agent transport, alongside the existing advice to
bisect on `--http1.1`.

**georgia — rebuild, promoted.** Recipe digest 8ce6b626783f, hash
5a522ba5f3d3df33, two sources, both `curl` + `html-text` + `body`, no
filters. Lint clean; two consecutive captures byte-identical (and a third
after the notes were rewritten, confirming notes stay outside the digest and
outside the body hash); `check-fidelity` 0 failures against both
`states/georgia.md` and `site/states/georgia.html`, before and after
promotion. `check-all.py`: 102 pages across 52 states, no unexplained
failures.

**The recipe capture is a substantive superset of the hand capture, which is
the finding.** 11,246 words against 8,857 — the recipe *recovers* rule text
the standing packet never held. The session fetch tool rendered Subject
111-8-50's nested lists as markdown tables and silently dropped the
sub-items nested inside the table cells, so the 2026-08-30 packet is missing
the (a)/(b) and (1)/(2) material under at least sixteen subsections,
including 111-8-50-.11(2)(a) — the physician's determination "that failure
to transfer the resident will result in injury or illness to the resident or
others". The packet's character count nonetheless *falls* (86,962 → 69,616),
because the markdown pipe-and-dash scaffolding removed is bulkier than the
text recovered, which is why a size delta alone would have read this
backfill as a loss. Every differing span was diffed at word level, ignoring
table scaffolding, before promoting. The only material dropped is the fetch
tool's own preamble (title, URL, Content-Type, YAML front matter) and, in
source 2, the georgia.gov "The .gov means it's official" interstitial and
three chrome labels; one stray `xml version="1.0"` line from an inline SVG
declaration is gained. No published quotation or contact fact rested on any
of it.

This is a new argument for the backfill beyond reproducibility: a markdown
table renderer standing between a publisher and a packet can drop list
structure without warning, and the states captured that way on 2026-08-30 —
per their own capture notes — are the ones to re-read first.

One artifact recorded and deliberately not filtered: where this publisher
sets a code citation as a link immediately followed by an italic "et seq."
with no separating character, tag strip joins them ("O.C.G.A. § 50-13-1et
seq.", and two occurrences of "31-8-100et seq."). This is the link-boundary
class CLAUDE.md records for Nebraska, Ohio and North Dakota, inverted — the
publisher's markup has no space there, so the run-together is faithful and a
space would be our invention. Ten other "et seq." citations in the same
document carry the publisher's own space. No page quotes any of the three.

**Sibling check, per the handoff.** Idaho is not a 2026-08-30 state — its
packet is 2026-09-02 — and all three of its curl-captured hosts
(aging.idaho.gov, healthandwelfare.idaho.gov, oah.idaho.gov) answer 200 with
content today; its one agent-fetched source is a legislature.idaho.gov PDF,
not retested here. Kansas and Maryland are 2026-08-30, and neither is ready
to backfill:

- **Kansas — two blockers, one of them movement.** `www.ksrevisor.org`
  (source 1, K.S.A. 39-936) now 301-redirects to `ksrevisor.gov`; the
  redirect target serves the statute, but the publisher's domain has moved
  and that is a source-movement finding for an owner session, not something
  a recipe should paper over by following the redirect silently.
  `www.ombudsman.ks.gov` (source 3) returns 403 to *every* curl variant
  tried — no UA, the pinned browser UA, Chrome/140, curl's default, and
  `--http1.1` — so unlike Georgia this one is a real refusal and needs a
  browser or agent transport. The KAR PDF on sos.ks.gov (10.9 MB) fetches
  fine.
- **Maryland — one blocker, one movement.** `mgaleg.maryland.gov` (source 1)
  still returns only site chrome to curl: fetched and re-checked this pass,
  the 63,847-byte response contains zero occurrences of "19-345" or
  "involuntary", exactly as the 2026-08-30 note said, so the scripted-client
  blocker is unchanged and that source still needs an agent transport.
  Separately, `dsd.maryland.gov` (source 2, COMAR 10.07.09) now
  301-redirects to `regs.maryland.gov`, which serves the regulations —
  again publisher movement to be recorded before a recipe is written.

Both states' redirects were followed and confirmed to serve real content, so
neither is a dead link; both are recorded here as findings rather than
repaired, because a moved publisher is the owner's call through
`rr-state-page`, not a backfill session's.

No page content was touched and no checked date was changed by this entry.
No queue entries opened.

Reviewer: working session, 2026-09-08.

## 2026-09-10 — recipe backfill: michigan (Room & Recourse exception)

Scheduled pass (portfolio-nightly-qc-review). Before this pass, tools/recipes/
held 43 recipes against 51 published state pages (idaho, kansas, maryland,
massachusetts, michigan, minnesota, montana, new-hampshire and south-dakota
had none), so the Room & Recourse exception in the pass's own instructions
applies: this repo's slot was spent writing a capture recipe rather than
running a review lap. This repo has no separate review cursor of its own in
the rotation sense the sibling collections use (see CLAUDE.md); nothing else
here was touched.

**Michigan — recipe written and verified.** Both sources are PDFs published
directly by michigan.gov/lara (a form, LARA-BCHS-ITD-100, and a 2013
guidance memo reproducing the statute); neither touches legislature.mi.gov,
which the repo's CLAUDE.md already documents as unreachable (incomplete
certificate chain to curl, empty body to the session fetch tool) — the
standing packet's own PENDING note says the Legislature's text was never
reached and the department's reproduction in source 2 is what the page
rests on, so this recipe does not change what is or is not captured, only
whether the existing sources can be re-fetched automatically. Both retrieved
by curl with a browser user-agent and extracted with pdftotext -layout,
matching the 2026-08-30 hand capture's own recorded method exactly.
Deliberately no strip-page-numbers filter: source 1's per-page footer
("LARA-BCHS-ITD-100 (07/26/2024)", "Authority: P.A. 368 of 1978 as
amended", "Page N of 7") is the form's own printed text per the standing
packet's capture notes, not a page-number artifact, and stripping it would
silently narrow what the packet holds. No slice on either source; both are
captured whole, as the standing packet already does. All five verification
steps passed: lint clean (digest 2605acca1508), two consecutive captures
byte-identical, zero failures against both states/michigan.md and
site/states/michigan.html. Retained as a rebuild (hash fe4a0985d72a3568) and
promoted. The state's checked date was left untouched — this pass backfilled
the recipe, it did not re-verify or re-date the page, which is the sibling
collections' own distinction between a recipe-backfill pass and a review
pass.

A second recipe was not attempted this pass. Idaho was the next candidate by
the same "oldest hand-captured, most drift-risk" reasoning the sibling
collections use, but its standing packet (2026-09-02) merges six separate
per-section statute pages under one SOURCE number and excerpts a single
853,225-byte PDF chapter as four non-contiguous spans chosen editorially
(cover page, general provisions, one definition subsection, and the Nursing
Facilities sub-area) — materially more complex than a source-per-URL,
whole-or-sliced recipe, and a rushed attempt risks writing a recipe that
enters nightly rotation reading the wrong content. Stopping after one recipe
for cause, per the pass's own instructions. Kansas, Maryland, Minnesota and
Montana are plausible next candidates (single-source-per-URL, no known
browser-only transport, per this repo's own CLAUDE.md transport notes);
Massachusetts and New Hampshire are documented as needing a browser
transport (mass.gov, dhhs.nh.gov) and South Dakota's core sources come from
a JSON API whose extracted "Html" field this repo's capture.py has no
extractor for (only pdftotext-*, html-text, next-data, docx and none are
implemented) — writing one would be a tooling change, which an unattended
pass may not make.

No queue entries opened.

Reviewer: scheduled pass (portfolio-nightly-qc-review), 2026-09-10.

## 2026-09-17 — rotation pass: alabama, alaska, arizona (all confirmed)

Run to close the gap the portfolio QC backstop reported for this collection: the
2026-09-17 nightly pass covered sped-safeguards, gathered work and licensure
mobility and did not reach transfer-safeguards, whose last entry here was
2026-09-10. Recipe backfill was not attempted; the three states still without
recipes already carry their blockers in the portfolio queue (FA-Q-20260917-04
for massachusetts, FA-Q-20260917-03 for south-dakota, which also records the
new-hampshire transport refusal), and re-reporting them would have duplicated
entries opened the same day. The rotation was taken instead, from the cursor at
alabama.

**The alabama drift that prompted this pass was not drift.** The backstop report
recorded twenty-plus quotation failures against the standing packet and read
them as movement since capture. They reproduce exactly when `check-fidelity.py`
is given the main packet alone — forty-six failures, every one of them a
quotation from the CMS transfer and discharge rule plus the
`admincode.legislature.state.al.us` hostname — and they vanish when
`alabama-packet-rule.txt` and `alabama-packet-complaints.txt` are passed with
it. This page depends on two supplements and is the only page in this
rotation that does; the report also dated the baseline to 2026-08-30 where the
standing packet read `ASSEMBLED: 2026-09-16`. Nothing had moved. This is the
false-drift case the reviewer skill warns about, and it cost a page its checked
date for a week.

Captures were taken with `tools/capture.py` from each state's recipe on the host
carrying the pinned poppler 26.07.0. The sandbox shell available to an
unattended session carries poppler 22.02.0 and `capture.py` correctly refuses
PDF extraction under it, so any pass that touches a PDF-sourced packet has to
run on the pinned host — alabama source 1, alaska source 5 and arizona sources 1
and 2 are all PDFs, so all three states in this rotation are affected.

Results. alabama confirmed, hash 6f01a0d2a3b1603e, 2 sources, recipe
8736087ebf91. alaska confirmed, hash 07e3ac276d05bdec, 8 sources, recipe
bd40de4590dd. arizona confirmed, hash dbff48a8feff9d3c, 4 sources, recipe
ac7e57b789e8. All six surfaces — three `states/<slug>.md` and three
`site/states/<slug>.html` — returned zero failures against the fresh captures,
and returned zero again after the checked dates were advanced and the pages
re-derived through `render-state.py` and `sync-checked-dates.py`.

Source headers moved only in their retrieval dates. No URL redirected, no source
stated a new date, and nothing in this rotation looks like replacement rather
than revision: arizona source 1 still reads Supp. 26-1, March 31, 2026 with its
Historical Note recording the October 1, 2019 amendment, and alaska source 5
still reads Revised 2/1/2025. No `superseded` entry is warranted.

One finding worth recording. `retain-packet.py` flagged alabama source 2 as
carrying less text than the previous capture, 5,416 characters down to 4,848.
The difference is markup residue — `div`, `section` and `button` fragments that
leaked into the 2026-09-04 capture of the Filing Complaints page and are now
dropped before extraction — and not a word of published content. It is the
extractor change made under FA-Q-20260904-08, which is closed. The recipe digest
did not move across it, because the digest covers the recipe file and not the
extractor build; DECISIONS.md already treats that class of change as
digest-inert and settled, so this is recorded here rather than raised again.

Cursor advanced from alabama to arkansas. No queue entries opened or bumped.

Reviewer: session pass recovering the 2026-09-17 portfolio QC gap.

## 2026-09-22 — recipe backfill attempted: massachusetts, new-hampshire (Room & Recourse exception, scheduled)

Scheduled pass (portfolio-nightly-qc-review). 51 published state pages
against 49 recipe files (48 states plus texas-moved), so the Room & Recourse
exception applies: this repo's slot was spent on recipe construction rather
than a review lap. States without a recipe: massachusetts, new-hampshire,
south-dakota. Up to two attempted, per the exception's cap.

**Massachusetts — not written.** All three standing-packet sources are on
mass.gov, which returns HTTP 403 to curl (plain and browser user-agent),
reconfirmed today. This matches the repo's own prior finding
(FA-Q-20260917-04, first opened 2026-09-17): the WebFetch session reader also
fails, and the two PDF-derived supplement sources cannot be reliably
extracted through any transport this pass may use unattended. Bumped
FA-Q-20260917-04 rather than repeating the full investigation. No recipe
file was written or retained; states/massachusetts.md untouched.

**New Hampshire — not written.** Sources 1-3 (gc.nh.gov RSA text, curl) and
the three dhhs.nh.gov sources 4-6 (needing chrome transport, per
FA-Q-20260919-02's still-open extraction-adjacency question) tested as
expected. Sources 7-9 — three excerpts of one PDF at nhmmis.nh.gov — were
recorded capturable via curl as of FA-Q-20260919-02 (2026-09-19); today the
same URL returns an Incapsula bot-mitigation challenge page instead of the
PDF, confirmed with and without a persisted cookie jar. This is a new
regression, not the previously-logged span-adjacency problem, and is
recorded separately as FA-Q-20260922-01. A recipe naming fewer sources than
the standing packet would be a different packet wearing the old one's name,
so nothing was written; states/new-hampshire.md untouched.

South Dakota was not attempted this pass (already covered by
FA-Q-20260917-03 and FA-Q-20260919-01, the JSON-API extractor gap).

No published page changed. Review cursor untouched. Queue: bumped
FA-Q-20260917-04 (occurrence 2); opened FA-Q-20260922-01.

Reviewer: scheduled pass (portfolio-nightly-qc-review), 2026-09-22.

## 2026-09-24 — rotation pass: arkansas, california, colorado (all confirmed, scheduled)

Room & Recourse recipe exception checked first, per the nightly routine: 51
state pages, 51 recipe files present with no gaps (verified per-slug, not by
count alone) — every page already has a recipe, so the exception is
permanently satisfied and this collection received normal QC review this
pass.

Cursor read at arkansas; batch was arkansas, california, colorado (next two
alphabetically).

- arkansas: CONFIRMED. Retained (promoted), hash 27b3b461cec13246, 4
  sources. Evidence set included both supplements
  (arkansas-packet-dhs.txt, arkansas-packet-medicaid.txt). Zero fidelity
  failures, md + html. Checked date -> 2026-09-24.
- california: CONFIRMED. Retained (promoted), hash d31e53886792b6d4, 9
  sources. Source 2 (dhcs.ca.gov, OAHA Transfer Discharge and Refusal to
  Readmit Unit) returned an Incapsula bot-mitigation challenge page to
  curl+browser-UA (200, 948 bytes, no `<main>` element) rather than the
  document; a documented alternate transport, the built-in browser, reached
  the real page (rendered `<main>`, matching the standing packet's content)
  and was supplied to capture.py with `--supply 2=<path>`. Source 7 (22 CCR
  72519, govt.westlaw.com) timed out on the first attempt and succeeded on
  an immediate retry — recorded as a transient timeout, not a transport
  block. Both fidelity checks (md + html) passed with 0 failures against
  the resulting 9-source capture. Checked date -> 2026-09-24.
- colorado: CONFIRMED. Unchanged since 2026-09-19 capture (byte-identical),
  hash 5df7e0e75286512c. Zero fidelity failures, md + html. Checked date ->
  2026-09-24.

Source headers moved only in retrieval dates on all three pages; nothing
reads as instrument replacement. No `superseded` entry warranted.

Cursor advanced: arkansas -> connecticut. No queue entries opened or
bumped for this collection.

sync-checked-dates.py: 6 derived dates corrected (table + json, 3 states).
build-status.py: baseline 51/51, full 38/51, es 0/51.

Reviewer: scheduled pass (portfolio-nightly-qc-review), 2026-09-24.

## 2026-09-25 — owner review recorded: idaho, north-dakota, south-dakota

Carrie Schluter reviewed the three pages deepened to full pages on 2026-09-25
and confirmed them for publication. Each page's change-log reviewer line
moved from "Reviewer: Carrie Schluter (review pending for this entry)." to
"Reviewer: Carrie Schluter, reviewed 2026-09-25." in the working markdown,
re-rendered through render-state.py. No page content, quotation, docket row,
source map, packet, or checked date was altered. check-all.py afterward: 102
pages across 52 states, no unexplained failures. build-status.py: baseline
51/51, full 44/51. Sitemap lastmod refreshed by the predeploy gate.

Reviewer: owner, attended session, 2026-09-25.

## 2026-09-25 — dead-link repair: nevada, virginia, utah (attended, owner-named)

Three pages were reported with dead official-source links (404 to a cloud
crawler and to curl on the Mac). Named pages, not a rotation pass; the cursor
was not read or advanced.

Root cause for nevada and virginia was ours, not the publishers':
tools/render-state.py's markdown-link pattern ends a URL at its first ')', so
a source address containing parentheses published truncated
('...Brochure(2', '...(Nursing%20Facilities') and 404'd. The markdown held the
correct addresses throughout. Renderer not changed in this pass (it would
re-render california, whose five westlaw.com links carry the same defect);
flagged for the owner.

- virginia: CONFIRMED. All four sources recaptured through the recipe
  (c974353f8613); retained and promoted, hash 009508ab6c25a644. Source 4 (the
  DMAS Nursing Home Manual chapter behind the dead link) is byte-identical in
  extraction to 2026-09-15 and serves 200 at its unchanged address. Source 1
  lost only the law.lis.virginia.gov site footer (24713 -> 24426 chars), no
  statutory text. Zero failures md + html. Source-map link re-encoded with
  %28/%29; checked date -> 2026-09-25; change-log correction entry added,
  reviewer line pending.
- nevada: source 9 only (the ombudsman discharge brochure). Besides the
  truncation, ADSD moved the file: the old address 301s to
  /siteassets/content/programs/seniors/ltcombudsman/LTC_Discharges_Brochure_2.pdf.
  Captured there through a new supplement recipe
  (tools/recipes/nevada-moved.json, 121c322ec6d0) into
  tools/packets/nevada-packet-moved.txt, following the texas-moved precedent.
  Text unchanged; tripwire run: the page checked against sources 1-8 alone
  fails 12 spans (5 quotes, 3 phones, 4 addresses), and with the supplement
  added passes at zero. Source map relinked; checked date unchanged (the main
  packet was not re-fetched); change-log correction entry added, reviewer
  line pending. The main recipe remains an unpromoted draft.
- utah: NO CHANGE. Not dead. adminrules.utah.gov's rule addresses 404 with
  an empty body only to clients that do not send `Accept: text/html`; with a
  browser's Accept header they return 200 with the application shell, which
  loads the rule from the public API (reachable; not rendered in a browser in
  this pass). The rule-metadata API's own `linkToRule` field gives exactly the
  addresses the page links. The three version witnesses still carry the
  pinned GUIDs, so no rule was amended. Recorded 2026-09-04 in the page's own
  change log as a false dead-link report; this is the same false positive.

California, same session: the renderer fix (tools/render-state.py accepts one
level of parentheses in an address) repairs the five govt.westlaw.com links
that had the same fault; the page was re-rendered and carries its own dated
correction entry. No source was re-captured.

Reviewer: attended session, 2026-09-25; the three correction entries were
reviewed by Carrie Schluter on 2026-09-25.

## 2026-09-26 — rotation pass: connecticut, delaware, district-of-columbia (all confirmed)

Cursor was at connecticut. Took connecticut, delaware, district-of-columbia
(all have recipes, no supplements).

**Connecticut — confirmed.** Recipe capture (digest 5f9a18903066), 4 sources.
Zero failures on both pages. Retained — unchanged since 2026-09-17.txt (hash
71b82a37828a13ea). Promoted. Checked date -> 2026-09-26.

**Delaware — confirmed.** Recipe capture (digest b4683a863dc0), 3 sources.
Zero failures on both pages. Retained — unchanged since 2026-09-04.txt (hash
e1fa5277c73f0d37). Promoted. Checked date -> 2026-09-26.

**District of Columbia — confirmed.** Recipe capture (digest f6b61c9f4ef7),
12 sources. Zero failures on both pages. Retained (hash 1420837cda707789),
no size or header movement flagged. Promoted. Checked date -> 2026-09-26.

Cursor advanced to federal.

No queue entries opened. build-status.py: baseline 51/51, full 44/51 (the
existing backfill gap, unaffected by this pass). check-all.py: 102 pages
across 52 states, no unexplained failures. site/predeploy-check.sh: passed
after a stale-state-picker self-heal (index.html and states/index.html
regenerated). check-live.py: 5 pages sampled, nothing loaded from any other
host.

Reviewer: scheduled pass (portfolio-nightly-qc-review), 2026-09-26. No human
review is claimed for this entry.

## 2026-09-27 — rotation pass: federal, florida, georgia (all confirmed)

Cursor was at federal. Took federal, florida, georgia, wrapping the "federal"
slot into the alphabetical rotation between district-of-columbia and florida.
None have supplements except federal (federal-packet-scope.txt).

**Federal — confirmed.** No `tools/recipes/federal.json` exists, so both the
main packet (eCFR 42 CFR 483.15, eCFR 42 CFR 431 subpart E, CMS SOM Appendix PP
tags F622-F628) and the scope supplement (eCFR 42 CFR 483.1) were re-fetched by
hand, matching the standing capture notes' transport: eCFR versioner API
(title-42 XML, pinned to 2026-08-13, confirmed via
`/api/versioner/v1/titles.json` as the title's current `latest_issue_date`),
tag-stripped mechanically; CMS PDF re-fetched from the same URL, ModDate
unchanged (2025-07-30 EDT) and Rev. 232 line unchanged, confirmed identical
over tags F622-F628 by pdftotext -layout. Zero failures, both packets, on
federal.md and site/federal.html. Retained (main hash 73fffc9a957fc670, scope
hash 70f941c5432eb1c8) — first retention entries for this slug; no
`tools/packets/history/federal/` existed before this pass. Promoted both.
Checked date -> 2026-09-27.

**Florida — confirmed.** Recipe capture (digest 63c0a1b05d45), 6 sources.
Zero failures on both pages. Retained (hash 32478d63382b6a76). Promoted.
Checked date -> 2026-09-27.

**Georgia — confirmed.** Recipe capture (digest 45c47b529b1d), 4 sources.
Zero failures on both pages. Retained (hash f06919da727cc738). Promoted.
Source 3 (the department's HFRD Laws & Regulations page) lost 54 characters
against the 2026-09-14 capture: one list item, "Drug Abuse Treatment and
Education Programs, Chapter 111-8-19," was removed from the department's own
regulation list. Unrelated to the contact/appeal-routing text this page
quotes from that source; nothing the page states traces to the removed line.
Confirmed rather than drift.

Cursor advanced to hawaii.

No queue entries opened. build-status.py: baseline 51/51, full 47/51.
check-all.py: 102 pages across 52 states, no unexplained failures.
site/predeploy-check.sh: three pre-existing FAILs unrelated to this pass —
montana, vermont and delaware still carry an unresolved review-pending status
(not touched by this pass); the state picker and sitemap generators reported
stale output and were re-run (see below). check-live.py: pending, see report.

The state picker (site/index.html, site/states/index.html) was regenerated by
this pass's own date sync and is included in this pass's commit. The sitemap
(site/sitemap.xml) additionally carried a stale lastmod for montana and
vermont — dated 2026-09-25 where their own last commit is 2026-09-26 — left
over from a prior pass that did not re-run the generator after committing;
that is not this pass's change and is committed separately, after this pass's
own content, so the two are not attributed to the same cause. Reported rather
than silently absorbed.

Reviewer: scheduled pass (portfolio-nightly-qc-review), 2026-09-27. No human
review is claimed for this entry.

## 2026-09-27 — owner review recorded: alaska, delaware, district-of-columbia, montana, vermont, wyoming

Carrie Schluter reviewed the six pages deepened to full pages on 2026-09-26
(delaware, montana, vermont) and 2026-09-27 (alaska, district-of-columbia,
wyoming) and confirmed them for publication. Each page's change-log reviewer
line moved from "Reviewer: Carrie Schluter (review pending for this entry)."
to "Reviewer: Carrie Schluter, reviewed 2026-09-27." in the working markdown,
re-rendered through render-state.py. No page content, quotation, docket row,
source map, packet, or checked date was altered. Sitemap lastmod refreshed
by generate-sitemap.py.

Reviewer: owner, attended session, 2026-09-27.

## 2026-09-29 — rotation pass: hawaii, idaho, illinois, indiana, iowa (all confirmed)

Cursor was at hawaii. Took hawaii, idaho, illinois, indiana, iowa (all have
recipes, no supplements).

**Hawaii — confirmed.** Recipe capture (digest 637d9ea53696), 5 sources.
Zero failures on both pages. Retained (hash 4871fc306be27ede). Promoted.
Checked date -> 2026-09-29.

**Idaho — confirmed.** Recipe capture (digest e26e6d38077c), 7 sources.
Source 2 (the six Idaho Code sections, fetched as a `urls` list) failed its
first attempt with "curl: (56) Recv failure: Connection reset by peer"; a
second attempt on the same transport succeeded — a transient network
failure, not a source or recipe problem. Zero failures on both pages.
Retained — unchanged since 2026-09-22.txt (hash 5517b2d203cffff0). Promoted.
Checked date -> 2026-09-29.

**Illinois — confirmed.** Recipe capture (digest 28f20d3e7dc5), 3 sources.
Zero failures on both pages. Retained — unchanged since 2026-09-06.txt (hash
4e2390b7ef60d815). Promoted. Checked date -> 2026-09-29.

**Indiana — confirmed.** Recipe capture (digest 00175a9654b0), 5 sources.
Source 4 read 206 chars shorter than the prior capture (whitespace
collapsed; fetch differed too). Zero failures on both pages — recorded as
retained textual movement, not drift. Retained (hash 72d4adf139a271c8).
Promoted. Checked date -> 2026-09-29.

**Iowa — confirmed.** Recipe capture (digest db5675492fce), 3 sources. Zero
failures on both pages. Retained (hash ce5d7559ef7c4671). Promoted. Checked
date -> 2026-09-29.

Cursor advanced to kansas.

No queue entries opened. build-status.py: baseline 51/51, full 50/51 (the
existing Hawaii backfill gap — its operative rule is a scanned PDF with no
text layer, recorded "Not quotable from the sources reviewed" by owner
decision 2026-09-04; unaffected by this pass). check-all.py: 102 pages
across 52 states, no unexplained failures. site/predeploy-check.sh: all
checks passed. check-live.py: 5 pages sampled, nothing loaded from any other
host.

Reviewer: scheduled pass (portfolio-nightly-qc-review), 2026-09-29. No human
review is claimed for this entry.

## 2026-10-01 — nightly review: kansas, kentucky, louisiana (scheduled)

Cursor at kansas. Selected kansas, kentucky, louisiana (next two
alphabetically).

- kansas: RECIPE BACKFILL REQUIRED, not reviewed. tools/recipes/kansas.json
  is a DRAFT recipe (every source note reads "DRAFT — replace before
  promoting"), never verified or promoted — no packet history exists for
  this state. Captured anyway to check current reachability: 2 of 3 sources
  returned content; SOURCE 3 (ombudsman.ks.gov/helpful-resources/
  issues-of-interest/involuntary-discharge) returned HTTP 403, consistent
  with the 2026-09-08 working session's finding that this host refuses every
  curl variant tried (no UA, pinned browser UA, Chrome/140, curl default,
  --http1.1) and needs a browser or agent transport. Fidelity was not run
  against an unverified DRAFT recipe. No page content touched, no checked
  date changed. This is recipe-backfill work (`lm-recipe-backfill`-style),
  out of scope for this review pass; a working session should finish and
  verify the recipe (including a working transport for source 3) before
  kansas re-enters ordinary rotation review.
- kentucky: CONFIRMED. Recipe capture (digest 7e78656624fa), 3 sources, no
  supplements. Zero failures on both pages. Retained (hash
  501579dcf548fa4b), promoted. Retention tool flagged all three sources as
  shorter than the previous capture (18364->18229, 10383->10168,
  6475->5889 chars, whitespace collapsed); fidelity still passed with zero
  failures on the fresh text, recorded as retained textual movement that did
  not move any published fact, not independently re-analyzed. Checked date
  -> 2026-10-01 (md canonical, re-rendered, synced to table and JSON).
- louisiana: UNREACHABLE. Recipe capture, 2 of 3 sources. SOURCE 3
  (adminlaw.la.gov/areas-of-law/health.html) returned HTTP 403 to the
  documented transport (curl with browser user-agent); no alternate
  transport is documented for this source. No capture retained (incomplete
  evidence), checked date untouched. First pass through this skill for
  louisiana (prior packet history is from working-session rebuilds on
  2026-09-04 and 2026-09-15, not an automated review pass). Not queued (one
  unreachable pass).

Cursor advanced: kansas -> maine (past louisiana, the third selected unit).

sync-checked-dates.py: 2 derived dates corrected (table + json, kentucky).
build-status.py: baseline 51/51, full 50/51 (pre-existing Hawaii backfill
gap, unaffected). build-state-picker.py: 51/51 regenerated. check-all.py:
102 pages across 52 states, no unexplained failures. site/predeploy-check.sh:
ALL CHECKS PASSED. check-live.py: 5 pages sampled, nothing loaded from any
other host.

Not actioned this pass: the Field Assembly portfolio footer-credit line
("Built by Reassembly") is not present on this site's pages, and
roomandrecourse.com is not yet on the portfolio CLAUDE.md's "Done" list.
Same gap found this pass in sped-safeguards and licensure mobility; see the
portfolio-level report for the consolidated finding.

Reviewer: scheduled pass (portfolio-nightly-qc-review), 2026-10-01. No human
review is claimed for this entry.

## 2026-10-03 — rotation: maine, maryland, massachusetts

Cursor read as `maine`. Took maine, maryland and massachusetts (the next two,
alphabetically, wrapping not needed).

- maine: NOT REVIEWED — tooling defect, not a source finding. `tools/.venv/bin/python
  tools/capture.py maine` failed both docx sources (`SOURCE 1 failed: No module
  named 'docx'`, `SOURCE 2 failed: No module named 'docx'`). The recipe's "docx"
  extractor for sources 1-2 is correct (confirmed by the 2026-09-01 capture notes
  and the 2026-09-24 recipe fix); python-docx is simply not installed in this
  repo's tools/.venv. Confirmed the same gap in licensure mobility's venv and
  confirmed python-docx IS present in sped-safeguards's and gathered work's. No
  capture attempted beyond the failed run, no page content touched, no checked
  date changed. Per FA-D-20260831-09 this pass does not install the missing
  dependency; tooling entry FA-Q-20261003-01 opened in field-assembly-standard
  (slug capture-py, kind tooling) naming the fix for a working session.
- maryland: CONFIRMED. Recipe capture (digest 094cd75387b1), 6 sources, no
  supplements. Zero failures on both pages. Retained (hash 9dc8dd474e6f7a55),
  promoted — the retained hash differs from the 2026-09-13 rebuild because the
  fresh #StatuteText scope still carries the Previous/Next pager text the
  2026-09-13 capture's notes already describe as a superset of the quoted text;
  no quoted fact moved. Header fields (statute and regulation administrative
  history dates) unchanged — only the retrieval date differs — so this is
  revision-class, not a replacement signal. Checked date -> 2026-10-03 (md
  canonical, re-rendered, synced to table and JSON).
- massachusetts: CONFIRMED. Recipe capture (digest f2c8a6194960), 3 sources,
  checked with supplements tools/packets/massachusetts-packet-bedhold.txt and
  tools/packets/massachusetts-packet-regs.txt. Captured 35 seconds after the
  maryland capture, respecting mass.gov's documented burst-403 window. Zero
  failures on both pages. Retained (hash 196acf359f155271), promoted. Source
  dates (LTC-013 Rev. 01/01; no stated date on sources 2-3) unchanged — only the
  retrieval date differs, revision-class, not replacement. Checked date ->
  2026-10-03 (md canonical, re-rendered, synced to table and JSON).

Cursor advanced: maine -> michigan (past massachusetts, the third selected
unit).

sync-checked-dates.py: 4 derived dates corrected (table + json, maryland and
massachusetts). build-status.py: baseline 51/51, full 50/51 (pre-existing
Hawaii backfill gap, unaffected). site/predeploy-check.sh: first run FAILed on
a stale state picker (regenerated by the gate itself, the designed
one-failure-then-pass shape for check 11); second run ALL CHECKS PASSED.
check-live.py: 5 pages sampled, nothing loaded from any other host.

Correction to this entry (same pass, caught before closing the portfolio
report): the line below was carried forward from the 2026-10-01 entry without
re-checking it, and it is wrong. The predeploy gate (`ok footer credit on all
59 pages`) and a direct grep of site/states/maryland.html and site/federal.html
both confirm the "Built by Reassembly" line is present, and roomandrecourse.com
is in fact on the portfolio CLAUDE.md's "Done" list (dated 2026-10-01). Struck
through rather than deleted, so the mistake is visible rather than silently
corrected: ~~Not actioned this pass: the portfolio footer-credit line ("Built
by Reassembly") is still absent from this site and roomandrecourse.com is
still not on the portfolio CLAUDE.md's "Done" list — same gap recorded
2026-10-01; see the portfolio-level report.~~

Reviewer: scheduled pass (portfolio-nightly-qc-review), 2026-10-03. No human
review is claimed for this entry.

2026-10-04 — nightly review (portfolio-nightly-qc-review). Cursor was
`michigan`; batch michigan, minnesota, mississippi. Recipe-exception check run
first: 55 recipes against 52 state pages, so every page already has one;
reviewed normally.

- michigan: CONFIRMED. Recipe 508f3660fd67, 4 sources, 0 failures md + html.
  Retained unchanged since 2026-09-13 (hash bb9c7d582cde5789), promoted.
  Checked date -> 2026-10-04.
- minnesota: CONFIRMED. Recipe 58989314ea0a, 6 sources, 0 failures md + html.
  Source 3 (mn.gov/ooltc/, behind Radware/ShieldSquare bot management per the
  recipe's own notes) returned capture.py exit 3 on plain curl; fetched
  through the Claude Browser pane as the recipe notes prescribe (no
  interstitial), saved, and supplied with `--supply 3=`. Retained a changed
  body (hash f44aadc6e1181510), promoted; no source-header movement. Checked
  date -> 2026-10-04.
- mississippi: CONFIRMED. Recipe ca85686f9a9a, 7 sources, 0 failures md +
  html. Retained unchanged since 2026-09-21-b (hash 67519e8b2595adc4),
  promoted. Checked date -> 2026-10-04.

Cursor advanced michigan -> missouri (past mississippi, the third selected
unit).

sync-checked-dates.py: 6 derived dates corrected (table + json, michigan,
minnesota, mississippi). build-status.py: baseline 51/51, full 50/51
(pre-existing Hawaii backfill gap, unaffected). check-all.py: 102 pages / 52
states, no unexplained failures. retain-packet.py --verify: 0 failures across
102 entries. generate-sitemap.py: 57 URLs (texas excluded, pre-existing
recorded drift, unaffected by this pass). check-live.py: 5 pages sampled,
nothing loaded from any other host. No deploy.

Reviewer: scheduled pass (portfolio-nightly-qc-review), 2026-10-04. No human
review is claimed for this entry.

2026-10-06 — nightly review (portfolio-nightly-qc-review). Cursor was
`missouri`; batch missouri, montana, nebraska, nevada, new-hampshire.
Recipe-exception check run first: 55 recipes against 52 state pages, so
every page already has one; reviewed normally.

- missouri: CONFIRMED. Recipe 9d0acc95d4b4, 3 sources, 0 failures md + html.
  Retained (hash 2b6f8901aad9ddaa; source 2 somewhat shorter, whitespace-
  collapsed), promoted. Checked date -> 2026-10-06.
- montana: CONFIRMED. Recipe a5a560fac077, 6 sources, 0 failures md + html.
  Sources 2-4 and 6 (rules.mt.gov, chrome transport per the recipe) fetched
  through the Claude Browser pane with get_page_text, trimmed of the site's
  global footer per the recipe notes, and supplied with `--supply`. Source 6
  (37.40.338, Bed Hold Payments) is newly added to the recipe since the
  standing packet was last retained (the baseline page had recorded this
  provision as pending); retain-packet.py reported it as a new source header
  rather than a replaced one. Retained (hash e0d210dc7d0234ad), promoted.
  Checked date -> 2026-10-06.
- nebraska: CONFIRMED. Recipe 27b925a0693b, 10 sources, 0 failures md + html.
  retain-packet.py reported five "new" source headers relative to the prior
  retained capture (NAC and NAC chapters already covered under different
  packet slots) — net additions, not replacements; nothing removed or
  retitled. Retained (hash ec919800fe41653b), promoted. Checked date ->
  2026-10-06.
- nevada: DRIFT. 2 failures, identical on md and html: `QUOTE not in packet:
  'patients welfare'` and `QUOTE not in packet: 'The facility can no longer
  provide for the needs of the patient and the transfer'`. Source: NAC
  449.74429(1)(a), leg.state.nv.us/nac/NAC-449.html, recipe 1a04d9e0d0e9. The
  page's 2026-09-01 change-log finding (3)
  specifically preserved the regulation's own missing apostrophe in
  "patients welfare" as a deliberate verbatim transcription; the fresh
  capture now reads "patient's welfare" WITH an apostrophe, and the rest of
  the subsection is byte-identical — the Legislative Counsel Bureau appears
  to have corrected its own typo. Main capture retained without promotion
  (hash 6ebc1ab6b6c8abcf); the `moved` supplement (the LTC discharges
  brochure, tools/packets/nevada-packet-moved.txt) was unaffected and
  re-confirmed separately (hash 9588b06441731293), promoted. Checked date
  NOT advanced. Queue FA-Q-20261006-02 opened (drift) for the owner to
  decide whether to update the two quoted spans and retract the 2026-09-01
  finding.
- new-hampshire: CONFIRMED. Recipe 55e50782350a, 9 sources, 0 failures md +
  html. Sources 4-6 (www.dhhs.nh.gov, chrome transport, 403s curl per
  CLAUDE.md) fetched through the Claude Browser pane with
  `document.querySelector('main').innerText` exactly as the recipe notes
  specify (menu labels and the trailing "Escape Site" link left in,
  unedited), and supplied with `--supply`. Retained unchanged since
  2026-09-22 (hash 82bcd4a036e9c300), promoted. Checked date -> 2026-10-06.

Cursor advanced missouri -> new-jersey (past new-hampshire, the fifth
selected unit; nevada's drift does not hold the cursor back).

sync-checked-dates.py: 8 derived dates corrected (table + json; missouri,
montana, nebraska, new-hampshire — nevada correctly excluded). build-
state-picker.py: 51/51 published. build-status.py: baseline 51/51, full
50/51 (nevada's new drift). check-all.py: 102 pages / 52 states, no
unexplained failures. retain-packet.py --verify: 0 failures across 108
manifest entries. generate-sitemap.py: 56 URLs (nevada and texas excluded,
both recorded drift). check-live.py: 5 pages sampled, nothing loaded from
any other host. No deploy.

Reviewer: scheduled pass (portfolio-nightly-qc-review), 2026-10-06. No human
review is claimed for this entry.

## 2026-10-06 — nevada corrected from drift handoff FA-Q-20261006-02 (attended)

The "apostrophe appeared in NAC 449.74429" drift was a capture error, not a
change by the Legislative Counsel Bureau: leg.state.nv.us serves NAC/NRS as
Windows-1252 with no charset (possessive apostrophe = byte 0x92). The
2026-09-01 hand capture dropped it, so the page's finding (3) recorded a typo
that was never in the rule; the recipe's UTF-8 decode turned it into U+FFFD.
Fixes: tools/capture.py gained an opt-in `encoding: "cp1252"` source key
(digest-stable unset, lint rules, self-test); nevada.json sources 1-4 set to
it, and all nine sources sliced to the sections the page quotes (the recipe
was an unsliced auto-draft; source 8 ends before the rotating State
Animal/Bird sidebar widget that made consecutive captures differ). Two
consecutive recipe captures byte-identical (recipe dc167f8f2e6b). Page:
section-01 and docket quotations now "patient's welfare" as the source
prints it; finding (3) retracted in a new 2026-10-06 change-log entry (the
Medicaid manual's own omission stands). 0 failures md + html against the new
capture plus the moved supplement. Retained --result rebuild (hash
f1ddda5550295eca) and promoted; checked date 2026-10-06; check-all 102 pages
clean; capture.py --self-test clean. Reviewer line on the new entry is the
placeholder, so the predeploy gate holds nevada until Carrie reviews. No
deploy.

## 2026-10-06 — kansas recipe backfill (attended, from the 2026-10-01 handoff item 3)

tools/recipes/kansas.json was a draft (every note "DRAFT — replace before
promoting"; no packet history; skipped by every nightly since 2026-09-08).
Finished and verified: source 1 repointed to ksrevisor.gov after the owner
chose to follow the move and record it (www.ksrevisor.org answers 301 to the
same path, observed 2026-10-06), sliced from the statute's own heading;
source 2 (KAR 2022 Book 2, 10.9 MB, pdftotext -layout) sliced on regulation
headings 28-39-145 through the 28-39-150 heading, where the hand capture's
anchors were mid-sentence line cuts; source 3 (ombudsman.ks.gov, HTTP 403 to
every curl variant, still) set to transport chrome / extractor none, supplied
from the built-in browser pane's document.body.innerText, unedited. Lint clean
(digest 405261adf039); two consecutive captures byte-identical (source 3
supplied identically); 0 failures md + html against the new capture plus the
KanCare supplement. Source 3's body wording matches the 2026-08-30 capture
line for line (only the old page-title line differs: the session fetch tool
added it, innerText does not). Retained --result rebuild (hash
7906ea4dc3be37f7), promoted; checked date 2026-10-06; page edits limited to
the source-movement link and retrieval dates plus a dated change-log entry
(reviewer placeholder, so the gate holds kansas until review). check-all: 102
pages clean. Kansas re-enters ordinary rotation review, with the standing note
that source 3 needs the browser pane each time. No deploy.

## 2026-10-08 — Nightly review: New Jersey confirmed; New Mexico and New York tooling-blocked

Cursor stood at new-jersey; selected new-jersey, new-mexico, new-york (next two
alphabetically). Cursor advanced to north-carolina regardless of result.

**New Jersey — confirmed.** Fresh capture of both sources; zero fidelity
failures, markdown and HTML. Retained changed body (source 2: 9570 -> 9500
chars, whitespace collapsed; header title/URL/date unchanged, no replacement
signal). Hash 9df67e0896a52397, promoted. Checked date advanced to Oct 8,
2026 (markdown, re-rendered, synced).

**New Mexico — not reviewed, tooling-blocked.** Fresh capture of both sources
(8.370.16 and 8.312.2 NMAC, www.srca.nm.gov) decoded clean on fetch but
fidelity reported 6 QUOTE-not-in-packet failures, markdown and HTML, each
landing where the document's Word-exported tab-alignment spans sit beside
quoted text. Traced to capture.py's fetch_curl decoding every curl response
as UTF-8 with errors='replace' unless the source sets the opt-in "encoding"
field (added for FA-Q-20261006-02, the Nevada 0x92 case) — these sources
serve undeclared Windows-1252 bytes (0xA0 inside mso-tab-count spans), so
every run of them became U+FFFD. Confirmed deterministic (two consecutive
captures byte-identical) and confirmed against the raw bytes directly (curl +
hexdump: 0xA0 x10 before "Voluntary removal:" in 08.370.0016.html). This is a
capture-side artifact, not source drift: not retained, standing packet and
checked date untouched. Tooling entry opened: FA-Q-20261008-02 (recipe needs
"encoding": "cp1252" on both sources; also notes gathered-work and
licensure-mobility lack the opt-in mechanism entirely).

**New York — not reviewed, tooling-blocked.** Capture failed outright:
"SOURCE 6 failed: No module named 'docx'" — tools/.venv has no python-docx
installed, a known open gap (FA-Q-20260924-04, opened 2026-09-24, already
naming new-york.json among the affected recipes). Bumped that entry
(occurrence 2) rather than opening a duplicate; not retained, standing packet
and checked date untouched.

sync-checked-dates.py corrected 2 derived dates (table + JSON, new-jersey
only). build-status.py re-run. No drift queue entries — the two blocked
pages are tooling findings, not source movement.

## 2026-10-08 — Texas: main packet rebuilt (attended), drift cleared

Owner-requested rebuild through `rr-state-page`, not a rotation pass; the
cursor is unchanged. Clears the 2026-09-05 drift entry in
`tools/packets/history/texas/manifest.jsonl`.

**Texas — rebuild.** All five sources of `tools/recipes/texas.json` captured in
one pass (recipe 1b5ccae65f20), two runs byte-identical. Sources 2-3
(fhb.hhs.texas.gov, ltco.texas.gov) by curl from the host. Source 1
(PL 2022-25): hhs.texas.gov still returns 403 to host curl (browser UA,
HTTP/2 and --http1.1). Carrie approved the browser download in chat on
2026-10-08 under FA-D-20260922-01; an attended session saved the PDF and it
was supplied with `--supply-file` / `--supply-sha256`
52226df72a4ae311e6551180c9f3bc3a646e7d12c4c1b2ce2ffec8b67ea973b5 (computed
reader-side in the browser, matched by `shasum -a 256` over the saved file;
`%PDF-`/`%%EOF` present). Source 1 is now marked `"attended": true`. Sources
4-5 (TAC portal records 203098, 203099): outerHTML supplied from the built-in
browser, each checked against a browser-side SHA-256 (in recipe notes).

Sources 2-5 match the 2026-09-05 capture exactly; source 1 differs only by
the running page headers the recipe's filters strip (11663 -> 11404 chars).
Fidelity 0 failures, markdown and HTML. Retained `--result rebuild`, hash
491e9860ceac2ad3, promoted. Page edits: retrieval dates, source map (two TAC
records listed separately; "first and third rows" corrected to "second and
third rows"), checked date 2026-10-08, new 2026-10-08 change-log entry.
Reviewer line reads "review pending before publication": Carrie has not yet
reviewed this entry, so the gate's review-pending check fails for texas until
she does. Still capture-pending: rule texts of 26 TAC 554.502 and 554.503.
No push, no deploy.

## 2026-10-10 — nightly review: north-carolina, north-dakota, ohio

**North Carolina — confirmed.** Fresh capture of all 6 sources; zero
fidelity failures, markdown and HTML. Retained textual movement confined to
NCDHHS/Medicaid navigation chrome (accessibility-issue link, proposed-policy
list and accordion items appearing/disappearing between captures); all
source dates (statute PDF, form revision, clinical-policy amendment dates)
unchanged, no instrument replacement. Hash 620a0195f9939203, promoted.
Checked date advanced to 2026-10-10.

**North Dakota — RECIPE BACKFILL REQUIRED (not reviewed).** Capture failed:
source 5's slice `to` anchor ("...rvice Area (serves entire state) *****
SEND-TO-ME") no longer matches the Care Choice ombudsman directory listing.
Diagnostic re-fetch (read-only) confirms the source itself is reachable
(HTTP 200) and substantively unchanged — the listing widget's own UI copy
changed ("Service Area" -> "Provider Service Area"; the old literal
"SEND-TO-ME" control label was replaced by descriptive SMS-prompt text) —
so this is a recipe needing an anchor update, not a source outage or an
instrument replacement. Per the no-unattended-tool-fix rule, the recipe was
left unmodified, the page was left unreviewed (no retention, no checked-date
change), and tooling entry **FA-Q-20261010-01**
(queue/open/FA-Q-20261010-01-rr-north-dakota-recipe-tooling.md) was opened
in field-assembly-standard naming the fix for an attended session.

**Ohio — confirmed.** Fresh capture of all 7 sources; zero fidelity
failures, markdown and HTML. Source 7 (aging.ohio.gov ombudsman page)
shrank from 14,606 to 6,807 chars, which `retain-packet.py` flagged by
name; diffed by hand before promoting — the drop is entirely CMS template
chrome (Ohio Design component comments, Thymeleaf footer fragments) that
the live page no longer renders into the extracted text; the substantive
content (ombudsman contact, "Related Laws & Forms") is intact in the new
capture and fidelity confirms it. Hash 07d349124dea9dcd, promoted. Checked
date advanced to 2026-10-10.

sync-checked-dates.py corrected 4 derived dates (table + JSON for the two
confirmed pages). build-status.py, check-all.py and build-state-picker.py
re-run (51/51 baseline, 50/51 full — the North Dakota gap predates this
pass and is unrelated to tonight's finding; no unexplained check-all
failures). Review cursor advanced to oklahoma. One queue entry opened
(FA-Q-20261010-01, tooling).

## 2026-10-11 — nightly review: oklahoma, oregon, pennsylvania

**Oklahoma — confirmed.** Fresh capture of all 4 sources; zero fidelity
failures, markdown and HTML. Source headers unchanged byte-for-byte apart
from retrieval date — no instrument movement or re-dating. Hash
2cc6278266a6cc37, promoted. Checked date advanced to 2026-10-11.

**Oregon — confirmed.** Fresh capture of all 7 sources; zero fidelity
failures, markdown and HTML. `retain-packet.py` flagged source headers as
changed; on inspection this was two sources (6 and 7 — OAR 411-088-0050/0060
Right to Return from Hospital, and APD Form 0509) present in the recipe and
already quoted on the live page but absent from the last packet actually
promoted through retention (2026-09-04, 5 sources) — a recipe-widening gap
in the retention record, not a replaced or re-dated document; sources 1-5
are byte-identical to the prior retained packet apart from retrieval date.
Hash 7a35ffedc2d76123, promoted. Checked date advanced to 2026-10-11.

**Pennsylvania — confirmed.** Fresh capture of all 6 sources; zero fidelity
failures, markdown and HTML. Source headers unchanged byte-for-byte apart
from retrieval date — no instrument movement or re-dating. Hash
6d118788b6e8aad2, promoted. Checked date advanced to 2026-10-11.

sync-checked-dates.py corrected 6 derived dates (table + JSON for the three
confirmed pages). build-status.py re-run (51/51 baseline, 50/51 full —
unchanged). Review cursor advanced to rhode-island. No queue entries opened.

## 2026-10-13 — nightly review: rhode-island, south-carolina, south-dakota (scheduled)

**Rhode Island — unreachable.** Fresh capture of sources 1-5 clean; sources
6, 7 and 8 (DHS-200NF 30-day notice PDF at eohhs.ri.gov/media/45546, the
EOHHS Appeals Office page, and the Ombudsman Program page at oha.ri.gov)
each returned HTTP 403 to curl with a browser user-agent — the only
transport the recipe documents, and confirmed genuine by a second curl with
a current browser UA string, same result. No alternate transport for either
host is recorded in CLAUDE.md. Both sources 6-8's own recipe entries carry
"DRAFT — replace before promoting" in their notes, so this recipe was never
fully finished. The fidelity checker was run against the partial capture
only to confirm scope — 57 failures, nearly all of this page's quoted
notice/appeal/ombudsman content, which traces entirely to the three
unreachable sources, not to any change in sources 1-5. Not recorded as
drift: an incomplete evidence set reporting failures is not evidence that
anything published moved. Nothing retained, page and checked date
untouched. First unreachable occurrence for this page — log material, not
a repeated-unreachable queue entry. A working session should finish this
recipe (sources 6-8 need a documented transport, most likely the session
browser tool per the chrome-transport pattern used elsewhere in this repo)
before the next attempt.

**South Carolina — confirmed.** Fresh capture of all 3 sources, curl. Zero
fidelity failures, markdown and HTML. Source 2 ran shorter than the prior
capture (3816 -> 3794 chars); diffed by hand — a site-navigation list
reordered and one link label's capitalization changed ("Guardian Ad Litem"
-> "Guardian ad Litem"), no instrument moved and nothing quoted by the page
is affected. Hash f3cd8091d49c9ed7, promoted. Checked date advanced to
2026-10-13.

**South Dakota — confirmed.** Source 4 (Ombudsman Program, dhs.sd.gov) is
the recipe's documented chrome-transport case — a client-rendered page
whose content endpoint 404s without a tenant header a recipe cannot send.
Fetched via the session browser (`document.querySelector('main').innerText`,
transferred through a JSON.stringify/double-decode round trip to avoid
transcription drift) and supplied; sources 1-3, 5 and 6 captured by curl
per the recipe. Zero fidelity failures, markdown and HTML. Source 4's
digest differed from the recipe notes' recorded 627f20aa9ca8...; diffed
against the standing packet and the difference is three inserted blank
lines between list sections, no wording changed — extraction-only
movement, not a content change. Hash 2dcd856fa6537c0a, promoted. Checked
date advanced to 2026-10-13.

sync-checked-dates.py corrected 4 derived dates (table + JSON for the two
confirmed pages). build-status.py (51/51 baseline, 50/51 full — unchanged;
the North Dakota gap predates this pass). check-all.py: 102 pages across 52
states, no unexplained failures. build-state-picker.py regenerated (51/51).
check-live.py: 5 pages sampled, nothing loaded from any other host. Review
cursor advanced to tennessee. No queue entries opened — nothing here rose
to a human-decided finding.

## 2026-10-15 — scheduled nightly QC (rr-state-review)

Batch from cursor "tennessee": tennessee, texas, utah.

- **Tennessee — confirmed.** Fresh capture of all 4 sources (recipe
  218e67906405), curl. Zero fidelity failures, markdown and HTML. Source 3
  ran shorter than the prior capture (3838 -> 3802 chars), whitespace
  collapsed only; no instrument moved. Hash 3fdc2c18ece4d75e, promoted.
  Checked date advanced to 2026-10-15.
- **Texas — partially confirmed; checked date NOT advanced.** Source 1
  (HHSC Provider Letter PL 2022-25, the PDF hhs.texas.gov still 403s to every
  automated transport) is marked `"attended": true` since the 2026-10-08
  rebuild and needs the owner's own browser download under FA-D-20260922-01;
  this unattended pass cannot supply it. Sources 2-3 (fhb.hhs.texas.gov,
  ltco.texas.gov) recaptured by curl; sources 4-5 (Secretary of State TAC
  portal, records 203098 and 203099) recaptured live via the session browser
  — `document.documentElement.outerHTML`, same method the standing recipe's
  notes record for this transport — and verified on-page against the
  expected Rule §554.502/§554.503 titles and the unchanged Chapter Review
  Date (03/11/2024) before being supplied. Checked
  `states/texas.md`/`site/states/texas.html` against the fresh 4-source
  capture plus the standing main packet (to cover source 1's unrefreshed
  content): 0 failures, markdown and HTML — nothing that could be
  mechanically reverified has drifted. Not retained/promoted as a new
  standing packet (promoting a 4-of-5 capture would truncate the standing
  evidence record of source 1) and the checked date is left at 2026-10-08.
  Not queued: this is the same documented attended-only limitation recorded
  at the last rebuild, not a new finding.
- **Utah — confirmed.** Fresh capture of all 12 sources (recipe
  440aa0a4fc67), curl. Zero fidelity failures, markdown and HTML. Unchanged
  since the 2026-09-24 capture (hash 446727cfb0be34c9), promoted. Checked
  date advanced to 2026-10-15.

sync-checked-dates.py corrected 4 derived dates (table + JSON for tennessee
and utah). build-status.py: 51/51 baseline, 50/51 full (North Dakota gap
predates this pass), unchanged. check-all.py: 102 pages across 52 states, no
unexplained failures. build-state-picker.py regenerated (51/51).
check-live.py: 5 pages sampled, nothing loaded from any other host. Review
cursor advanced to vermont. No queue entries opened.

## 2026-10-17 — scheduled nightly QC (rr-state-review)

Batch from cursor "vermont": vermont, virginia, washington. The Room &
Recourse recipe exception (compare state-page count against recipe count
before reviewing this collection) does not apply this pass: 51 of 51 real
state pages have a matching recipe (55 recipe files on disk, covering a few
extras beyond the 1:1 set), so this is an ordinary QC pass, not recipe
construction.

- **vermont — confirmed, first retention pass.** Fresh capture of all 7
  sources (recipe 97fee5696430), curl. Zero fidelity failures, markdown and
  HTML. No prior retention history existed for this slug; this pass's
  capture (hash 72615a42dc1b26aa) became the baseline, promoted. Checked
  date advanced to 2026-10-17.
- **virginia — confirmed, first retention pass.** Fresh capture of all 4
  sources (recipe c974353f8613), curl. Zero fidelity failures, markdown and
  HTML. No prior retention history existed for this slug; this pass's
  capture (hash b70221763949d906) became the baseline, promoted. Checked
  date advanced to 2026-10-17.
- **washington — confirmed.** Fresh capture of all 8 sources (recipe
  92618e36b910), curl. Zero fidelity failures, markdown and HTML. Unchanged
  since the 2026-09-21-b capture (hash b93df384f0b0a349), promoted. Checked
  date advanced to 2026-10-17.

sync-checked-dates.py corrected 6 derived dates (table + JSON for vermont,
virginia and washington). build-status.py: 51/51 baseline, 50/51 full
(North Dakota gap predates this pass), unchanged. check-all.py: 102 pages
across 52 states, no unexplained failures. build-state-picker.py
regenerated (51/51 published). check-live.py: 5 pages sampled, nothing
loaded from any other host. Review cursor advanced to west-virginia. No
queue entries opened.

Pre-existing, unrelated working-tree changes found at the start of this
pass and left untouched throughout: states/delaware.md, states/idaho.md,
states/illinois.md, states/indiana.md, states/iowa.md, states/kansas.md,
states/kentucky.md, states/louisiana.md, states/maine.md,
states/maryland.md, states/massachusetts.md, states/minnesota.md and
their site/states/ counterparts, plus tools/spn-ledger.json — apparent
leftovers from an uncommitted archive (spn.py) capture pass, the same
pattern found in sped-safeguards and Licensure Mobility this same visit.
None of it was touched or staged by this pass.

## 2026-10-18 — nightly review: west-virginia, wisconsin, wyoming, alabama, alaska

Cursor was at west-virginia. Recipe-exception check (compare state-page
count to recipe count in tools/recipes/): 51 of 51 real state pages have a
matching recipe (55 recipe files on disk: massachusetts, nevada and texas
each carry an extra alternate-source recipe beyond their base). Exception
does not apply; ordinary QC pass.

- **west-virginia — confirmed.** Fresh capture of all 5 sources (recipe
  ab565978ba2b), curl/textutil for the legacy .doc sources. Zero fidelity
  failures, markdown and HTML. Retention flagged a new source header
  (source 5, BMS Provider Manual Chapter 514) relative to the prior
  2026-09-08 retained capture — not a replaced instrument: the prior
  capture only had 4 sources, so this is the recipe having gained a 5th
  source since, not an existing document being superseded. Retained, hash
  965718b0a8fabce8, promoted. Checked date advanced to 2026-10-18.
- **wisconsin — confirmed.** Fresh capture of all 3 sources (recipe
  8cc775743cea), curl. Zero fidelity failures, markdown and HTML.
  Unchanged since 2026-09-18 (hash 64bec19815833bfa), promoted. Checked
  date advanced to 2026-10-18.
- **wyoming — confirmed.** Fresh capture of all 7 sources (recipe
  22f532dbc2fe), curl. Zero fidelity failures, markdown and HTML.
  Unchanged since 2026-09-27 (hash 330bb290b3a43079), promoted. Checked
  date advanced to 2026-10-18.
- **alabama — confirmed.** Fresh capture of 2 sources (recipe
  8736087ebf91), checked with its two supplements
  (alabama-packet-complaints.txt, alabama-packet-rule.txt). Zero fidelity
  failures, markdown and HTML. Unchanged since 2026-09-17 (hash
  6f01a0d2a3b1603e), promoted. Checked date advanced to 2026-10-18.
- **alaska — confirmed.** Fresh capture of all 8 sources (recipe
  bd40de4590dd), curl. Zero fidelity failures, markdown and HTML.
  Unchanged since 2026-09-17 (hash 07e3ac276d05bdec), promoted. Checked
  date advanced to 2026-10-18.

sync-checked-dates.py corrected 10 derived dates (table + JSON for all
five states). build-status.py: 51/51 baseline, 50/51 full (North Dakota
gap predates this pass), unchanged. check-all.py: 102 pages across 52
states, no unexplained failures. build-state-picker.py regenerated
(51/51 published). generate-sitemap.py: 58 URLs, only 404.html omitted.
check-live.py: nothing loaded from any other host. Review cursor
advanced to arizona. No queue entries opened.

Pre-existing, unrelated working-tree changes found at the start of this
pass: none — `git status --short` was empty at the start.

Reviewer: scheduled pass (portfolio-nightly-qc-review), 2026-10-18. No
human review is claimed for this entry.

## 2026-10-20 — rotation pass: arizona, arkansas confirmed; california mostly unreachable

Cursor read at arizona; batch was arizona, arkansas, california (arizona and
the next two alphabetically). Pre-existing, unrelated working-tree changes
found at the start of this pass: minnesota, mississippi, missouri, montana,
nebraska, nevada, new-hampshire, new-jersey, new-mexico, new-york,
north-carolina, north-dakota, ohio (main pages and .md) plus
tools/spn-ledger.json — consistent with a concurrent archive-layer pass;
left untouched, not staged, not reverted.

- **arizona — confirmed.** Fresh capture of all 5 sources (recipe
  4bee96ede9a5), curl. Zero fidelity failures, markdown and HTML. Retained,
  hash 92c792162515c8ed (body moved since the last retained capture;
  fidelity passed clean, not independently investigated further per the
  skill, no header movement reported). Promoted. Checked date advanced to
  2026-10-20.
- **arkansas — confirmed.** Fresh capture of all 4 sources (recipe
  6b3471c34a8f), curl, checked with its two supplements
  (arkansas-packet-dhs.txt, arkansas-packet-medicaid.txt). Zero fidelity
  failures, markdown and HTML. Retained, hash 1f455c065b9109d5 (body moved;
  fidelity passed clean, no header movement reported). Promoted. Checked
  date advanced to 2026-10-20.
- **california — UNREACHABLE (6 of 9 sources).** Recipe capture (recipe
  d54553fc0578) over curl, the recipe's own documented transport. Sources
  5 through 8 (govt.westlaw.com, four CCR sections) and sources 4 and 9
  (leginfo.legislature.ca.gov) all returned HTTP 403; source 2 (dhcs.ca.gov)
  failed differently — the
  recipe's `main` scope selector matched nothing, consistent with the same
  template drift the standing packet's own Source 3 notes already describe
  for a sibling CDA page. Only sources 1 (cdph.ca.gov) and 3 (aging.ca.gov)
  captured cleanly. Diagnosed, not merely logged: a manual `curl --http1.1`
  probe against the first failing westlaw.com URL (same browser
  user-agent, no other change) returned a 301 that resolved to 200 on
  redirect, where the default HTTP/2 request returns 403 — the identical
  signature CLAUDE.md already documents for Arizona's apps.azsos.gov and
  des.az.gov (`http_version: "1.1"` is an existing, opt-in per-source
  capture.py field; no sibling recipe in this repo uses govt.westlaw.com
  or leginfo.legislature.ca.gov, so this is a California-only recipe-
  content gap, not a cross-cutting tooling defect). Per the skill, an
  unattended pass may exercise a method but not redefine one, so the
  recipe was not edited here. No fidelity check run on incomplete evidence;
  nothing retained; checked date untouched. This is the first unreachable
  pass for california since the 2026-09-24 confirmation (all 9 sources
  then), so it does not meet the three-consecutive threshold for an
  unreachable-repeated queue entry — logged here only, with the diagnosis a
  working/recipe-backfill session needs: add `"http_version": "1.1"` to
  sources 4-9 and verify byte-identical re-capture before promoting, and
  separately widen source 2's scope from `main` to `body` (or the specific
  container dhcs.ca.gov's current template uses) following the convention
  already adopted for aging.ca.gov's sibling template. Partial capture
  preserved at tools/packets/review/california-2026-10-20.txt.

sync-checked-dates.py corrected 4 derived dates (table + JSON for arizona
and arkansas). build-status.py: 51/51 baseline, 50/51 full (North Dakota
gap predates this pass, unchanged). check-all.py: 102 pages across 52
states, no unexplained failures. build-state-picker.py regenerated (51/51
published). generate-sitemap.py: 58 URLs, only 404.html omitted.
check-live.py: nothing loaded from any other host. Review cursor advanced
past california to colorado. No queue entries opened.

Reviewer: scheduled pass (portfolio-nightly-qc-review), 2026-10-20. No
human review is claimed for this entry.

## 2026-10-22 — rotation pass: colorado unreachable; connecticut, delaware confirmed (scheduled)

Cursor read at colorado; batch was colorado, connecticut, delaware (next two
alphabetically).

- **colorado** — unreachable. 5 of 6 sources (sources 1-4 and 6, all
  www.sos.state.co.us CCR rule PDFs) failed with HTTP 500. Confirmed as a
  genuine server-side outage, not a transport block: bare curl, curl with a
  full browser header set, and the session browser all returned the same
  500/"Service Unavailable" against the GenerateRulePdf.do endpoint, the
  DisplayRule.do endpoint, and the bare /CCR/ root — the whole Secretary of
  State CCR subsystem, not one URL. Source 5 (cdhs.colorado.gov Long-Term
  Care Ombudsman page) captured cleanly. No fidelity check run on incomplete
  evidence; no capture retained; checked date untouched. First unreachable
  pass on file for colorado since the 2026-09-24 confirmation — not queued
  (one unreachable pass, below the three-strike threshold).
- **connecticut** — confirmed. Recipe capture (digest 5f9a18903066), 4
  sources. Zero failures on both files. Retained — unchanged since
  2026-09-17 (hash 71b82a37828a13ea). Promoted. Checked date updated to
  2026-10-22; page re-rendered.
- **delaware** — confirmed. Recipe capture (digest f5369fe37370), 4
  sources. Zero failures on both files. Retained, hash 62c20d99ad737a38 —
  source 4's header line differs only in its retrieved date (same title,
  same URL, same source date: Revision Table 02/01/2023, Section 4.5 last
  revised 9/1/2016); not an instrument replacement. Promoted. Checked date
  updated to 2026-10-22; page re-rendered.

sync-checked-dates.py corrected 4 derived dates (table + JSON for
connecticut and delaware). build-status.py: 51/51 baseline, 50/51 full
(North Dakota gap predates this pass, unchanged). check-all.py: 102 pages
across 52 states, no unexplained failures. build-state-picker.py
regenerated (51/51 published). generate-sitemap.py: 58 URLs, only 404.html
omitted. check-live.py: nothing loaded from any other host. Review cursor
advanced past delaware to district-of-columbia. No queue entries opened.

Reviewer: scheduled pass (portfolio-nightly-qc-review), 2026-10-22. No
human review is claimed for this entry.

## 2026-10-24 — rotation pass: district-of-columbia, florida, georgia confirmed; hawaii unreachable; federal recipe backfill required (scheduled)

Cursor read at district-of-columbia; batch was district-of-columbia and the
next four alphabetically (federal, florida, georgia, hawaii), widened from
the normal batch of three per this pass's own larger budget.

- **district-of-columbia** — confirmed. Recipe capture (digest f6b61c9f4ef7),
  12 sources, checked against the standing supplement
  (tools/packets/district-of-columbia-packet-bedhold.txt) as well as the
  fresh capture. Zero failures on both files. Retained, hash
  0e38d0c02442e8bb — promoted, no header movement flagged. Checked date
  updated to 2026-10-24; page re-rendered.
- **federal** — RECIPE BACKFILL REQUIRED. No `tools/recipes/federal.json`
  exists. Per the skill's eligibility rule, no recipe was built and no
  source reconnaissance performed this pass; this is backfill work for the
  recipe-backfill workflow. Page and checked date left untouched.
- **florida** — confirmed. Recipe capture (digest 63c0a1b05d45), 6 sources
  (source 3, a legacy `.doc`, converted with `textutil` as the recipe
  records). Zero failures on both files. Retained, hash b195bb529934139b —
  promoted, no header movement flagged. Checked date updated to 2026-10-24;
  page re-rendered.
- **georgia** — confirmed. Recipe capture (digest 45c47b529b1d), 4 sources.
  Zero failures on both files. Retained, hash f7463b7a59cc431c — promoted,
  no header movement flagged. Checked date updated to 2026-10-24; page
  re-rendered.
- **hawaii** — unreachable. 3 of 5 sources captured (sources 1-3); source 4
  (medquest.hawaii.gov grievance-and-appeals page) failed with HTTP 403 and
  source 5 (the same host's hearing-request-form PDF, linked from source 4)
  failed with HTTP 404, both under the recipe's documented curl + browser
  user-agent transport — no alternate transport is documented for either.
  No fidelity check run on incomplete evidence; no capture retained; checked
  date untouched. First unreachable pass on file for hawaii since the
  2026-09-29 confirmation — not queued (one unreachable pass, below the
  three-strike threshold).

sync-checked-dates.py corrected 6 derived dates (table + JSON for
district-of-columbia, florida and georgia). build-status.py: 51/51
baseline, 50/51 full (North Dakota gap predates this pass, unchanged).
check-all.py: 102 pages across 52 states, no unexplained failures.
build-state-picker.py regenerated (51/51 published). generate-sitemap.py:
58 URLs, only 404.html omitted. check-live.py: 5 pages sampled, nothing
loaded from any other host. Review cursor advanced past hawaii to idaho,
per skill step, regardless of hawaii's and federal's results. No queue
entries opened — all three fidelity-checked pages confirmed, and the one
unreachable source and the one recipe-backfill gap are both below the
queue threshold.

Reviewer: scheduled pass (portfolio-nightly-qc-review), 2026-10-24. No
human review is claimed for this entry.

## 2026-10-25 — rotation pass: illinois confirmed; indiana drift; idaho recipe-slice broken (scheduled, portfolio-nightly-qc-review)

Room & Recourse recipe exception checked first, per the nightly routine: 51
state pages, 55 recipe files (every real slug has one, plus four
supplements) — the exception remains permanently satisfied, and this
collection received normal QC review.

Cursor was at idaho. Took idaho, illinois, indiana.

**Idaho — NOT REVIEWED, tooling/source finding.** `tools/capture.py idaho`
aborted before writing any packet: source 3's slice `to`-anchor
("500. (RESERVED) 501. ICF/IID: PARTICIPANT ELIGIBILITY.") found 0 times in
a freshly fetched and extracted copy of the same 190-page PDF
(adminrules.idaho.gov/rules/current/16/160326.pdf) that matched cleanly on
2026-09-22 and 2026-09-29. No evidence was produced for any of the 7
sources, so no fidelity check could run and nothing can be said about
whether the page's quotations still verify. Per the project's own rule, a
slice miss is an error and never a fallback, and rewriting a recipe anchor
is recipe-authoring work this pass does not do. Page and checked date
untouched. Queue: **FA-Q-20261025-04** (drift, handoff rr-state-page).

**Illinois — confirmed.** Recipe capture (digest 28f20d3e7dc5), 3 sources.
Zero fidelity failures, markdown and HTML. Retained — unchanged since
2026-09-06.txt (hash 4e2390b7ef60d815). Promoted. Checked date updated to
2026-10-25 in states/illinois.md; page re-rendered.

**Indiana — DRIFT.** Recipe capture (digest 00175a9654b0), 5 sources. 1
quotation failure, markdown and HTML identical: the Office of the Long Term
Care Ombudsman's contact page no longer publishes "Fax number:
317-972-3285" — the address, both phone numbers and the email address are
unchanged and still verify. Retained without promotion (hash
9f5c3712fd00fc1d). Page content and checked date untouched. First
occurrence (confirmed clean 2026-09-29). Queue: **FA-Q-20261025-05** (drift,
handoff rr-state-page).

sync-checked-dates (2 derived dates, illinois only — indiana's did not move).
build-status (baseline 51/51, full 50/51 — idaho's baseline/full status
unaffected, STATUS.md reflects no change from this pass's non-review of it).
build-state-picker (51/51 published). check-all.py (102 pages across 52
states, no unexplained failures — indiana's live-source drift does not
affect its standing-packet fidelity). generate-sitemap.py (57 URLs;
404.html and the now-open-drift indiana page omitted). check-live.py (5
pages sampled, nothing loaded from any other host). Review cursor advanced
past indiana to iowa, per skill step, regardless of idaho's non-review.
Two queue entries opened this pass (idaho FA-Q-20261025-04, indiana
FA-Q-20261025-05).

Reviewer: scheduled pass (portfolio-nightly-qc-review), 2026-10-25. No
human review is claimed for this entry.

## 2026-10-25 — attended tooling session: north-dakota source 5 recipe (FA-Q-20261010-01)

**North Dakota — REBUILD (recipe re-point, no page change).** Source 5's slice
`to` anchor ended in `***** SEND-TO-ME`, which was never published text: it is
an HTML comment in the Care Choice listing's markup, read into the 2026-09-04
capture before capture.py began dropping comments and hidden nodes (2026-09-05).
The 2026-10-10 pass read the miss as a change in the widget's copy; the raw
HTML shows "Provider Service Area (serves entire state)" unchanged and the
comment gone from the extraction. The anchor was shortened to
`rvice Area (serves entire state)`, so the slice ends where it always did.
Lint clean (digest 568a1c24876d); two captures byte-identical; 0 fidelity
failures on states/north-dakota.md and site/states/north-dakota.html. Retained
as rebuild and promoted (hash 2ec6bff457017b40). The shorter sources are
extraction, read before promoting: source 5 loses the comments `/row` and
`***** GROUPINGS *****`; sources 4 and 6 lose the hidden hhs.nd.gov mega-menu
("Back", "Payment Methods", "Apply for Services" …), none of it quoted.
Checked date untouched (no review claimed). check-all: 104 pages, no
unexplained failures; retain-packet --verify 0 failures.

Reviewer: attended tooling session (Claude), 2026-10-25. No human review is
claimed for this entry.

## 2026-10-25 — attended tooling session: rhode-island recipe finished (FA-Q-20261013-02, FA-Q-20260927-02)

**Rhode Island — REBUILD, with one page correction.** Owner decision
FA-D-20261025-02: the three rules.sos.ri.gov sources (1, 2, 5) are captured
from each regulation's own PDF, the "Download Regulation" file the page links
(risos-apa-production-public.s3.amazonaws.com), read with pdftotext-layout,
because the page hides every section in `<section class="doc-block"
style="display: none;">` until clicked and an html-text capture kept only the
headings (41 of the 50 failures the HTTP/1.1-only capture showed). Source 6
(the DHS-200NF PDF) now reads with pdftotext-layout. Every DRAFT note was
replaced with what was verified. Lint clean (digest 87d81ca11930); two
captures byte-identical; 0 fidelity failures on states/rhode-island.md and
site/states/rhode-island.html. One quotation in section 02 joined the two
Appeals Office form names with the page's file-size widget text ("PDF file,
less than 1 mb megabytes"), our 2026-09-01 capture's artifact, not the
office's words; corrected to the two names as printed, with a dated
change-log entry carrying the review placeholder. Retained as rebuild and
promoted (hash 2920802780ee0216). Checked date 2026-09-23 -> 2026-10-25,
re-rendered, derived dates synced, picker regenerated. check-all: 104 pages,
no unexplained failures; retain-packet --verify 0 failures.

Reviewer: attended tooling session (Claude), 2026-10-25. No human review is
claimed for this entry; the page's change-log entry awaits owner review.

## 2026-10-27 — nightly review: iowa, kansas, kentucky, louisiana, maine (scheduled)

Cursor at iowa. Selected iowa, kansas, kentucky, louisiana, maine (next four
alphabetically; portfolio routine's per-collection budget is 5, wider than
this skill's own suggested 3).

- iowa: CONFIRMED. Recipe capture (digest db5675492fce), 3 sources, no
  supplements. Zero failures on both pages. Retained (hash 2cc60151dcb9c65d),
  promoted. Retention tool flagged source 2 as shorter than the previous
  capture (13130->11918 chars, whitespace collapsed, fetch differed too);
  fidelity still passed with zero failures, recorded as retained textual
  movement that did not move any published fact, not independently
  re-analyzed. No source-header movement. Checked date -> 2026-10-27.
- kansas: CONFIRMED. tools/recipes/kansas.json is no longer a DRAFT (a
  working session finished it since the 2026-10-01 pass that logged it as
  RECIPE BACKFILL REQUIRED): source 3 (ombudsman.ks.gov .../
  involuntary-discharge) is now a documented `chrome` (session-reader)
  transport per its own recipe notes, matching this host's known refusal of
  every curl variant. Fetched source 3 live through the Claude Browser pane
  (document.body.innerText, unedited, matching the recipe notes' required
  extraction exactly) and supplied it with `--supply 3=`. All 3 sources
  captured (digest 405261adf039); checked with its one supplement
  (tools/packets/kansas-packet-kancare.txt). Zero failures on both pages.
  Retained (hash 386d6dd60de181d0), promoted. Retention tool flagged source
  3 as 1 char shorter than the previous capture (trivial, whitespace);
  fidelity passed, not independently re-analyzed. Checked date -> 2026-10-27.
- kentucky: UNREACHABLE. Recipe capture, 2 of 3 sources. SOURCE 3
  (chfs.ky.gov/agencies/dail/Pages/ltcomb.aspx) returned HTTP 404 to the
  documented transport (curl, browser user-agent), confirmed with a direct
  host curl (no redirect). No alternate transport is documented for this
  source. First occurrence — the 2026-10-01 pass confirmed all 3 sources
  clean. No capture retained (incomplete evidence), checked date untouched,
  page not modified. Not queued (one unreachable pass).
- louisiana: CONFIRMED. Recipe capture (digest 733a555d0a54), 4 sources, no
  supplements. Zero failures on both pages. Retained (hash
  1363e7a72ebe0e9b), promoted — all 4 sources unchanged or stable. Checked
  date -> 2026-10-27. (The 2026-10-01 pass had logged this state UNREACHABLE
  on source 3, HTTP 403 with no alternate transport; that source captured
  cleanly this pass.)
- maine: CONFIRMED. Recipe capture (digest 0f83b9c046a2), 7 sources, no
  supplements. Zero failures on both pages. Retained (hash
  16c82f4b5f6bde79), promoted — all 7 sources unchanged or stable. Checked
  date -> 2026-10-27.

Cursor advanced: iowa -> maryland (past maine, the fifth selected unit).

sync-checked-dates.py: 8 derived dates corrected (table + json, iowa/
kansas/louisiana/maine). build-status.py: baseline 51/51, full 50/51
(pre-existing Hawaii backfill gap, unaffected by this pass). generate-
sitemap.py: 58 URLs, robots.txt and _redirects regenerated (no page-set
change this pass). build-state-picker.py: 51/51 regenerated. check-all.py:
104 pages across 52 states, no unexplained failures.

Reviewer: scheduled pass (portfolio-nightly-qc-review), 2026-10-27. No
human review is claimed for this entry.

## 2026-10-29 — nightly review: maryland, massachusetts, michigan, minnesota, mississippi (scheduled)

Cursor at maryland. Selected maryland, massachusetts, michigan, minnesota,
mississippi (next four alphabetically; portfolio routine's per-collection
budget is 5, wider than this skill's own suggested 3). RR recipe-exception
check run first: 52 state pages, 55 recipe files (`states/README.md` is not
a page) — every published state page has a recipe, so the Room & Recourse
recipe exception (building missing recipes) does not apply this pass;
reviewed normally.

- maryland: CONFIRMED. Recipe capture (digest 094cd75387b1), 6 sources, no
  supplements. Zero failures on both pages. Retained (hash 9dc8dd474e6f7a55),
  promoted — unchanged since 2026-10-03. Checked date -> 2026-10-29.
- massachusetts: CONFIRMED. Recipe capture (digest f2c8a6194960), 3 main
  sources; first attempt lost source 2 to a connection reset, a serial
  retry captured all 3 cleanly. Two supplements refreshed through their own
  recipes: bedhold (digest acc5150214da, unchanged since 2026-09-22) and
  regs (digest 86e5ba0d1c49) — regs's capture was RETAINED rather than
  unchanged: the MassHealth regulation-listing page reflowed two "Open ...
  file" captions and lengthened two cross-referenced chapter titles
  ("Independent Nurse" -> "Independent Nursing Services", "Continuous
  Skilled Nursing Agency" -> "...Services"); none of it touches the quoted
  130 CMR 456.701-705 spans, zero failures against all three fresh
  captures on both pages. Retained and promoted all three (main hash
  196acf359f155271, bedhold f2c92b7125761d79, regs 8581b49c66813b21).
  Checked date -> 2026-10-29.
- michigan: CONFIRMED. Recipe capture (digest 508f3660fd67); first attempt
  lost source 1 to an HTTP/2 framing timeout, a serial retry captured all 4
  sources cleanly. Zero failures on both pages. Retained (hash
  bb9c7d582cde5789), promoted — unchanged since 2026-09-13. Checked date ->
  2026-10-29.
- minnesota: UNREACHABLE (partial). Source 3 (mn.gov/ooltc/, the recipe's
  documented `chrome` transport for this Radware-fronted host) was fetched
  through the Claude Browser pane per the recipe's own notes — one page
  load, no burst requests — and supplied with `--supply 3=`; it captured
  cleanly. Sources 1, 2, 4, 5 and 6 (revisor.mn.gov and sibling hosts) failed
  on two separate attempts roughly 15 minutes apart, mostly "connection
  reset by peer" with one 180-second timeout on revisor.mn.gov/rules/9505.0415/;
  ordinary internet connectivity was confirmed live throughout (google.com
  200 OK) so this reads as host- or path-specific network trouble rather
  than a general outage, but no alternate transport is documented for these
  sources and none was tried beyond curl with and without the recipe's
  pinned options. No capture retained (incomplete evidence, 1 of 6
  sources), checked date untouched, page not modified. First occurrence
  this pass; not queued (one unreachable pass is weather, not an address).
- mississippi: UNREACHABLE (partial). Recipe capture; two attempts (one in
  the initial parallel batch, one serial retry ~10 minutes later) each lost
  5 of 7 sources. Source 1 (msdh.ms.gov/page/resources/119.pdf) answers a
  HEAD request with 200 OK but every full GET attempted — default curl,
  `--http1.1`, and a 60-second-timeout direct retry — failed to complete,
  mostly "connection reset by peer." Sources 3, 5, 6 and 7 (two
  medicaid.ms.gov Title 23 PDFs, each cited twice) timed out at 120-180
  seconds on every attempt. Sources 2 and 4 captured cleanly both times.
  No capture retained (incomplete evidence, 2 of 7 sources), checked date
  untouched, page not modified. First occurrence this pass; not queued.

Cursor advanced: maryland -> missouri (past mississippi, the fifth selected
unit — unreachable pages advance the cursor the same as confirmed ones).

sync-checked-dates.py: 6 derived dates corrected (table + json; maryland,
massachusetts, michigan). build-status.py: baseline 51/51, full 50/51
(pre-existing Hawaii backfill gap, unaffected by this pass). generate-
sitemap.py: 58 URLs, robots.txt and _redirects regenerated (no page-set
change this pass). build-state-picker.py: 51/51 regenerated. check-all.py:
104 pages across 52 states, no unexplained failures.

Reviewer: scheduled pass (portfolio-nightly-qc-review), 2026-10-29. No
human review is claimed for this entry.

## 2026-10-31 — rotation pass: missouri, montana, nebraska confirmed

Recipe count (55) exceeds published state-page count (52), so the Room &
Recourse recipe exception (CLAUDE.md "Room & Recourse recipe exception") did
not apply this pass — every page already has a recipe. Ordinary QC proceeded.

Cursor started at missouri; batch was missouri, montana, nebraska (the fixed
rotation's next three). All three had working recipes.

- **missouri: CONFIRMED.** Recipe capture (digest 9d0acc95d4b4), 3 sources.
  Zero failures on both states/missouri.md and site/states/missouri.html.
  Retained, unchanged since 2026-10-06. Promoted.
- **montana: CONFIRMED.** Recipe capture (digest a5a560fac077), 6 sources —
  source 1 (statute, curl) and source 5 (ombudsman page, curl) fetched
  normally; sources 2, 3, 4 and 6 (rules.mt.gov permalinks) are
  chrome-transport per the recipe, fetched this pass via the built-in browser
  tool's page-text read, trimmed of the shared site footer per the recipe's
  own convention, and supplied with `--supply`. Zero failures on both files.
  Retained (hash 7cdacbf245b0b716) — sources 2, 3, 4 and 6 each came back
  shorter than the 2026-10-06 capture (whitespace-collapsed). Read before
  promoting, per the retention tool's own prompt: the earlier capture's text
  included a "Subchapter ... Minimum Standards for Nursing Facilities"
  breadcrumb line and a trailing "Collapse All" UI control that this pass's
  browser read did not surface; the rule text itself (requirements,
  authorizing/implementing statutes, history lines) is unchanged across all
  four sources. Read as a capture-presentation difference between browser
  reads, not a site content change or instrument replacement — no source
  header, title, document number or effective date moved. Promoted.
- **nebraska: CONFIRMED.** Recipe capture (digest 27b925a0693b), 10 sources.
  Zero failures on both files. Retained (hash c1a292a2e0589de6) — retained
  textual movement with no source-header movement and no
  instrument-replacement signal. Promoted.

Checked date updated to 2026-10-31 in each states/<slug>.md (bare ISO),
re-rendered via render-state.py (zero fidelity failures confirmed against
each render), derived dates synced via sync-checked-dates.py (6 corrected:
table + json for all three). build-status.py: baseline 51/51, full 50/51
(pre-existing Hawaii backfill gap, unaffected by this pass). generate-
sitemap.py: 58 URLs, robots.txt and _redirects regenerated (no page-set
change this pass). build-state-picker.py: 51/51 regenerated on both pages.
check-all.py: 104 pages across 52 states, no unexplained failures.
check-live.py: 5 pages sampled, nothing loaded from any other host. Cursor
advanced: nebraska -> nevada. No drift, no unreachable sources, no queue
entries opened this pass. Not deployed.

Reviewer: scheduled pass (portfolio-nightly-qc-review), 2026-10-31. No
human review is claimed for this entry.

## 2026-11-01 — nightly review (portfolio-nightly-qc-review)

Cursor was `nevada`; batch nevada, new-hampshire, new-jersey.

- **nevada: CONFIRMED.** Recipe capture (digest dc167f8f2e6b), 9 sources.
  Zero failures on both files against the fresh capture plus the `moved`
  supplement (tools/packets/nevada-packet-moved.txt). Retained; unchanged
  since the 2026-10-06-b capture (hash f1ddda5550295eca). Promoted. This
  resolves the 2026-10-06 drift (the apostrophe restored in "patient's
  welfare") — fidelity now traces clean, consistent with the correction
  recorded on the page 2026-10-06 and the closure of FA-Q-20261006-02 that
  date.
- **new-hampshire: CONFIRMED.** Recipe capture (digest 55e50782350a), 9
  sources. Sources 4-6 (www.dhhs.nh.gov, chrome transport per the recipe,
  403s curl) fetched through the Claude Browser pane with
  `document.querySelector('main').innerText`, exactly as the recipe notes
  specify, each transferred as base64-encoded bytes and verified against
  the in-page `crypto.subtle` SHA-256 digest before being supplied with
  `--supply`. Zero failures on both files. Retained (hash fc5cb5be4cfe1605)
  — retained textual movement since the 2026-09-22 capture (unchanged since
  2026-10-06's confirmation) with no source-header movement and no
  instrument-replacement signal; fidelity traces clean throughout, so the
  movement is recorded and not investigated further. Promoted.
- **new-jersey: CONFIRMED.** Recipe capture (digest 191d87d35358), 2 sources.
  Zero failures on both files. Retained; unchanged since the 2026-10-08
  capture (hash 9df67e0896a52397). Promoted.

Checked date updated to 2026-11-01 in each states/<slug>.md (bare ISO),
re-rendered via render-state.py (zero fidelity failures confirmed against
each render), derived dates synced via sync-checked-dates.py (6 corrected:
table + json for all three). build-status.py: baseline 51/51, full 50/51
(pre-existing Hawaii backfill gap, unaffected by this pass). generate-
sitemap.py: 58 URLs, robots.txt and _redirects regenerated (no page-set
change this pass). build-state-picker.py: 51/51 regenerated on both pages.
check-all.py: 104 pages across 52 states, no unexplained failures.
check-live.py: 5 pages sampled, nothing loaded from any other host. Cursor
advanced: nevada -> new-mexico. No drift, no unreachable sources, no queue
entries opened this pass. Not deployed.

Reviewer: scheduled pass (portfolio-nightly-qc-review), 2026-11-01. No
human review is claimed for this entry.

## 2026-11-03 — nightly review (portfolio-nightly-qc-review)

Cursor was `new-mexico`; batch new-mexico, new-york, north-carolina,
north-dakota, ohio (5-page budget this pass).

- **new-mexico: CONFIRMED.** Recipe capture (digest 6d7c97f52626), 6
  sources. Zero failures on both files. Retained (hash b6addcb54d7f46cf).
  Promoted.
- **new-york: CONFIRMED.** Recipe capture (digest 2578dffd9ed4), 6 sources.
  Zero failures on both files. Retained; unchanged since the 2026-10-08
  capture. Promoted.
- **north-carolina: CONFIRMED.** Recipe capture (digest 62f09b26277f), 6
  sources. Zero failures on both files. Retained (hash d2d4b7e4efdef0d0).
  Promoted.
- **north-dakota: CONFIRMED.** Recipe capture (digest 568a1c24876d), 6
  sources. Zero failures on both files. Retained (hash 245f6f14ec64ffa8).
  Promoted.
- **ohio: CONFIRMED.** Recipe capture (digest 7feaef9993da), 7 sources.
  Zero failures on both files. Retained; unchanged since the 2026-10-10
  capture. Promoted.

Checked date updated to 2026-11-03 in each states/<slug>.md (bare ISO),
re-rendered via render-state.py (zero fidelity failures confirmed against
each render), derived dates synced via sync-checked-dates.py (10 corrected:
table + json for all five). build-status.py: baseline 51/51, full 50/51
(pre-existing Hawaii backfill gap, unaffected by this pass). generate-
sitemap.py: 58 URLs, robots.txt and _redirects regenerated (no page-set
change this pass). build-state-picker.py: 51/51 regenerated on both pages.
check-all.py: 104 pages across 52 states, no unexplained failures.
check-live.py: 5 pages sampled, nothing loaded from any other host. Cursor
advanced: new-mexico -> oklahoma. No drift, no unreachable sources, no
queue entries opened this pass. Not deployed.

Reviewer: scheduled pass (portfolio-nightly-qc-review), 2026-11-03. No
human review is claimed for this entry.

- **oklahoma: CONFIRMED.** Recipe capture (digest 5f05ccef0701), 4
  sources. Zero failures on both files. Retained; unchanged since the
  2026-09-18 rebuild. Promoted.
- **oregon: CONFIRMED.** Recipe capture (digest 411d9b92b896), 7
  sources. Zero failures on both files. Retained; unchanged since the
  2026-10-11 capture. Promoted.
- **pennsylvania: CONFIRMED.** Recipe capture (digest e41d22209ad8), 6
  sources. First fetch of source 3 (pa.gov's Long-Term Care Ombudsman
  page) returned an empty extraction under its documented `body` scope
  despite the live page answering 200 with the quoted phone number and
  sentence plainly present in its markup (verified by a direct curl);
  a second capture through the same recipe and transport returned the
  full page normally (3156 chars from source 3) and traced clean. Treated
  as the same transient-fetch pattern CLAUDE.md already records for
  Arkansas's codeofarrules.arkansas.gov and California's cdph.ca.gov/
  dhcs.ca.gov, not as drift or a tooling defect. Retained; textual
  movement since the 2026-10-11 capture, no header movement. Promoted.

Checked date updated to 2026-11-05 in each states/<slug>.md (bare ISO),
re-rendered via render-state.py (zero fidelity failures confirmed against
each render), derived dates synced via sync-checked-dates.py (6 corrected:
table + json for all three). build-status.py: baseline 51/51, full 50/51
(pre-existing Hawaii backfill gap, unaffected by this pass). generate-
sitemap.py: 58 URLs, robots.txt and _redirects regenerated (no page-set
change this pass). build-state-picker.py: 51/51 regenerated on both pages.
check-all.py: 104 pages across 52 states, no unexplained failures.
check-live.py: 5 pages sampled, nothing loaded from any other host. Cursor
advanced: oklahoma -> rhode-island. No drift, no unreachable sources, no
queue entries opened this pass. Not deployed.

Reviewer: scheduled pass (portfolio-nightly-qc-review), 2026-11-05. No
human review is claimed for this entry.

## 2026-11-07 — nightly review: rhode-island, south-carolina, south-dakota — all confirmed

Batch selected from cursor rhode-island (next three alphabetically). No
supplements for any of the three.

- **rhode-island** — confirmed. Fresh capture (11 sources, recipe
  87d81ca11930) vs both files: 0 failures each. Retained, hash
  bcc001b5bd7a0aec. Source 7 (EOHHS Appeals Office) came back 425 characters
  shorter than the 2026-10-25 retained capture; diffed against it before
  promoting, per retain-packet.py's own flag for a shrinking source. The
  difference is an "Agency Announcements" alert banner ("Federal Changes
  Affecting RI Medicaid...") present in the old capture and gone from the
  fresh one, plus one new nav item ("Food As Medicine") added under
  Initiatives — site chrome, not anything the page quotes; no quoted fact
  moved. Checked date updated to 2026-11-07; page re-rendered.
- **south-carolina** — confirmed. Fresh capture (3 sources, recipe
  da788e39c404) vs both files: 0 failures each. Retained, hash
  428dd7b78f4d117a (minor textual movement since the 2026-10-13 retained
  capture; not independently investigated further per the skill, since
  fidelity passed clean). Checked date updated to 2026-11-07; page
  re-rendered.
- **south-dakota** — confirmed. Recipe capture (recipe 634cc3da5d2b) stopped
  on source 4 (dhs.sd.gov/en/ltss/ombudsman-program, `transport: chrome` per
  the recipe's own notes — a client-rendered app with no curl-able content
  endpoint). Fetched `document.querySelector('main').innerText` in the
  built-in browser exactly as the recipe prescribes, transferred as
  base64-encoded UTF-8 bytes rather than through a plain tool-call string
  (so the publisher's non-breaking spaces after "By phone:", "By email:" and
  before the ZIP code survive the relay unedited), and verified the SHA-256
  of the decoded file (b55261ee...) against the digest computed in-page
  before supplying it. The 2026-09-22 recipe note's recorded digest
  (627f20aa9ca8...) no longer matches — source 4's text has changed since
  then — so this is itself a finding about that source, not a transport
  problem; re-ran `capture.py south-dakota --supply 4=<file>` to complete
  the capture (6 sources). Fidelity vs both files: 0 failures each.
  Retained, hash e739915e96532d83 (textual movement since the 2026-10-13
  retained capture). Checked date updated to 2026-11-07; page re-rendered.

Cursor advanced to tennessee. Derived dates synced (sync-checked-dates.py, 6
corrected: table + json for all three). build-status.py: baseline 51/51,
full 50/51 (pre-existing Hawaii backfill gap, unaffected by this pass).
build-state-picker.py: 51/51 regenerated on both pages. generate-sitemap.py:
58 URLs, robots.txt and _redirects regenerated (no page-set change this
pass). check-all.py: 104 pages across 52 states, no unexplained failures.
check-live.py: 5 pages sampled, nothing loaded from any other host. No
drift, no unreachable sources, no queue entries opened this pass. Not
deployed.

Reviewer: scheduled pass (portfolio-nightly-qc-review), 2026-11-07. No
human review is claimed for this entry.

## 2026-11-08 — nightly review: tennessee, texas, utah (scheduled)

Cursor at tennessee. Batch: tennessee, texas, utah.

- **Tennessee — confirmed.** Fresh capture of all 4 sources (recipe
  218e67906405), curl. Zero fidelity failures, markdown and HTML. Hash
  bec77cadd7ec1b52, retained and promoted. The capture moved slightly
  from 2026-10-15: retrieval-date stamps aside, the page's news/notice
  feed item changed ("Notice of Change in Medicaid State Plan: PACE
  Reimbursement" -> "2026 Update to Quality Improvement Strategy") and a
  "Self-Direction of Healthcare Tasks (SDHCT)" link was added to the
  landing page — both routine site-chrome movement, not any quoted rule
  or fact; the two cited rules' own filed/effective dates (April 17,
  2007 / July 1, 2007; May 1, 2018 / July 30, 2018) are unchanged, so
  this is revision noise, not instrument replacement. Checked date
  advanced to 2026-11-08.
- **Texas — partially confirmed; checked date NOT advanced (unchanged
  limitation).** Source 1 (HHSC Provider Letter PL 2022-25, the PDF
  hhs.texas.gov) is marked `"attended": true` and needs the owner's own
  browser download under FA-D-20260922-01; this unattended pass cannot
  supply it. Sources 2-3 (fhb.hhs.texas.gov, ltco.texas.gov) recaptured
  by curl. Sources 4-5 (Secretary of State TAC portal, records 203098
  and 203099) recaptured live via the session browser —
  `document.documentElement.outerHTML` with script elements stripped and
  query strings dropped from Previous/Next Rule hrefs, the same method
  the standing recipe's notes record — and verified on-page against the
  expected Rule §554.502/§554.503 titles and the unchanged Chapter
  Review Date (03/11/2024) before being supplied. Checked
  `states/texas.md`/`site/states/texas.html` against the fresh 4-source
  capture plus the standing main packet (for source 1's unrefreshed
  content) plus the texas-packet-moved.txt supplement: 0 failures,
  markdown and HTML. Not retained/promoted (would truncate the standing
  record of source 1) and checked date left at 2026-10-08. Not queued:
  the same documented attended-only limitation recorded at every pass
  since the 2026-10-08 rebuild, not a new finding.
- **Utah — UNREACHABLE on 6 of 12 sources (first occurrence of this
  symptom).** Recipe capture, 6 of 12 sources. SOURCES 1, 8, 9, 10, 11
  and 12 — every adminrules.utah.gov address this recipe names, all
  version-pinned UUID endpoints (`/api/public/getHTML/uac-html/<uuid>`
  and the matching `/api/public/rule/<rule>/undefined/Current%20Rules`
  metadata witnesses, covering all three operative rules this page is
  built on: R432-150, R410-14, R414-504) — failed HTTP 404, confirmed by
  a direct curl against one endpoint both bare and with a full browser
  user-agent (both 404; adminrules.utah.gov's own root answers 200, so
  this is not a whole-host outage). Sources 2-7 (daas.utah.gov,
  medicaid.utah.gov, dhhs.utah.gov, medicaid-documents.dhhs.utah.gov)
  captured cleanly. This repo confirmed all 12 Utah sources clean as
  recently as 2026-10-15 (hash 446727cfb0be34c9); this is the first
  failure on file here, so per the skill no queue entry yet (one
  unreachable pass is log material, not a human-decided finding) — but
  it is worth flagging for the owner alongside the licensure-mobility
  sibling's own 2026-11-07 log entry, which recorded the *same host*,
  adminrules.utah.gov, 404ing on a different rule's UUID address
  (R156-31b) the pass before. Two different Field Assembly repos hitting
  404s on three different adminrules.utah.gov document UUIDs within 24
  hours reads more like a site-wide republish or UUID rotation than
  three unrelated coincidences; it may be worth a human visit to
  adminrules.utah.gov before this reaches the three-strike threshold in
  either repo. No fidelity check run on incomplete evidence; nothing
  retained; checked date untouched (stays 2026-10-15).

sync-checked-dates.py corrected 2 derived dates (table + JSON for
tennessee). build-status.py: 51/51 baseline, 50/51 full (pre-existing
North Dakota gap, not from this pass). build-state-picker.py regenerated
(51/51). generate-sitemap.py: 58 URLs. check-all.py: 104 pages across 52
states, no unexplained failures. check-live.py: 5 pages, nothing loaded
from any other host. Cursor advanced to vermont. No queue entries
opened — nothing here crossed the human-decided threshold yet.

Reviewer: scheduled pass (portfolio-nightly-qc-review), 2026-11-08. No
human review is claimed for this entry.

## 2026-11-10 — scheduled nightly QC (rr-state-review)
Batch from cursor "vermont": vermont, virginia, washington. The Room &
Recourse recipe exception (compare state-page count against recipe count
before reviewing this collection) does not apply this pass: 51 of 51 real
state pages have a matching recipe (58 recipe files on disk, covering a few
extras beyond the 1:1 set), so this is an ordinary QC pass, not recipe
construction.

- **vermont — confirmed.** Fresh capture of all 7 sources (recipe
  97fee5696430), curl. Source 6 (asd.vermont.gov ombudsman page) marginally
  shorter than the 2026-10-17 capture (2936 → 2918 chars, whitespace-
  collapsed); source headers identical (title, URL, source date), zero
  fidelity failures on both surfaces. Retained, promoted. Checked date
  advanced to 2026-11-10.
- **virginia — confirmed.** Fresh capture of all 4 sources (recipe
  c974353f8613), curl. Source 1 (law.lis.virginia.gov Article 2) shorter
  than the 2026-10-17 capture (24714 → 24427 chars, whitespace-collapsed);
  source headers identical, zero fidelity failures on both surfaces.
  Retained, promoted. Checked date advanced to 2026-11-10.
- **washington — confirmed.** Fresh capture of all 8 sources (recipe
  92618e36b910), curl. Zero fidelity failures, markdown and HTML. Unchanged
  since the 2026-09-21-b capture (hash b93df384f0b0a349), promoted. Checked
  date advanced to 2026-11-10.

sync-checked-dates.py corrected 6 derived dates (table + JSON for vermont,
virginia and washington). build-status.py: 51/51 baseline, 50/51 full
(pre-existing North Dakota gap, not from this pass). build-state-picker.py
regenerated (51/51 published). generate-sitemap.py: 58 URLs. check-all.py:
104 pages across 52 states, no unexplained failures. check-live.py: 5
pages, nothing loaded from any other host. Cursor advanced to
west-virginia. No queue entries opened.

Reviewer: scheduled pass (portfolio-nightly-qc-review), 2026-11-10. No
human review is claimed for this entry.

## 2026-11-14 — nightly review: west-virginia confirmed; wisconsin drift; wyoming unreachable (scheduled, portfolio-nightly-qc-review)

Recipe count (58) exceeds the published state-page count (52), so the
Room & Recourse recipe-backfill exception does not apply this visit;
reviewed normally. Cursor-selected: west-virginia, wisconsin, wyoming.

- **west-virginia — confirmed.** Fresh capture of all 5 sources (recipe
  ab565978ba2b, three legacy .doc sources converted with textutil). Zero
  fidelity failures, markdown and HTML. Unchanged since the 2026-10-18
  capture (hash 965718b0a8fabce8), promoted. Checked date advanced to
  2026-11-14.
- **wisconsin — DRIFT.** Fresh capture of all 3 sources (recipe
  8cc775743cea), curl. 2 quotation failures, markdown and HTML (identical
  sets): `QUOTE not in packet: 'Ombudsman Program/Volunteer Program:
  1-800-815-0015'` and `QUOTE not in packet: 'Email:
  BOALTC@Wisconsin.Gov'`. Both the phone number and the email are present
  in the fresh capture (boaltc.wi.gov/Pages/Home.aspx) but no longer
  joined to their labels on one line — this reads as a layout/markup
  change on the SharePoint page rather than a changed fact, but that is
  not confirmed. Retained without promotion (hash aaf11f3c03c4d95f).
  Checked date and page content untouched. Queue: **FA-Q-20261114-04**
  (drift, handoff rr-state-page).
- **wyoming — UNREACHABLE.** 5 of 7 sources failed: HTTP 403 on sources
  1, 2, 4, 5 (health.wyo.gov PDFs, curl with the recipe's documented
  browser user-agent) and source 7 (health.wyo.gov ombudsman page, same
  transport). Reproduced on a second capture.py run, identical result. A
  manual curl against source 7's URL with a full browser header set
  returned 200, but not with the exact recipe-pinned user-agent string
  (a further one-off check using that exact string was not permitted in
  this session) — so the discrepancy between capture.py's request and a
  plain browser-shaped one is noted but not isolated. Sources 3 and 6
  captured cleanly. No further transport was tried, per the instruction
  against broad reconnaissance during QC. Fidelity not run against the
  incomplete evidence set; checked date and standing packet untouched.
  First occurrence on file for this state (last confirmed clean
  2026-10-18) — not queued.

Cursor advanced to alabama (wrapped past wyoming, the alphabetically last
published page). sync-checked-dates.py corrected 2 derived dates (table +
JSON for west-virginia only — wisconsin and wyoming correctly untouched).
build-status.py: 51/51 baseline, 50/51 full (pre-existing North Dakota
gap, not from this pass). build-state-picker.py regenerated (51/51
published). generate-sitemap.py: 57 URLs; states/wisconsin.html omitted
(recorded drift, awaiting rebuild). check-all.py: 104 pages across 52
states, no unexplained failures. check-live.py: 5 pages, nothing loaded
from any other host. Queue: FA-Q-20261114-04 opened.

Reviewer: scheduled pass (portfolio-nightly-qc-review), 2026-11-14. No
human review is claimed for this entry.

## 2026-11-15 (nightly QC, portfolio routine) — cursor was alabama;
reviewed alabama, alaska, arizona (cursor plus next two alphabetically).
Room & Recourse recipe exception checked first: 51 state pages, 58
recipes — every published state already has one, so this pass ran as an
ordinary QC review rather than recipe construction.

- **alabama** — confirmed. Both live sources plus the complaints and
  rule supplements re-captured (recipe 8736087ebf91); body unchanged
  since 2026-09-17. Zero fidelity failures. Checked date → 2026-11-15.
- **alaska** — confirmed. All 8 recipe sources re-captured (recipe
  bd40de4590dd); body unchanged since 2026-09-17. Zero fidelity
  failures. Checked date → 2026-11-15.
- **arizona** — confirmed. All 5 recipe sources re-captured (recipe
  4bee96ede9a5); source 4 (Long-Term Care Ombudsman, des.az.gov/LTCOP)
  returned substantially less text than the 2026-10-20 capture (13,948
  -> 6,533 chars). Same title, same URL, no source date stated on
  either capture — no header movement establishing instrument
  replacement, so this is read as the page's own content shrinking
  rather than a superseded document; not queued. Zero fidelity
  failures. Checked date → 2026-11-15.

Cursor advanced to arkansas. `tools/sync-checked-dates.py`: 6 derived
dates corrected (table + JSON for all three). `tools/build-state-picker.py`
regenerated (51/51 published). `tools/build-status.py`: 51/51 baseline,
50/51 full (pre-existing North Dakota gap, not from this pass).
`tools/generate-sitemap.py`: 57 URLs; states/wisconsin.html omitted
(recorded drift, awaiting rebuild). `tools/check-all.py`: 104 pages
across 52 states, no unexplained failures. `tools/check-live.py`: 5
pages, nothing loaded from any other host. No queue entries from this
pass.

Reviewer: scheduled pass (portfolio-nightly-qc-review), 2026-11-15. No
human review is claimed for this entry.

## 2026-11-17 — rotation pass: arkansas confirmed; california mostly unreachable (2nd consecutive); colorado drift (scheduled, portfolio-nightly-qc-review)

Cursor read at arkansas; batch was arkansas, california, colorado (arkansas
and the next two alphabetically).

- **arkansas — confirmed.** Fresh capture of all 4 sources (recipe
  6b3471c34a8f), curl, checked with its two supplements
  (arkansas-packet-dhs.txt, arkansas-packet-medicaid.txt). Zero fidelity
  failures, markdown and HTML. Retained, hash e376e6f0840d4697 (unchanged
  since the 2026-10-20 standing capture). Promoted. Checked date advanced
  to 2026-11-17.
- **california — UNREACHABLE (6-7 of 9 sources, varied across two capture
  attempts).** Recipe capture (recipe d54553fc0578) over curl, the recipe's
  own documented transport. First attempt: sources 6-9 (govt.westlaw.com
  CCR sections and leginfo.legislature.ca.gov) returned HTTP 403, 7 of 9
  captured. A second capture run minutes later (checking for a documented
  alternate transport before logging unreachable, per the skill) instead
  returned HTTP 403 on sources 4, 5, 6, 7, 8, 9 and a `main` scope-selector
  miss on source 2 — only sources 1 and 3 clean both times — consistent
  with the same transient westlaw/leginfo blocking pattern CLAUDE.md and
  the 2026-10-20 entry below already document (an `--http1.1` probe
  resolved it that night; not re-probed here, since repeating a bare-vs-1.1
  comparison against the same host twice in one pass risks reading as a
  retry burst against a host already known to rate-limit). No other
  documented transport exists. No fidelity check run on incomplete
  evidence; nothing retained; checked date untouched. This is the second
  consecutive unreachable pass for california (the first was 2026-10-20,
  below); the three-consecutive threshold for an unreachable-repeated queue
  entry is not yet met. Partial capture preserved at
  tools/packets/review/california-2026-11-17.txt. The outstanding
  recipe-backfill fix from 2026-10-20 (add `"http_version": "1.1"` to
  sources 4-9; widen source 2's scope from `main`) remains undone.
- **colorado — DRIFT.** Fresh capture of all 6 sources (recipe
  29dfd40e0168). 1 quotation failure, markdown and HTML (identical): the
  docket quotes the Long-Term Care Ombudsman Program's phone number as
  "303.862.3524" (periods); cdhs.colorado.gov/long-term-care-ombudsman now
  punctuates the same number "303-862-3524" (hyphens). The surrounding
  CDHS page prose was also substantially reworded (not quoted on this
  page). Retained without promotion (hash 7fd693a77f30e95c). Checked date
  and page content untouched. Queue: **FA-Q-20261117-03** (drift, handoff
  rr-state-page).

sync-checked-dates.py corrected 2 derived dates (table + JSON for
arkansas). build-status.py: 51/51 baseline, 50/51 full (North Dakota gap
predates this pass, unchanged). build-state-picker.py regenerated (51/51
published). Review cursor advanced past colorado to connecticut. Queue:
FA-Q-20261117-03 opened (colorado drift).

Reviewer: scheduled pass (portfolio-nightly-qc-review), 2026-11-17. No
human review is claimed for this entry.

## 2026-11-19 — rotation pass: connecticut, delaware, district-of-columbia, federal, florida

Cursor was at connecticut. Took connecticut, delaware, district-of-columbia,
federal, florida (five, cursor rotation). District-of-columbia also depends
on a supplement (district-of-columbia-packet-bedhold.txt, NO-RECIPE,
unrefreshable, left standing per convention).

- **connecticut — confirmed.** Recipe capture (5f9a18903066), 4 of 4 sources.
  Zero fidelity failures. Retained — unchanged since 2026-09-17.txt (hash
  71b82a37828a13ea). Promoted. Checked date updated the same way.
- **delaware — confirmed.** Recipe capture (f5369fe37370), 4 of 4 sources.
  Zero fidelity failures. Retained — unchanged since 2026-10-22.txt (hash
  62c20d99ad737a38). Promoted. Checked date updated the same way.
- **district-of-columbia — confirmed.** Recipe capture (f6b61c9f4ef7), 12 of
  12 sources. Zero fidelity failures (main packet + bedhold supplement).
  Retained with textual movement (hash 5da092e6051a0bac); retain-packet.py
  flagged source 4 (D.C. Law Library currency-statement page) as shrinking
  3796 -> 3793 chars. Source header unchanged (same URL, same "carries its
  own 'Current through' statement"); no title, number or instrument change
  — read as a trivial markup/whitespace difference, not replacement.
  Promoted. Checked date updated the same way.
- **federal — RECIPE BACKFILL REQUIRED.** No `tools/recipes/federal.json`
  exists (standing gap, unchanged since at least 2026-10-24). Per the
  current review skill, this pass does not hand-capture as a substitute;
  recorded and advanced rather than reconnoitered.
- **florida — confirmed.** Recipe capture (63c0a1b05d45; one legacy .doc
  source converted with textutil), 6 of 6 sources. Zero fidelity failures.
  Retained — unchanged since 2026-10-24.txt (hash b195bb529934139b).
  Promoted. Checked date updated the same way.

sync-checked-dates.py corrected 8 derived dates (table + JSON for
connecticut, delaware, district-of-columbia, florida). build-status.py:
51/51 baseline, 50/51 full (North Dakota gap predates this pass, unchanged).
build-state-picker.py regenerated (51/51 published). Review cursor advanced
past florida to georgia. No queue entries opened or bumped — all four
capturable pages confirmed, nothing drifted or unreachable.

Reviewer: scheduled pass (portfolio-nightly-qc-review), 2026-11-19. No
human review is claimed for this entry.

## 2026-11-21 — rotation pass: georgia, idaho confirmed; hawaii unreachable (scheduled)

Cursor read at georgia; batch was georgia, hawaii, idaho (three, normal
budget).

- **georgia** — confirmed. Recipe capture (digest 45c47b529b1d), 4 sources.
  Zero failures on both files. Retained, hash d9eaf9d03a8c2e55 — promoted,
  no header movement flagged. Checked date updated to 2026-11-21; page
  re-rendered.
- **hawaii** — unreachable, second consecutive occurrence since the
  2026-10-24 pass. 3 of 5 sources captured (sources 1-3); source 4
  (medquest.hawaii.gov grievance-and-appeals page) again returned HTTP 403
  and source 5 (the same host's hearing-request-form PDF) again returned
  HTTP 404, both confirmed reproducible with a direct retry under the
  recipe's documented curl + browser user-agent transport — no alternate
  transport is documented for either. No fidelity check run on incomplete
  evidence; no capture retained; checked date untouched. Below the
  three-strike threshold — not queued.
- **idaho** — confirmed. Recipe capture (digest 0ca9f5dd1104), 7 sources.
  Zero failures on both files. Retained — unchanged since 2026-10-25.txt
  (hash 7ba94b0e7bcbe19f). Promoted. Checked date updated to 2026-11-21;
  page re-rendered.

sync-checked-dates.py corrected 4 derived dates (table + JSON for georgia
and idaho). build-status.py: 51/51 baseline, 50/51 full (North Dakota gap
predates this pass, unchanged). check-all.py: 104 pages across 52 states,
no unexplained failures. build-state-picker.py regenerated (51/51
published). Review cursor advanced past idaho to illinois, per skill step,
regardless of hawaii's result. No queue entries opened — hawaii's second
unreachable pass is log material only, below the three-strike threshold.

Reviewer: scheduled pass (portfolio-nightly-qc-review), 2026-11-21. No
human review is claimed for this entry.

## 2026-11-22 (scheduled, portfolio-nightly-qc-review)

- **illinois** — confirmed. Recipe capture (digest 28f20d3e7dc5), 3 sources.
  Zero failures on both files. Retained — unchanged since 2026-09-06.txt
  (hash 4e2390b7ef60d815). Promoted. Checked date updated 2026-10-25 ->
  2026-11-22; page re-rendered.
- **indiana** — confirmed. Recipe capture (digest 00175a9654b0, unchanged), 5
  sources. Zero failures on both files. Retained — ordinary retained textual
  movement from the 2026-10-25 capture (hash 957bc1ef0cbc492b); nothing in
  the movement affects a quoted span. Promoted. Checked date updated
  2026-10-25 -> 2026-11-22; page re-rendered.
- **iowa** — confirmed. Recipe capture (digest db5675492fce, unchanged), 3
  sources. Zero failures on both files. Retained — ordinary retained textual
  movement from the 2026-10-27 capture (hash 98d28e2a3e82b5f6). Promoted.
  Checked date updated 2026-10-27 -> 2026-11-22; page re-rendered.

sync-checked-dates.py corrected 6 derived dates (table + JSON for illinois,
indiana, iowa). build-status.py: 51/51 baseline, 50/51 full (North Dakota
gap predates this pass, unchanged). Review cursor advanced past iowa to
kansas. No queue entries opened — all three confirmed clean.

Pre-existing uncommitted changes found at session start, not made by this
pass and left untouched: CLAUDE.md, tools/spn.py.

Reviewer: scheduled pass (portfolio-nightly-qc-review), 2026-11-22. No
human review is claimed for this entry.

## 2026-11-24 — nightly review: kansas, kentucky, louisiana (scheduled, portfolio-nightly-qc-review)

Cursor at kansas. Selected kansas, kentucky, louisiana (next two
alphabetically).

- kansas: CONFIRMED. Recipe capture, 2 of 3 sources direct; source 3
  (ombudsman.ks.gov .../involuntary-discharge) fetched live through the
  Claude Browser pane (document.body.innerText, unedited, matching the
  recipe notes' required extraction) and supplied with `--supply 3=`. All 3
  sources captured (digest 405261adf039); checked with its one supplement
  (tools/packets/kansas-packet-kancare.txt). Zero failures on both pages.
  Retained (hash 7c5c385f24fcc650), promoted. Checked date -> 2026-11-24.
- kentucky: UNREACHABLE, second consecutive occurrence. Recipe capture, 2 of
  3 sources. SOURCE 3 (www.chfs.ky.gov/agencies/dail/Pages/ltcomb.aspx)
  returned HTTP 404 to the documented transport (curl, browser user-agent),
  confirmed with a direct curl against the exact recipe URL and user-agent
  (404, not a redirect-chain artifact). No alternate transport is
  documented for this source. The 2026-10-27 pass logged this same source's
  first occurrence; this is the second consecutive lap, not yet the
  third-occurrence threshold. No capture retained (incomplete evidence),
  checked date untouched, page not modified. Not queued.
- louisiana: CONFIRMED. Recipe capture, 4 sources, no supplements. Zero
  failures on both pages. Retained (hash 155feeb9f48f4690), promoted --
  source 2 shrank from 7395 to 7189 chars (whitespace collapse, fetch
  differed too) but fidelity still passed, recorded as retained textual
  movement that did not move any published fact, not independently
  re-analyzed. Checked date -> 2026-11-24.

Cursor advanced: kansas -> maine (past louisiana, the third selected unit).
sync-checked-dates.py: 4 derived dates corrected (table + json, kansas/
louisiana). build-status.py: baseline 51/51, full 50/51 (pre-existing
Hawaii backfill gap, unaffected by this pass). No queue entries opened or
bumped this pass.

## 2026-11-26 — nightly review (portfolio-nightly-qc-review): maine, maryland, massachusetts — two confirmed, one drift

Batch selected from cursor maine (next two alphabetically).

- **maine** — confirmed. Fresh capture (7 sources, recipe 0f83b9c046a2) vs
  both files: 0 failures each. Unchanged since 2026-10-27 (hash
  16c82f4b5f6bde79). Checked date updated to 2026-11-26; page re-rendered.
- **maryland** — confirmed. Fresh capture (6 sources, recipe 094cd75387b1)
  vs both files: 0 failures each. Retained and promoted (hash
  449927651c3bd03c). Checked date updated to 2026-11-26; page re-rendered.
- **massachusetts — DRIFT.** Fresh capture (3 sources, recipe f2c8a6194960)
  vs both files, evidence set resolved via packet-set.py (includes the
  bedhold and regs supplements): 2 failures each — a QUOTE and an ADDRESS
  failure, both on the same fact. The page's own prose records a published
  discrepancy on SOURCE 2 (mass.gov's MassHealth appeals page): the body
  text gives "1 Enterprise Drive, 3rd Floor, Quincy, MA 02171" as the Board
  of Hearings' address while "the same page's contact block gives a
  different mailing address, '100 Hancock Street, 6th Floor, Quincy, MA
  02171'. Both are shown as published." The fresh capture's Mailing
  Address contact widget now reads "1 Enterprise Drive, 3rd Floor, Quincy,
  MA 02171" — the same address already quoted from the body. The 100
  Hancock Street address is no longer on the live page. Fresh capture
  retained without promotion (hash bb9cff2c756326c1). Page, checked date
  and standing packet left untouched. Queued: FA-Q-20261126-03 — the open
  question is whether MassHealth corrected its own two-address
  inconsistency (making the page's "reconciled nowhere" framing stale) or
  whether this needs a second read before concluding that.

Cursor advanced: maine -> michigan (past massachusetts, the third selected
unit). sync-checked-dates.py: 4 derived dates corrected (table + json,
maine/maryland). build-status.py: baseline 51/51, full 50/51 (pre-existing
Hawaii backfill gap, unaffected by this pass). One queue entry opened:
FA-Q-20261126-03 (massachusetts drift).

## 2026-11-27 — attended drift diagnosis: wisconsin, colorado, massachusetts (no page edits; held for the owner)

Attended session working the three open rr drift entries in the portfolio
queue. Diagnosis only: no page, packet, recipe or index was edited, nothing
promoted, nothing deployed. Re-captured all three through their recipes
(`tools/.venv/bin/python tools/capture.py`, preflight ok), retained as drift
2026-11-27; each matches its nightly drift capture apart from whitespace.
Prepared rebuilds are held as drafts in the session group's notes folder
(`drift-rebuilds-2026-11-27/<slug>.spec.py`); rendered in a scratch copy
through `tools/render-state.py`, which reproduces the published wisconsin
page byte for byte once the search-head block that
`field-assembly-standard/tools/apply-seo-head.py` adds is set aside. Each
draft returns 0 fidelity failures, markdown and HTML.

- **wisconsin** (FA-Q-20261114-04). Not an extraction artifact: the board
  rewrote its home-page contact block. Labels and values are on separate
  lines with no colon, "Email: BOALTC@Wisconsin.Gov" is gone, the program
  mailbox is now printed "BOALTC@wisconsin.gov" (as the footer always had
  it), and each helpline gained its own mailbox. Same number, same address.
- **colorado** (FA-Q-20261117-03). CDHS rewrote its ombudsman page; the
  quoted sentence now prints 303-862-3524 where it printed 303.862.3524.
  The same number also appears, in the old format, in the status lines of
  `site/index.html` and `site/states/index.html`; the draft updates both.
- **massachusetts** (FA-Q-20261126-03). MassHealth's appeals page contact
  block now gives "1 Enterprise Drive, 3rd Floor, Quincy, MA 02171", the
  address its body gives; "100 Hancock Street" is gone from the page. The
  page's two-address finding is closed by the source. Both index status
  lines describe two addresses and are updated in the draft. The bed-hold
  and regulations supplements were not re-captured, so the draft leaves the
  docket's checked date at 2026-10-29.

Committed this pass: the three retained 2026-11-27 captures, their history
copies and manifest lines, and this entry.

## 2026-11-27 — drift rebuilds applied on owner approval: wisconsin, colorado, massachusetts

Carrie approved the three rebuilds drafted in the entry above ("Yes, all as
drafted"). The 2026-11-27 captures promoted with `retain-packet.py --result
rebuild`; the drafted edits applied to `states/<slug>.md` and, for colorado
and massachusetts, the status lines in `site/index.html` and
`site/states/index.html`; pages re-rendered with `render-state.py`
(`apply-seo-head.py` found nothing to rewrite). Fidelity 0 failures, md and
HTML, massachusetts against its packet set with both supplements.
`sync-checked-dates.py`, `build-status.py`, `build-state-picker.py`,
`generate-sitemap.py` run. Gate: only the intended reviewer placeholder on
these three pages. Commits ab2fb92, 793665f, 945061f (anchor
2026-11-27T142009Z), pushed. Queue entries closed (field-assembly-standard
e08931d). Not deployed.

## 2026-11-27 — utah: adminrules repointed to the rebuilt site, retained on owner approval

Carrie approved route (a) of FA-Q-20261124-03 ("Yes, Utah first") and then the
retention ("Yes, retain both"). The six dead `adminrules.utah.gov` sources are
repointed: 1, 9 and 11 to `/Rule/<ruleId>` (1072, 952, 1002) through a new
`next-flight` extractor, and 8, 10 and 12 to `/api/ruleVersion/<ruleId>`,
replacing the whole retired `/api/public/` API. Capture went from 6 of 12
sources to 12 of 12. Fidelity 0 failures on both surfaces against the promoted
packet. Retained with `retain-packet.py --result rebuild`; recipe digest moved
440aa0a4fc67 -> a2562eef23d6 and the other 59 are unchanged. Checked date moved
2026-10-15 -> 2026-11-27 in `states/utah.md`, re-rendered, and
`sync-checked-dates.py` corrected both derived surfaces.

**Source 9 changed document, deliberately.** It had been pinned to GUID
73994768-…, which `/api/ruleVersion/952` lists as the SUPERSEDED version of
R410-14 for 09/19/2025 - 10/13/2026; the current version is ee2be259-…,
effective 10/14/2026. So this recipe had been quoting a superseded rule since
2026-10-14 — the failure the version witness was added to catch, which it did
catch, and the 404 is why nobody saw it. `/Rule/952` is keyed by ruleId, so the
repoint necessarily takes the current text. The amendment: "the department's
executive director" becomes "the department's commissioner" in three places,
the authority citation moves from Subsection 26B-1-202(1) to 26B-1-202(2)(a)
and from 42 CFR 431 Subpart E (2025) to (2026), and the KEY footer's Date of
Last Change moves to October 14, 2026. **Nothing on the page is touched by it**
— confirmed by the gate against a fresh capture, not by grep: `states/utah.md`
contains neither "executive director" nor "commissioner".

**A second, unrelated source change this pass found, and it is the one worth
reading.** `retain-packet.py` flagged three sources with less text than the
2026-09-24 capture, and source 7 was the real one. `daas.utah.gov`'s Ombudsman
Locations page has **removed its entire table of eleven regional long-term-care
ombudsman contacts** — region, name, phone and email for Cache/Rich/Box Elder,
Davis, Washington/Beaver/Garfield/Iron/Kane, Utah/Wasatch/Summit, Salt Lake,
San Juan, Sevier/Millard/Piute/Wayne/Sanpete/Juab, Carbon/Emery/Grand,
Duchesne/Daggett/Uintah, Tooele, and Weber/Morgan — leaving only a link to
contact the State Ombudsman. 66 lines to 55.

No published fact moves: this page quotes the **state** ombudsman (Alianne
Sipes, 385-222-1273, asipes@utah.gov) and the program's own office contact,
never the regional table, which is why fidelity passes. Recorded here rather
than on the page, and not queued, because nothing needs a decision — but it is
the kind of removal a later pass should not have to rediscover, and R432-150-20(6)(b)(iii)
requires a facility's own notice to carry "the name, address, and telephone
number of the state and local long term care ombudsman programs", so the state
publishing fewer local contacts is relevant context for that finding.

Source 3 also differed, trivially: `medicaid.utah.gov`'s link text lost the
phrase "opens in a new tab".

Gate: all checks pass, no reviewer placeholders — a checked-date move is not a
content change and needs no review statement. Not deployed.

## 2026-11-28 — nightly review: michigan, minnesota, mississippi, missouri, montana (scheduled)

Cursor at michigan. Portfolio routine's per-collection budget is 5 (wider
than this skill's own suggested 3), so all 5 were taken in one visit rather
than 3. RR recipe-exception check run first: 51 state pages (`states/README.md`
excluded), 60 recipe files — every published state page already has a
recipe, so the Room & Recourse recipe exception (building missing recipes)
does not apply; reviewed normally.

- michigan: CONFIRMED. Recipe capture (digest 508f3660fd67), 4 sources, zero
  failures md + html. Retained unchanged since 2026-09-13 (hash
  bb9c7d582cde5789), promoted. Checked date -> 2026-11-28.
- minnesota: DRIFT. Recipe capture (digest 58989314ea0a), 6 sources; source 3
  (mn.gov/ooltc/, the recipe's documented `chrome` transport) fetched through
  the Claude Browser pane and supplied, matching the standing packet's
  substantive text with less surrounding navigation markup trimmed. Checker
  failed 2 quotations on both pages: the § 144A.135(b) span ("...rules
  adopted by the Office of Administrative Hearings governing contested
  cases") and the MDH page's "Last Updated: 06/25/2026" footer date (now
  11/18/2026). Confirmed independently via a live Claude Browser pane fetch
  of revisor.mn.gov: § 144A.135's version list now shows "2026 144A.135
  Revisor Instruction 2025 c 39 art 2 s 68", and the statute text itself now
  reads "Court of Administrative Hearings" throughout — the same phrase the
  page's own editorial note (line 37) already quotes from the MDH appeals
  page and calls "not reconciled" against the statute's then-current
  wording. The two sources have evidently been reconciled by a legislative
  rename, not by an error in either source. Retained with result drift (hash
  04647c6027630923, not promoted); page not touched; checked date untouched.
  Queue: FA-Q-20261128-01 opened (drift).
- mississippi: UNREACHABLE (partial), worse than the prior pass. Recipe
  capture lost 6 of 7 sources. Sources 1 and 2
  (msdh.ms.gov/page/resources/119.pdf, the MSDH Chapter 45 PDF) now return a
  clean HTTP 404 by both curl and an independent Claude Browser pane fetch —
  a change from 2026-10-29, when the same URL answered a HEAD request with
  200 while every GET reset the connection; the document appears to have
  moved or been withdrawn rather than merely being hard to fetch tonight.
  Sources 3, 5, 6 and 7 (two medicaid.ms.gov Title 23 PDFs, each cited
  twice) timed out at 180 seconds on every curl attempt; a Claude Browser
  pane fetch of the Part 207 PDF confirmed the same host-side cause
  independently — Cloudflare's own 524 ("A timeout occurred"), the origin
  server not responding, not a block on this fetcher. This is the second
  consecutive unreachable pass for medicaid.ms.gov (also 2026-10-29); one
  more opens unreachable-repeated on its own. Source 4
  (mdhs.ms.gov/ombudsman/) captured cleanly. No capture retained (1 of 7
  sources), checked date untouched, page not modified. Queue: FA-Q-20261128-02
  opened (untraceable, for the msdh.ms.gov 404 only — the medicaid.ms.gov
  timeouts are logged here, not yet queued).
- missouri: CONFIRMED. Recipe capture (digest 9d0acc95d4b4), 3 sources, zero
  failures md + html. Retained a changed body (hash 60c3b42c64f20202),
  promoted — only a harmless reflow of unrelated page furniture on the DHSS
  ombudsman page (source 2); no quoted span moved. Checked date -> 2026-11-28.
- montana: CONFIRMED. Recipe capture (digest a5a560fac077), 6 sources;
  sources 2, 3, 4 and 6 (rules.mt.gov permalinks, the recipe's documented
  `chrome` transport — the platform serves no rule text to curl) fetched
  through the Claude Browser pane's `get_page_text`, trimmed of the
  platform's global footer per the recipe's own convention, and supplied.
  All four matched the recipe's recorded text exactly. Zero failures md +
  html. Retained a changed body (hash 1a5a025522cc9598), promoted — sources
  2-4 and 6 differ from the standing packet only in markup-to-text
  whitespace, not wording. Checked date -> 2026-11-28.

Cursor advanced: michigan -> nebraska (past montana, the fifth selected
unit — unreachable and drift pages advance the cursor the same as confirmed
ones).

sync-checked-dates.py: 4 derived dates corrected (table + json; missouri,
montana — michigan's and minnesota's/mississippi's non-dates were handled
per-state as each was retained). build-status.py: baseline 51/51, full
50/51 (pre-existing Hawaii backfill gap, unaffected by this pass).
check-live.py: 5 pages checked, nothing loaded from any other host.

Queue entries opened this pass (field-assembly-standard, committed
separately): FA-Q-20261128-01 (rr, minnesota, drift), FA-Q-20261128-02 (rr,
mississippi, untraceable).

Gate: not run; not deployed (scheduled pass).

## 2026-11-29 — nightly review: nebraska, nevada, new-hampshire, new-jersey, new-mexico (scheduled)

Cursor was `nebraska`; batch nebraska, nevada, new-hampshire, new-jersey,
new-mexico (wrapping not needed). Recipe count (60) exceeds published
state-page count (51), so the Room & Recourse recipe-backfill exception
does not apply this visit; reviewed normally.

- **nebraska: CONFIRMED.** Recipe capture (digest 27b925a0693b), 10
  sources, zero failures md + html. Retained unchanged since 2026-10-31,
  promoted. Checked date -> Nov 29, 2026.
- **nevada: UNREACHABLE (partial).** Sources 1-4 (leg.state.nv.us, NAC 449
  and NRS 449/449A) returned HTTP 503 on the recipe's documented curl
  transport; retried once, same result. Sources 5-9 captured cleanly. No
  alternate transport is documented for this host. First occurrence since
  this slug's last confirmation; fidelity not run against the incomplete
  evidence set, per routine. Nothing retained, checked date untouched.
- **new-hampshire: NOT REVIEWED THIS PASS.** Sources 4-6 (dhhs.nh.gov,
  the ombudsman and administrative-appeals pages) name the `chrome`
  transport the recipe records — CLAUDE.md confirms dhhs.nh.gov 403s to
  both curl and the session fetch tool, by design. Sources 1-3 captured
  cleanly via curl, but the evidence set is incomplete without 4-6, so
  fidelity was not run. Not treated as source-unreachable; this is the
  same chrome-only structural limit as licensure mobility's wyoming and
  alaska tonight, not exercised during an unattended pass. Nothing
  retained, checked date untouched.
- **new-jersey: CONFIRMED.** Recipe capture (digest 191d87d35358), 2
  sources, zero failures md + html. Retained a changed body (hash
  b99be73b4f07aed4), promoted — both source headers (titles, URLs)
  unchanged from the prior capture, no instrument-replacement signal.
  Checked date -> Nov 29, 2026.
- **new-mexico: UNREACHABLE (partial).** Sources 3-4 (hca.nm.gov Office
  of Fair Hearings FAQ and the Fair Hearing Request Form PDF) returned
  HTTP 404; sources 1, 2, 5, 6 captured cleanly. First occurrence since
  this slug's last confirmation (previously 6 of 6 clean); fidelity not
  run against the incomplete evidence set. Nothing retained, checked date
  untouched.

Cursor advanced: nebraska -> new-york (past new-mexico, the fifth selected
unit, regardless of result).

sync-checked-dates.py: 4 derived dates corrected (table + json; nebraska
and new-jersey, the two confirmations). build-status.py: baseline 51/51,
full 50/51 (new-mexico's incomplete evidence this pass does not touch its
recorded full-depth status). check-live.py: 5 pages checked, nothing
loaded from any other host.

Queue: no entries opened or bumped this pass. Nevada's and new-mexico's
partial unreachability are each a first occurrence (not three
consecutive) and new-hampshire's chrome-only gap is a known structural
limit, not unreachability — none queued.

Gate: not run; not deployed (scheduled pass). Work requiring a human
session: new-hampshire needs an attended pass with a session browser for
its three dhhs.nh.gov sources.

## 2026-11-29 — attended: unreachable sources worked from this log (kentucky, nevada; new-mexico and mississippi scoped)

No rr entry was open in the queue; these four were below the threshold. Owner
approved the Kentucky and Nevada results this date.

- **nevada: CONFIRMED.** The 11-29 nightly 503s on leg.state.nv.us (sources
  1-4) were a passing outage. Recipe capture (digest dc167f8f2e6b), 9 of 9
  sources, zero failures md + html with nevada-packet-moved.txt. Retained
  unchanged since 2026-10-06-b, promoted. Checked date -> 2026-11-29.
- **kentucky: REBUILD, address moved.** Source 3, the DAIL Long-Term Care
  Ombudsman page, is a 404 at /agencies/dail/Pages/ltcomb.aspx by curl and in
  a browser (third occurrence: 10-27, 11-24, 11-29). The department's
  Division of Quality Living page lists it at
  /agencies/dail/dql/Pages/ltcomb.aspx. Recipe repointed (digest
  9c991118c4a6); 3 of 3 sources, zero failures md + html; no quotation
  changed. Source-map link and change-log entry updated, review pending.
  Retained as rebuild, promoted. Checked date 2026-10-01 -> 2026-11-29.
- **new-mexico: needs a rebuild.** hca.nm.gov was rebuilt; sources 3 and 4
  (the Office of Fair Hearings FAQ and the 2024 request-form PDF) are 404 by
  curl and in a browser. Replacements located: /get-help/fair-hearings, the
  FAQ list filtered to the Office of Fair Hearings, and a web form at
  /form/ofh-fair-hearing-request. Eleven quotations and the office contacts
  rest on the two gone sources.
- **mississippi: needs re-sourcing.** medicaid.ms.gov was rebuilt; the old
  Title 23 PDFs time out and the new Resources page links "Administrative
  Code" to the Secretary of State, which publishes Part 207
  (ACCode/00000234c.pdf) and Part 300 (ACCode/00000252c.pdf). A test repoint
  failed at the slice anchors and was reverted.

Gate: fails only on the review-pending line for kentucky. Not deployed.

## 2026-11-29 — attended rebuilds on owner approval: mississippi, new-mexico (publishers relocated)

- **mississippi: REBUILD, re-sourced.** Sources 3, 5, 6 and 7 (Title 23 Part
  207 Rules 2.20 and 2.8; Part 300 Rules 2.3-2.9 and 2.21) moved from the
  Division of Medicaid's own PDFs, which have timed out since 2026-10-29, to
  the Secretary of State's Administrative Code files (ACCode/00000234c.pdf,
  ACCode/00000252c.pdf). medicaid.ms.gov was rebuilt and its Resources page
  now links "Administrative Code" to the Secretary of State. One slice anchor
  adjusted (the chapter heading carries no "Part 207" prefix in the body).
  Recipe digest 99e4226ac738; 7 of 7 sources; zero failures md + html; no
  quotation changed. Source map and one prose date updated; checked date
  2026-10-04 -> 2026-11-29. Retained as rebuild, promoted.
- **new-mexico: REBUILD.** hca.nm.gov was rebuilt. Source 3 is now the FAQ
  list filtered to the Office of Fair Hearings, source 4 the web form that
  replaced the PDF request form, and source 7 (new) the Fair Hearings page.
  Recipe digest f6fd8a5b3b46; 7 of 7 sources; zero failures md + html. Real
  source movement, recorded in the page's change log: the office's
  self-description no longer mentions nursing home care; the request route
  is the web form or YES.NM.GOV, with email, fax and post stated for evidence
  only; one FAQ sentence reworded. The office phone is quoted as printed,
  with non-breaking hyphens, which PHONE_RE does not read; it verifies as a
  quotation. Checked date 2026-11-03 -> 2026-11-29. Retained as rebuild,
  promoted.

Both change-log entries carry review pending. Not deployed.

## 2026-12-01 — nightly review: new-york, north-carolina, north-dakota (scheduled)

Cursor was `new-york`; batch new-york, north-carolina, north-dakota
(wrapping not needed). Recipe count (63) exceeds published state-page
count (52), so the Room & Recourse recipe-backfill exception does not
apply this visit; reviewed normally.

- **new-york: CONFIRMED.** Recipe capture (digest 2578dffd9ed4), 6
  sources, zero failures md + html. Retained unchanged since 2026-10-08,
  promoted. Checked date -> Dec 1, 2026.
- **north-carolina: CONFIRMED.** Recipe capture (digest 62f09b26277f), 6
  sources, zero failures md + html. Retained a changed body (hash
  5d8dc2ede368c351), promoted — no source-header movement, no
  instrument-replacement signal. Checked date -> Dec 1, 2026.
- **north-dakota: CONFIRMED.** Recipe capture (digest 568a1c24876d), 6
  sources, zero failures md + html. Retained a changed body (hash
  2683304a688a6205), promoted — source 4 came back a few bytes shorter
  after whitespace collapse, spacing/extraction-only; no source-header
  movement. Checked date -> Dec 1, 2026.

Cursor advanced: new-york -> north-carolina -> north-dakota -> ohio (past
north-dakota, the third selected unit, regardless of result).

Gate: build-status.py run clean. Not deployed.

## 2026-12-03 — nightly review: ohio, oklahoma, oregon (scheduled)

Cursor was `ohio`; batch ohio, oklahoma, oregon (wrapping not needed).
Recipe count (63) exceeds published state-page count (52, including
README), so the Room & Recourse recipe-backfill exception does not apply
this visit; reviewed normally. None of the three carries an attended or
chrome-transport source.

- **ohio: CONFIRMED.** Recipe capture (digest 7feaef9993da), 7 sources,
  zero failures md + html. Retained unchanged since 2026-10-10, promoted.
  Checked date -> Dec 3, 2026.
- **oklahoma: CONFIRMED.** Recipe capture (digest 5f05ccef0701), 4 sources,
  zero failures md + html. Retained unchanged since 2026-09-18, promoted.
  Checked date -> Dec 3, 2026.
- **oregon: CONFIRMED.** Recipe capture (digest 411d9b92b896), 7 sources,
  zero failures md + html. Retained unchanged since 2026-10-11, promoted.
  Checked date -> Dec 3, 2026.

No source-header change beyond the retrieval date on any of the three; no
superseded-instrument signal.

Cursor advanced: ohio -> oklahoma -> oregon -> pennsylvania (past oregon,
the third selected unit, regardless of result).

Gate: build-status.py run clean. Not deployed.

## 2026-12-05 — nightly review: pennsylvania, rhode-island, south-carolina (scheduled)

Cursor stood at `pennsylvania`; batch pennsylvania, rhode-island,
south-carolina. None of the three carries an attended or chrome-transport
source; reviewed normally.

- **pennsylvania: CONFIRMED, retained changed body.** Recipe capture
  (digest e41d22209ad8), 6 sources, zero failures md + html. Retention
  reported sources 4 and 5 shorter than the previous capture by 4 and 4
  characters respectively (whitespace collapsed; the fetch differed too).
  Source headers identical to the standing packet apart from retrieval
  date -- no replacement signal. Checked date -> Dec 5, 2026.
- **rhode-island: CONFIRMED.** Recipe capture (digest 87d81ca11930), 11
  sources, zero failures md + html. Retained unchanged, promoted. Checked
  date -> Dec 5, 2026.
- **south-carolina: CONFIRMED.** Recipe capture (digest da788e39c404), 3
  sources, zero failures md + html. Retained unchanged, promoted. Checked
  date -> Dec 5, 2026.

No source-header change beyond the retrieval date on any of the three; no
superseded-instrument signal.

Cursor advanced: pennsylvania -> rhode-island -> south-carolina ->
south-dakota (past south-carolina, the third selected unit, regardless of
result).

Gate: build-status.py run (baseline 51/51, full 50/51, es 0/51 -- the
50/51 is a standing gap, not introduced by this pass, which touched none
of the pages outside this batch). Not deployed.

## 2026-12-06 (scheduled, portfolio-nightly-qc-review)

Cursor was south-dakota; selected south-dakota, tennessee, utah (3,
alphabetical rotation). texas, the fourth position in strict rotation, is
ATTENDED-ONLY (its one recipe source is marked attended) and was passed
over per FA-D-20261130-01; it does not count toward this pass's budget or
advance a separate cursor.

- **south-dakota: DRIFT.** Recipe capture (digest 634cc3da5d2b), 6
  sources. Source 4 (chrome) and source 5 (curl, now 403 to a browser
  user-agent) were both fetched through the session browser pane this
  pass per FA-D-20261130-01 and supplied back with `--supply`. Fidelity:
  1 failure md + html -- `QUOTE not in packet: 'Last Assured 11/20/2025'`.
  The source map quotes the Long-Term Care Ombudsman directory listing's
  self-reported "Last Assured" stamp as a dated fact; the fresh capture
  shows "11/17/2026" with every other field on the listing (address,
  phone, email, hours, eligibility) unchanged. Retained without
  promotion. Queue: FA-Q-20261206-01 opened (drift), asking whether this
  stamp should be treated as a routine/volatile date rather than flagged
  each time it ticks forward. Checked date untouched.
- **tennessee: CONFIRMED.** Recipe capture (digest 218e67906405), 4
  sources, zero failures md + html. Retained unchanged, promoted. Checked
  date -> Dec 6, 2026.
- **utah: CONFIRMED.** Recipe capture (digest a2562eef23d6), 12 sources,
  zero failures md + html. Retained unchanged, promoted. Checked date ->
  Dec 6, 2026.

No source-header change beyond the retrieval date on tennessee or utah; no
superseded-instrument signal.

Cursor advanced: south-dakota -> tennessee -> utah -> vermont (past utah,
the third selected unit, regardless of result; texas, skipped as
attended-only, is not where the cursor rests).

Gate: build-status.py run (baseline 51/51, full 50/51, es 0/51 -- the
50/51 is a standing gap, not introduced by this pass, which touched none
of the pages outside this batch). Not deployed.

## 2026-12-08 — nightly portfolio QC pass

- **vermont: CONFIRMED.** Recipe capture (digest 97fee5696430), 7
  sources, zero failures md + html. Retained, promoted (hash
  44f4b02656daeb01). Retain-packet noted two sources with slightly less
  text than the previous capture (source 5: 4332 -> 4306 chars; source 7:
  3791 -> 3783 chars), both flagged by the tool as "whitespace collapsed;
  the fetch differed too." Fidelity still returned zero failures on both
  surfaces, so no quotation lost its source; read as benign re-fetch
  variance, not a content change. Checked date -> Dec 8, 2026.
- **virginia: CONFIRMED.** Recipe capture (digest c974353f8613), 4
  sources, zero failures md + html. Retained, promoted (hash
  5f6ed25d2a183458). Retain-packet noted source 1 one character shorter
  (24427 -> 24426, whitespace collapsed); zero fidelity failures. Checked
  date -> Dec 8, 2026.
- **washington: CONFIRMED.** Recipe capture (digest 92618e36b910), 8
  sources, zero failures md + html. Unchanged since the capture retained
  2026-09-21-b (hash b93df384f0b0a349), promoted. Checked date -> Dec 8,
  2026.

No source-header change beyond the retrieval date on any of the three; no
superseded-instrument signal.

Cursor advanced: vermont -> virginia -> washington -> west-virginia (past
washington, the third selected unit).

Gate: build-status.py run (baseline 51/51, full 50/51, es 0/51 -- standing
gap, not introduced by this pass). Not deployed.

## 2026-12-10 — nightly review: west-virginia, wisconsin, wyoming, alabama, alaska (scheduled)

Cursor was at west-virginia. Recipe-exception check (compare state-page
count to recipe count in tools/recipes/): 52 published state pages (plus
federal), 63 recipe files on disk including supplements; exception does
not apply, ordinary QC pass. No ATTENDED-ONLY or BROWSER-READ page in this
batch (kansas, minnesota, montana, new-hampshire, south-dakota are
browser-read; texas is attended-only; none selected).

- **west-virginia — confirmed.** Fresh capture of all 5 sources (recipe
  ab565978ba2b, curl + textutil for the legacy .doc sources). Zero
  fidelity failures, markdown and HTML. Unchanged since 2026-10-18 (hash
  965718b0a8fabce8), promoted. Checked date advanced to 2026-12-10.
- **wisconsin — confirmed.** Fresh capture of all 3 sources (recipe
  8cc775743cea, curl). Zero fidelity failures, markdown and HTML. Text
  moved and was retained (hash 2be769dc1a0c171d) — fidelity already
  passed against the fresh capture before promotion. Checked date
  advanced to 2026-12-10.
- **wyoming — confirmed.** Fresh capture of all 7 sources (recipe
  22f532dbc2fe, curl). Zero fidelity failures, markdown and HTML.
  Unchanged since 2026-09-27 (hash 330bb290b3a43079), promoted. Checked
  date advanced to 2026-12-10.
- **alabama — confirmed.** Fresh capture of 2 main sources (recipe
  8736087ebf91). Supplement alabama-complaints refreshed (recipe
  b5a9d7cc11fd, text moved, retained, hash 6bf78ce60eca3df2). Supplement
  alabama-rule (admincode.legislature.state.al.us GraphQL endpoint, 4
  sources) failed capture entirely with HTTP 403 on all four — no
  alternate transport is documented for it; the standing alabama-rule
  packet stands unchanged, and fidelity against the full evidence set
  (main + complaints + repealed [NO-RECIPE, standing] + rule [standing])
  returned zero failures both before and after promoting the refreshed
  pieces. First occurrence of this failure on file for alabama-rule — not
  queued. Checked date advanced to 2026-12-10.
- **alaska — UNREACHABLE (partial).** Sources 1-4 (all four
  www.akleg.gov/basis/aac.asp BASIS queries) failed with HTTP 403; the
  other 4 sources (health.alaska.gov, akoltco.org) captured cleanly. No
  alternate transport is documented for the BASIS endpoint. Diagnostic
  fidelity run against the incomplete fresh capture showed 24 failures,
  all tracing to the four missing akleg.gov sources; the page still
  passes with zero failures against the standing packet, which is
  untouched. First occurrence on file for this host since the 2026-10-18
  all-clear — not queued (threshold is three consecutive). Checked date
  and standing packet left untouched.

sync-checked-dates.py corrected 8 derived dates (table + JSON for the four
confirmed states; alaska excluded since its date did not move).
build-status.py: 51/51 baseline, 50/51 full (North Dakota gap predates
this pass), unchanged. build-state-picker.py regenerated (51/51
published). Review cursor advanced to arizona. No queue entries opened.

Reviewer: scheduled pass (portfolio-nightly-qc-review), 2026-12-10. No
human review is claimed for this entry.

## 2026-12-12 — rotation pass: arizona, arkansas confirmed; california unreachable (3rd consecutive) (scheduled, portfolio-nightly-qc-review)

Cursor read at arizona; batch was arizona, arkansas, california (arizona
and the next two alphabetically). None of the three is browser-read or
attended-only at the page level.

- **arizona — confirmed.** Fresh capture of all 5 sources (recipe
  4bee96ede9a5, curl). Zero fidelity failures, markdown and HTML. Text
  moved (source 3, AHCCCS grievance page: a menu-category label renamed
  "Quality of Care Received" to "Quality, Access to Care, and
  Eligibility", and a transient Outlook-outage banner present on
  2026-11-15 is gone — neither is quoted on the page) and was retained
  (hash f4f8edb82945fea4), promoted. Checked date advanced to Dec 12,
  2026.
- **arkansas — confirmed.** Fresh capture of all 4 main sources (recipe
  6b3471c34a8f, curl); 1-character whitespace movement on sources 1-3,
  no fact affected. Supplement arkansas-dhs (humanservices.arkansas.gov,
  chrome transport per its recipe — the host still refuses curl with a
  bare nginx 403) re-captured this pass: the URL was loaded in the
  built-in browser pane, its body text taken and supplied via
  `--supply`, per FA-D-20261130-01. Zero fidelity failures against the
  full evidence set (main + refreshed dhs + standing medicaid
  supplement), markdown and HTML, both before and after promoting.
  Supplement arkansas-medicaid (a PDF requiring an owner-approved
  attended download) left standing, not attempted. Checked date advanced
  to Dec 12, 2026.
- **california — UNREACHABLE (7 of 9 sources; 3rd consecutive pass).**
  Recipe capture (recipe d54553fc0578) over curl, the recipe's own
  documented transport, run twice with identical results both times:
  sources 4 and 9 (leginfo.legislature.ca.gov) and 5-8
  (govt.westlaw.com/calregs) returned HTTP 403; source 2 (dhcs.ca.gov)
  failed with a `main` scope-selector miss. Only sources 1 (cdph.ca.gov)
  and 3 (aging.ca.gov) captured cleanly, both times. Diagnostic: curled
  sources 4 and 5 directly with and without `--http1.1` — both returned
  403 under both protocols, ruling out the HTTP/2-negotiation-refusal
  pattern CLAUDE.md documents for Arizona/Rhode Island (so the
  http_version fix proposed on 2026-10-20 would not resolve this). The
  standing packet (last confirmed 2026-09-24, all 9 sources) was checked
  unchanged and still passes with zero failures; nothing retained; checked
  date untouched. This is the third consecutive unreachable pass for
  california (2026-10-20, 2026-11-17, now 2026-12-12), meeting the
  three-consecutive threshold: queue entry FA-Q-20261212-02
  (unreachable-repeated) opened in field-assembly-standard. Partial
  capture preserved at tools/packets/review/california-2026-12-12.txt.

sync-checked-dates.py corrected 4 derived dates (table + JSON for arizona
and arkansas; california excluded, date unchanged). build-status.py:
51/51 baseline, 50/51 full (North Dakota gap predates this pass,
unchanged). build-state-picker.py regenerated (51/51 published). Review
cursor advanced past california to colorado. Queue entry opened:
FA-Q-20261212-02.

Reviewer: scheduled pass (portfolio-nightly-qc-review), 2026-12-12. No
human review is claimed for this entry.

## 2026-12-13 — rotation pass: colorado unreachable; connecticut, delaware confirmed (scheduled, portfolio-nightly-qc-review)

Cursor read at colorado; batch was colorado, connecticut, delaware (colorado
and the next two alphabetically). None of the three is browser-read or
attended-only at the page level (texas carries that status in this
collection and was not in this batch).

- **colorado — UNREACHABLE (1st pass).** Recipe capture (digest
  29dfd40e0168) attempted twice, five minutes apart, with identical results
  both times: sources 1-4 and 6 — all four addressed at
  www.sos.state.co.us/CCR/GenerateRulePdf.do, the Secretary of State's
  rule-PDF generator for both rules this page draws from — returned HTTP
  500 on every attempt; only source 5 (cdhs.colorado.gov, the Ombudsman
  page) captured cleanly both times. A direct curl to the GenerateRulePdf.do
  endpoint, with and without `--http1.1`, also returns 500, ruling out an
  HTTP/2-negotiation refusal of the kind recorded for Arizona and Rhode
  Island. This reads as a host-side failure on the generator itself, not a
  fact about either rule's text. The standing packet (last rebuilt
  2026-11-27, following that date's drift) was not re-verified and is left
  standing; nothing retained, checked date untouched. No prior "unreachable"
  result stands in colorado's retention manifest, so this is the first such
  pass and the three-consecutive threshold for an `unreachable-repeated`
  queue entry is not met.
- **connecticut — CONFIRMED.** Recipe capture (digest 5f9a18903066), 4
  sources, no supplements. Zero fidelity failures, markdown and HTML.
  Retained — unchanged since 2026-09-17.txt (hash 71b82a37828a13ea).
  Promoted. Checked date -> 2026-12-13.
- **delaware — CONFIRMED.** Recipe capture (digest f5369fe37370), 4 sources,
  no supplements. Zero fidelity failures, markdown and HTML. Retained (hash
  6b2b3df9c8866025); source 2 (the DHCQ contact page) lost one character of
  whitespace against the prior capture, cosmetic, no fact affected. Promoted.
  Checked date -> 2026-12-13.

Source headers moved only in retrieval dates on connecticut and delaware;
nothing reads as instrument replacement. No `superseded` entry warranted.

Cursor advanced: colorado -> district-of-columbia (past delaware, the third
selected unit; colorado's unreachable result does not hold the cursor back).

sync-checked-dates.py: 4 derived dates corrected (table + json, connecticut
and delaware). build-status.py: baseline 51/51, full 50/51 (pre-existing
gap, unaffected). No queue entries opened.

Reviewer: scheduled pass (portfolio-nightly-qc-review), 2026-12-13. No human
review is claimed for this entry.

## 2026-12-15 — rotation pass: district-of-columbia, federal, florida, georgia confirmed; hawaii unreachable (scheduled)

Cursor read at district-of-columbia; batch was district-of-columbia,
federal, florida, georgia and hawaii (five, normal budget). None of the
five is attended-only (texas) or browser-read (kansas, minnesota, montana,
new-hampshire, south-dakota) in this collection.

- **district-of-columbia — CONFIRMED.** Recipe capture (digest
  f6b61c9f4ef7), 12 sources, plus the -bedhold supplement (unrefreshable,
  carried forward unchanged). Zero fidelity failures, markdown and HTML,
  against the full evidence set. Retained — source 6 lost 24
  whitespace-collapsed characters against the prior capture (page-template
  movement, not a quotation change — fidelity verifies cleanly). Promoted.
  Checked date -> 2026-12-15.
- **federal — CONFIRMED.** Recipe capture (digest 3994bd0f5431), 3 sources
  (eCFR versioner + CMS SOM), plus the -scope supplement. Zero fidelity
  failures, markdown and HTML, against the full evidence set. Retained —
  unchanged since 2026-11-19.txt (hash f3037e38f27d04c3). Promoted. Checked
  date -> 2026-12-15.
- **florida — CONFIRMED.** Recipe capture (digest 63c0a1b05d45), 6 sources,
  no supplements. Zero fidelity failures, markdown and HTML. Retained —
  source 4 lost 26 whitespace-collapsed characters against the prior
  capture (page-template movement, not a quotation change). Promoted.
  Checked date -> 2026-12-15.
- **georgia — CONFIRMED, after a transient transport failure.** First
  capture attempt: source 1 (rules.sos.ga.gov, the operative 111-8-50
  rule) returned "429 Too Many Requests" from the host's own nginx, which
  the extractor read as the source's body — producing 39 QUOTE failures on
  both files, all traceable to source 1's real text being absent. A
  same-transport retry a few seconds later returned the real rule text
  cleanly (confirmed by reading the retried capture's source 1 body before
  trusting it), and both files then returned zero fidelity failures.
  Classified as a transport fact, not drift, per the retry test: this was
  not logged as a finding. Recipe capture (digest 45c47b529b1d), 4 sources,
  no supplements. Retained — source 2 lost 52 whitespace-collapsed
  characters against the prior capture (cosmetic). Promoted. Checked date
  -> 2026-12-15.
- **hawaii — UNREACHABLE, third consecutive occurrence (2026-10-24,
  2026-11-21, 2026-12-15).** 3 of 5 sources captured (sources 1-3, including
  the unquotable scanned 11-94.2 PDF); source 4
  (medquest.hawaii.gov/.../grievance-appeals.html) again returned HTTP 403
  and source 5 (the same host's hearing-request-form PDF, a long jcr:content
  URL) again returned HTTP 404 — both confirmed reproducible on a
  same-pass retry under the recipe's documented curl + browser user-agent
  transport. No alternate transport is documented for either. No fidelity
  check run on the incomplete evidence set; nothing retained; checked date
  and standing packet untouched. Third-strike threshold reached — queue
  entry FA-Q-20261215-04 opened (`--kind unreachable-repeated`), handoff to
  rr-state-page.

Source headers moved only in retrieval dates on the four confirmed pages;
nothing reads as instrument replacement. No `superseded` entry warranted.

Cursor advanced: district-of-columbia -> federal -> florida -> georgia ->
hawaii -> idaho (past hawaii, the fifth selected unit; hawaii's
unreachable result does not hold the cursor back).

sync-checked-dates.py: 6 derived dates corrected (table + json;
district-of-columbia, florida, georgia — federal has no table/JSON row).
build-status.py: baseline 51/51, full 50/51 (pre-existing North Dakota
gap, unaffected by this pass). check-all.py: 104 pages across 52 states,
no unexplained failures. Queue entry opened: FA-Q-20261215-04
(unreachable-repeated, hawaii).

Reviewer: scheduled pass (portfolio-nightly-qc-review), 2026-12-15. No
human review is claimed for this entry.

## 2026-12-17 (nightly portfolio QC pass)

- idaho: CONFIRMED. Recipe capture (digest 0ca9f5dd1104), 7 sources, no
  supplements. Zero fidelity failures, md + html. Retained — promoted,
  hash e297908beb56f30d (sources 6-7 lost a few characters of whitespace
  against the prior capture; fidelity clean against the fresh body, so
  spacing/extraction-only). Checked date -> 2026-12-17 (md canonical,
  re-rendered, synced to table and JSON).
- illinois: CONFIRMED. Recipe capture (digest 28f20d3e7dc5), 3 sources, no
  supplements. Zero fidelity failures, md + html. Retained — promoted,
  hash 30b5136bde48131d (source 3 lost a few characters of whitespace;
  fidelity clean, spacing/extraction-only). Checked date -> 2026-12-17
  (md canonical, re-rendered, synced to table and JSON).
- indiana: CONFIRMED. Recipe capture (digest 00175a9654b0), 5 sources, no
  supplements. Zero fidelity failures, md + html. Retained — unchanged
  since 2026-11-22.txt (hash 957bc1ef0cbc492b). Checked date -> 2026-12-17
  (md canonical, re-rendered, synced to table and JSON).

Source headers moved only in retrieval dates across all three; nothing
reads as instrument replacement. No `superseded` entry warranted.

Cursor advanced: idaho -> illinois -> indiana -> iowa (past indiana, the
third selected unit).

sync-checked-dates.py: 6 derived dates corrected (table + json, all
three). build-status.py: baseline 51/51, full 50/51 (pre-existing North
Dakota gap, unaffected by this pass). No queue entries opened. Not
deployed.

Reviewer: scheduled pass (portfolio-nightly-qc-review), 2026-12-17. No
human review is claimed for this entry.

## 2026-12-19 — nightly review: iowa, kansas, kentucky, louisiana, maine confirmed (scheduled)

Cursor stood at `iowa`; batch took iowa, kansas, kentucky, louisiana and
maine.

- iowa: CONFIRMED. Recipe capture (digest db5675492fce), 3 sources, no
  supplements. Zero fidelity failures, md + html. Retained — source 2 one
  character shorter than the previous capture (whitespace collapsed; the
  fetch differed too). Source headers identical — no replacement signal.
  Checked date -> 2026-12-19 (md canonical, re-rendered, synced to table
  and JSON).
- kansas: CONFIRMED. Recipe capture (digest 405261adf039), 3 sources, 1
  supplement (`kansas-packet-kancare.txt`). Source 3 (ombudsman.ks.gov's
  Involuntary Discharge page, `chrome` transport, HTTP 403 to every curl
  variant) was read in the browser pane as `document.body.innerText`,
  unedited per the recipe's own notes, and supplied back to `capture.py`.
  Zero fidelity failures, md + html, checked against the fresh capture
  plus the supplement. Retained — source 1 somewhat shorter than the
  previous capture (whitespace collapsed). Source headers identical — no
  replacement signal. Checked date -> 2026-12-19 (md canonical,
  re-rendered, synced to table and JSON).
- kentucky: CONFIRMED. Recipe capture (digest 9c991118c4a6), 3 sources,
  no supplements. Zero fidelity failures, md + html. Retained — unchanged
  since 2026-11-29.txt (hash 34ee1ddcba572f14). Checked date -> 2026-12-19
  (md canonical, re-rendered, synced to table and JSON).
- louisiana: CONFIRMED. Recipe capture (digest 733a555d0a54), 4 sources,
  no supplements. Zero fidelity failures, md + html. Retained — source 2
  somewhat shorter than the previous capture (whitespace collapsed).
  Source headers identical — no replacement signal. Checked date ->
  2026-12-19 (md canonical, re-rendered, synced to table and JSON).
- maine: CONFIRMED. Recipe capture (digest 0f83b9c046a2), 7 sources, no
  supplements. Zero fidelity failures, md + html. Retained — unchanged
  since the newest prior retained capture. Source headers identical —
  no replacement signal. Checked date -> 2026-12-19 (md canonical,
  re-rendered, synced to table and JSON).

Source headers moved only in retrieval dates across all five; nothing
reads as instrument replacement. No `superseded` entry warranted.

Cursor advanced: iowa -> kansas -> kentucky -> louisiana -> maine ->
maryland (past maine, the fifth selected unit).

sync-checked-dates.py: 10 derived dates corrected (table + json, all
five). build-status.py: baseline 51/51, full 50/51 (pre-existing North
Dakota gap, unaffected by this pass). build-state-picker.py: regenerated,
51/51 published on both pages. No queue entries opened. Not deployed.

Reviewer: scheduled pass (portfolio-nightly-qc-review), 2026-12-19. No
human review is claimed for this entry.

Attended-only / browser-read sweep (FA-D-20261130-01, all sources, not
only this pass's batch): kansas (reviewed above, now current), california
and hawaii (last checked Dec 15, 2026, not due) are current. Due (last
checked more than 7 days ago), none selected into tonight's batch: texas
(attended-only, last checked 2026-10-08), minnesota (browser-read,
2026-11-28), montana (browser-read, 2026-11-28), new-hampshire
(browser-read, 2026-11-01), south-dakota (browser-read, 2026-12-06).
Flagged for a future pass or an attended session.

## 2026-12-20 — nightly review: maryland, massachusetts, michigan, minnesota, mississippi (scheduled, portfolio-nightly-qc-review)

Cursor stood at `maryland`; batch maryland, massachusetts, michigan,
minnesota, mississippi.

- **maryland — confirmed.** Recipe capture (digest 094cd75387b1), 6
  sources, zero failures md + html. Retained textual movement (retrieval
  dates only; no source-header movement). Checked date -> Dec 20, 2026.
- **massachusetts — confirmed, unchanged.** Recipe capture (digest
  f2c8a6194960), 3 sources + bedhold/regs supplements, zero failures md +
  html. Unchanged since 2026-11-27. Checked date -> Dec 20, 2026.
- **michigan — confirmed, unchanged.** Recipe capture (digest
  508f3660fd67), 4 sources, zero failures md + html. Unchanged since
  2026-09-13. Checked date -> Dec 20, 2026.
- **minnesota — confirmed, browser-read (FA-D-20261130-01).** Source 3
  (mn.gov Office of Ombudsman for Long-Term Care, behind a Radware
  challenge, transport `chrome`) loaded in the session's browser pane; its
  raw HTML saved to `tools/supplied/minnesota-source3.html` and supplied
  with `--supply 3=...`, matching the recipe's own documented transport.
  Recipe capture (digest 58989314ea0a), 6 sources, zero failures md +
  html. Retained changed body. Checked date -> Dec 20, 2026.
- **mississippi — confirmed, unchanged.** Recipe capture (digest
  99e4226ac738), 7 sources, zero failures md + html. Source 4
  (mdhs.ms.gov Ombudsman page) failed once with a connection reset and
  succeeded on a same-transport retry — a transient network fact, not a
  transport switch. Unchanged since 2026-11-29. Checked date -> Dec 20,
  2026.

All five pages re-rendered through `render-state.py`; derived date surfaces
synced via `sync-checked-dates.py` (10 corrections: table and JSON for all
five). `retain-packet.py --verify`: 0 failures across 264 manifest entries.
`check-all.py`: no unexplained failures. `build-status.py`: baseline
51/51, full 50/51 (pre-existing North Dakota gap, unaffected by this
pass). No queue entries opened.

Cursor advanced: maryland -> massachusetts -> michigan -> minnesota ->
mississippi -> missouri (past mississippi, the fifth selected page,
regardless of result).

Reviewer: scheduled pass (portfolio-nightly-qc-review), 2026-12-20. No
human review is claimed for this entry.

Attended-only / browser-read sweep (FA-D-20261130-01, all sources, not
only this pass's batch): california and hawaii (last checked Dec 15,
2026), kansas (Dec 19, 2026) and minnesota (reviewed above, now current)
are current, not due. Due (last checked more than 7 days ago), none
selected into tonight's batch: montana (browser-read, last checked
2026-11-28), new-hampshire (browser-read, 2026-11-01), south-dakota
(browser-read, 2026-12-06), texas (attended-only, 2026-10-08). Flagged for
a future pass or an attended session.

## 2026-12-22 (nightly review, portfolio-nightly-qc-review)

- **missouri — confirmed, unchanged.** Recipe capture (digest 9d0acc95d4b4),
  3 sources, zero failures md + html. Checked date -> Dec 22, 2026.
- **montana — confirmed, unchanged (browser-read).** Recipe capture (digest
  a5a560fac077), 6 sources: sources 1 and 5 by curl, sources 2, 3, 4 and 6
  (rules.mt.gov) read in the browser pane via get_page_text and supplied
  back with `--supply`, per FA-D-20261130-01. Effective dates on all four
  rules.mt.gov rules unchanged from the standing packet (09/24/2022,
  06/30/2000, 03/27/2015, 02/11/2000). Zero failures md + html. Checked
  date -> Dec 22, 2026.
- **nebraska — confirmed, unchanged.** Recipe capture (digest 27b925a0693b),
  10 sources, zero failures md + html. Checked date -> Dec 22, 2026.

All three pages re-rendered through `render-state.py`; derived date
surfaces synced via `sync-checked-dates.py` (6 corrections: table and JSON
for missouri, montana, nebraska). `check-all.py`: no unexplained failures.
`build-status.py`: baseline 51/51, full 50/51 (pre-existing North Dakota
gap, unaffected by this pass). No queue entries opened.

Cursor advanced: missouri -> montana -> nebraska -> nevada (past nebraska,
the third selected page, regardless of result).

Reviewer: scheduled pass (portfolio-nightly-qc-review), 2026-12-22. No
human review is claimed for this entry.

Attended-only / browser-read sweep (FA-D-20261130-01, all sources, not
only this pass's batch): california and hawaii (last checked Dec 15,
2026), kansas (Dec 19, 2026), minnesota (Dec 20, 2026), and montana
(reviewed above, now current) are current, not due. Due (last checked
more than 7 days ago), none selected into tonight's batch: new-hampshire
(browser-read, 2026-11-01), south-dakota (browser-read, 2026-12-06),
texas (attended-only, 2026-10-08). Flagged for a future pass or an
attended session.

## 2026-12-24 — nightly review: nevada, new-jersey, new-york confirmed; new-hampshire drift (browser-read); new-mexico unreachable (partial) (scheduled, portfolio-nightly-qc-review)

Cursor stood at `nevada`; batch nevada, new-hampshire, new-jersey,
new-mexico, new-york.

- **nevada — confirmed, unchanged.** Recipe capture (digest dc167f8f2e6b),
  9 sources, zero failures md + html (supplement
  `tools/packets/nevada-packet-moved.txt` included). Unchanged since
  2026-10-06-b. Checked date -> Dec 24, 2026.
- **new-hampshire — DRIFT (browser-read, FA-D-20261130-01).** Recipe
  capture (digest 55e50782350a), 9 sources: sources 4, 5 and 6
  (www.dhhs.nh.gov) are chrome sources, read in the browser pane via
  `document.querySelector('main').innerText` and each verified
  byte-exact against an in-page `crypto.subtle.digest` SHA-256 before
  being supplied back with `--supply`. Fidelity failed md + html:
  `ADDRESS not in packet: 129 pleasant street`. The Long-Term Care
  Ombudsman's mailing address (sources 4 and 5, independently, agree)
  now reads "Brown Building, 17 Ash Street, Concord, NH 03301" in place
  of the standing packet's "Brown Building, 129 Pleasant Street, Concord,
  NH 03301"; email, phones and fax unchanged, and the Administrative
  Appeals Unit's separate address (source 6) is unchanged. Retained as
  drift (hash 3f7b430db13c5f09), not promoted. Checked date untouched.
  Queue entry FA-Q-20261224-06 opened.
- **new-jersey — confirmed.** Recipe capture (digest 191d87d35358), 2
  sources, zero failures md + html. Retained — body changed, no quoted
  fact moved. Checked date -> Dec 24, 2026.
- **new-mexico — UNREACHABLE (partial).** Sources 1-2 (srca.nm.gov, the
  two NMAC regulation citations) returned HTTP 403 on two attempts;
  sources 3-7 (hca.nm.gov, aging.nm.gov) captured cleanly. No alternate
  transport is documented for srca.nm.gov in the recipe or CLAUDE.md.
  First occurrence for these two sources since this slug's last
  confirmation (2026-11-03) and rebuild (2026-11-29, unrelated
  hca.nm.gov sources). Fidelity not run against the incomplete evidence
  set. Nothing retained, checked date untouched.
- **new-york — confirmed, unchanged.** Recipe capture (digest
  2578dffd9ed4), 6 sources, zero failures md + html. Unchanged since
  2026-10-08. Checked date -> Dec 24, 2026.

Nevada, new-jersey and new-york re-rendered through `render-state.py`;
derived date surfaces synced via `sync-checked-dates.py` (6 corrections:
all three on both the table and JSON surfaces). New-hampshire and
new-mexico left unmodified. Queue entry opened this pass:
FA-Q-20261224-06 (new-hampshire, drift).

Cursor advanced: nevada -> new-hampshire -> new-jersey -> new-mexico ->
new-york -> north-carolina (past new-york, the fifth selected page,
regardless of result).

Reviewer: scheduled pass (portfolio-nightly-qc-review), 2026-12-24. No
human review is claimed for this entry.

Attended-only / browser-read sweep (FA-D-20261130-01, all sources, not
only this pass's batch): kansas (Dec 19, 2026), minnesota (Dec 20, 2026),
montana (Dec 22, 2026), and new-hampshire (reviewed above, now current)
are current, not due. Due (last checked more than 7 days ago), none
selected into tonight's batch: california and hawaii (attended-only,
Dec 15, 2026), south-dakota (browser-read, Dec 6, 2026), texas
(attended-only, Oct 8, 2026). Flagged for a future pass or an attended
session.

2026-12-26 — portfolio-nightly-qc-review. Rotation (FA-D-20261125-02
snippet): this pass starts at gathered work; the alphabetical cursor for
this repo was at north-carolina. Selected five pages (the global budget,
matching the prior pass's precedent rather than the skill's own
page-plus-two default of three): north-carolina, north-dakota, ohio,
oklahoma, oregon.

north-carolina: CONFIRMED. All 7 recipe sources re-captured (recipe
7abcaacf593e), source text moved; no quoted content affected. Zero
fidelity failures, retained and promoted.

north-dakota: UNREACHABLE. capture.py aborted on source 5 (Long Term Care
Ombudsman Program directory listing, ndcarechoice.hhs.nd.gov) — the slice
anchor "Long Term Care Ombudsman Program (North Dakota)..." matched zero
times. A direct curl of the URL (browser user-agent, same as the recipe)
confirms why: the Joomla-based directory this recipe was built against
has been replaced wholesale by a WellSky Resource Directory Angular SPA
(served from a `/nd-rdv2/` base with `main-*.js`/`polyfills-*.js` bundles
and no server-rendered content or visible JSON API in the static HTML).
The old query-string resource address (id=4769615,
search_history_id=267327296) almost certainly no longer resolves to
anything on the new platform. No output was written for any of this
page's 7 sources because capture.py aborts the whole capture rather than
writing a partial packet; nothing was retained and the checked date was
not changed. This is a platform-migration finding, not a one-off
transport hiccup, and finding the new platform's equivalent listing is
successor-page research this pass does not perform. First occurrence of
this specific failure; not yet queued (one unreachable pass is log
material per the skill; three consecutive would open
unreachable-repeated).

ohio: CONFIRMED. All 7 recipe sources re-captured (recipe 7feaef9993da),
unchanged since the 2026-10-10 standing capture. Zero fidelity failures,
retained and promoted.

oklahoma: CONFIRMED. All 4 recipe sources re-captured (recipe
5f05ccef0701), unchanged since the 2026-09-18 standing capture. Zero
fidelity failures, retained and promoted.

oregon: CONFIRMED. All 7 recipe sources re-captured (recipe 411d9b92b896),
unchanged since the 2026-10-11 standing capture. Zero fidelity failures,
retained and promoted.

Derived date surfaces synced via `sync-checked-dates.py` (4 corrections
each pass covering north-carolina/ohio and oklahoma/oregon separately, 8
total, on both the table and JSON surfaces). north-dakota left
unmodified. No queue entry opened this pass.

Cursor advanced: north-carolina -> north-dakota -> ohio -> oklahoma ->
oregon -> pennsylvania (past oregon, the fifth selected page, regardless
of result).

Reviewer: scheduled pass (portfolio-nightly-qc-review), 2026-12-26. No
human review is claimed for this entry.

## 2026-12-27 (scheduled nightly QC)

pennsylvania: CONFIRMED. All 6 recipe sources re-captured (recipe
e41d22209ad8), unchanged since the 2026-12-05 standing capture. Zero
fidelity failures, retained and promoted.

rhode-island: CONFIRMED. All 11 recipe sources re-captured (recipe
87d81ca11930). Zero fidelity failures. Sources 7-8 (sitewide alert/
announcement banner text, unrelated to the page's cited content) showed
less text than the prior capture — compared source-by-source: the lost
text is a rotating "Agency Announcements" banner (a Medicaid work-
requirements notice and a Medicare Open Enrollment notice), not any fact
this page quotes. Retained and promoted.

south-carolina: CONFIRMED. All 3 recipe sources re-captured (recipe
da788e39c404), textual movement retained, zero fidelity failures,
retained and promoted.

south-dakota: CONFIRMED (BROWSER-READ, FA-D-20261130-01). Source 4
(dhs.sd.gov Ombudsman Program) needs the chrome transport per its recipe;
capture.py stopped on it as designed. Loaded the one named URL in the
browser pane, took `document.querySelector('main').innerText` as the
recipe's notes specify, and handed it back via `--supply 4=<path>`. All
6 sources then verified with zero fidelity failures against both
states/south-dakota.md and site/states/south-dakota.html. Retained and
promoted.

tennessee: CONFIRMED. All 4 recipe sources re-captured (recipe
218e67906405), unchanged, zero fidelity failures, retained and promoted.

Checked dates updated to 2026-12-27 for all five pages; pages re-rendered
from Markdown; derived dates synced (sync-checked-dates.py: 10 date(s)
corrected, table and JSON surfaces); STATUS.md rebuilt (baseline 51/51,
full 50/51). No queue entry opened this pass.

Cursor advanced: pennsylvania -> rhode-island -> south-carolina ->
south-dakota -> tennessee -> texas (past tennessee, the fifth selected
page, regardless of result).

Browser-read pages due (last checked more than 7 days ago, per
FA-D-20261130-01): kansas (last checked Dec 19, 2026), new-hampshire
(last checked Nov 1, 2026). minnesota (Dec 20, 2026) and montana
(Dec 22, 2026) are not yet due.

Reviewer: scheduled pass (portfolio-nightly-qc-review), 2026-12-27. No
human review is claimed for this entry.

## 2026-12-29 (scheduled nightly QC)

Cursor stood at texas. texas: ATTENDED-ONLY — source 1 (the hhs.texas.gov
PL2022-25 PDF) is marked attended, which classifies the whole page
attended-only per FA-D-20261130-01; passed over, not counted toward the
budget, no capture attempted. Took the next page instead.

utah: CONFIRMED. All 12 recipe sources re-captured (recipe a2562eef23d6),
zero fidelity failures. Retained — body changed (sources 3, 4, 6, 7: a
few dozen whitespace-collapsed characters each, less text than the prior
capture). Source headers identical except retrieved date; no new title,
number or effective date — no replacement signal. Promoted.

vermont: CONFIRMED. All 7 recipe sources re-captured (recipe 97fee5696430),
zero fidelity failures. Retained — body changed, no header movement.
Promoted.

virginia: CONFIRMED. All 4 recipe sources re-captured (recipe c974353f8613),
zero fidelity failures. Retained — body changed, no header movement.
Promoted.

washington: CONFIRMED. All 8 recipe sources re-captured (recipe
92618e36b910), unchanged, zero fidelity failures. Retained and promoted.

west-virginia: DRIFT. capture.py reported "SOURCE 4 failed: HTTP 404" for
the Long-Term Care Ombudsman Program page
(wvseniorservices.gov/StayingSafe/LongTermCareOmbudsmanProgram/tabid/81/Default.aspx).
10 failures (5 quotations, 3 phones, 1 address, 1 hostname), all tracing
to standing source 4 and nowhere else; sources 1, 2, 3 and 5 unchanged.
Retained without promotion (hash 01f8a31322114e4d). Page and checked date
untouched. Queue: FA-Q-20261229-02 opened (kind: drift).

Checked dates updated to 2026-12-29 for utah, vermont, virginia,
washington; pages re-rendered from Markdown; derived dates synced
(sync-checked-dates.py: 8 date(s) corrected); state picker regenerated
(51/51 published); STATUS.md rebuilt (baseline 51/51, full 50/51).

Cursor advanced: texas (skipped) -> utah -> vermont -> virginia ->
washington -> west-virginia -> wyoming (past west-virginia, the fifth
page reviewed, regardless of result).

Browser-read/attended-only pages due (last checked more than 7 days ago,
per FA-D-20261130-01): kansas (last checked Dec 19, 2026), new-hampshire
(last checked Nov 1, 2026), california (last checked Dec 15, 2026),
hawaii (last checked Dec 15, 2026), texas (last checked Oct 8, 2026,
attended-only), minnesota (last checked Dec 20, 2026). montana (Dec 22,
2026) and south-dakota (Dec 27, 2026) are not yet due.

Reviewer: scheduled pass (portfolio-nightly-qc-review), 2026-12-29. No
human review is claimed for this entry.

## 2026-12-31 (scheduled nightly QC)

wyoming: CONFIRMED. All 7 recipe sources re-captured (recipe 22f532dbc2fe),
unchanged, zero fidelity failures. Retained and promoted.

alabama: DRIFT. Source 1 (Alabama Department of Senior Services, Elder
Rights Guide for Older Alabamians, elderrightsguide.pdf) now 302-redirects
to alabamapublichealth.gov/404page.html, confirmed with two transports
(curl -L and a full Chrome user-agent). 3 new failures on top of this
page's existing, unrelated 62-failure baseline (STATUS.md's "full" column
has been unchecked for Alabama since before this pass; diffed explicitly
to isolate what is new). The three new failures are the Ombudsman program
description and its 1-800-AGELINE number, all tracing to source 1. Source
2 unchanged. Retained without promotion (hash 67b0dd6e7e5c1745). Page and
checked date untouched. Queue: FA-Q-20261231-06 opened (kind: drift).

alaska: CONFIRMED. All 8 recipe sources re-captured (recipe bd40de4590dd),
zero fidelity failures. Retained — body changed, no header movement.
Promoted.

arizona: CONFIRMED. All 5 recipe sources re-captured (recipe 4bee96ede9a5),
unchanged, zero fidelity failures. Retained and promoted.

arkansas: CONFIRMED. All 4 recipe sources re-captured (recipe
6b3471c34a8f), checked with its two supplements (arkansas-packet-dhs.txt,
arkansas-packet-medicaid.txt) in the evidence set, zero fidelity failures.
Retained — body changed, no header movement. Promoted.

Checked dates updated to 2026-12-31 for wyoming, alaska, arizona, arkansas;
pages re-rendered from Markdown; derived dates synced
(sync-checked-dates.py: 8 date(s) corrected); STATUS.md rebuilt (baseline
51/51, full 50/51 — Alabama unchanged, pre-existing).

Cursor advanced: wyoming -> alabama -> alaska -> arizona -> arkansas ->
california (past arkansas, the fifth page reviewed, regardless of result).

Browser-read/attended-only pages due (last checked more than 7 days ago,
per FA-D-20261130-01): california (Dec 15, 2026, attended-only), hawaii
(Dec 15, 2026, attended-only), kansas (Dec 19, 2026), minnesota (Dec 20,
2026), montana (Dec 22, 2026), new-hampshire (Nov 1, 2026), texas (Oct 8,
2026, attended-only). south-dakota (Dec 27, 2026) is not yet due. None of
the three fell in this pass's selected batch.

Reviewer: scheduled pass (portfolio-nightly-qc-review), 2026-12-31. No
human review is claimed for this entry.

## 2027-01-01 (review pass: california skipped; colorado, connecticut, delaware confirmed)

Cursor stood at `california`. Invoked via rr-state-review, not the scheduled
routine.

california: SKIPPED (attended-only; FA-D-20261130-01). Recipe
d54553fc0578 marks sources 2, 4, 5, 6, 7, 8, 9 "attended": true (resolved
2026-12-15 under FA-Q-20261212-02 — dhcs.ca.gov, leginfo.legislature.ca.gov
and govt.westlaw.com/calregs all refuse this fetcher). Per FA-D-20261130-01
an unattended pass passes over any page with an attended source rather than
attempting the browser pane (that path is reserved for "chrome"-transport
pages, which this recipe does not use), so sources 2 and 4-9 were not
re-attempted this pass. Source 1 (cdph.ca.gov, AFL-25-17) also failed under
its own recorded scope for the first time: the standing URL now 301-redirects
(curl -L, browser UA) to https://www.cdph.ca.gov/chcq/lcp/afl-25-17/, a
restructured, non-SharePoint template with no `#DeltaPlaceHolderMain`
element — the page moved and was rebuilt, not merely edited. Manually
confirmed the new page still carries the substance the standing page quotes
(the 30-day notice-contents list, the 483.15(c) citation), but no extraction
scope was substituted, per the rule against a different extraction reading
as a revision that never happened. This is the first occurrence for source 1
(not the third), so no queue entry; noted here as a transport finding for a
future rr-state-page session, per the portfolio queue spec's routing of
transport switches to the repo's own record rather than the portfolio queue.
Only source 3 (aging.ca.gov) captured cleanly. Partial capture retained as a
record only: tools/packets/review/california-2027-01-01.txt (not passed
through retain-packet.py — a 1-of-9-source capture asserts nothing about the
standing packet). Page and checked date (2026-12-15) untouched. No streak,
not counted toward this pass's three pages; colorado taken in its place so
the slot was kept.

colorado: CONFIRMED. All 6 recipe sources re-captured (recipe 29dfd40e0168),
zero fidelity failures md + html. Retained — body changed (hash
585e0464c444bf78): only non-substantive movement on source 5
(cdhs.colorado.gov), an extra "Ask" label beside the page's existing "Ask
CDHS" chat-widget button; no quoted content affected, confirmed by the
checker. Promoted. Checked date -> 2027-01-01.

connecticut: CONFIRMED, unchanged since 2026-09-17. All 4 recipe sources
re-captured (recipe 5f9a18903066), zero fidelity failures md + html. Hash
71b82a37828a13ea, matches the newest retained capture exactly; no new file
written. Promoted. Checked date -> 2027-01-01.

delaware: CONFIRMED, unchanged since 2026-12-13. All 4 recipe sources
re-captured (recipe f5369fe37370), zero fidelity failures md + html. Hash
6b2b3df9c8866025, matches the newest retained capture exactly; no new file
written. Promoted. Checked date -> 2027-01-01.

No source headers moved for any of the three reviewed pages (URLs, source
dates and titles identical to the standing packets).

Checked dates updated to 2027-01-01 for colorado, connecticut, delaware;
pages re-rendered from Markdown; derived dates synced
(sync-checked-dates.py: 6 date(s) corrected); state picker regenerated
(51/51 published); STATUS.md rebuilt (baseline 51/51, full 50/51 — Hawaii's
pre-existing capture-blocked accepted state, unchanged).

Cursor advanced: california (skipped, not counted) -> colorado ->
connecticut -> delaware -> district-of-columbia (past delaware, the third
page reviewed this pass).

Browser-read/attended-only pages due (last checked more than 7 days ago,
per FA-D-20261130-01): california (Dec 15, 2026, attended-only — see above),
hawaii (Dec 15, 2026, attended-only), kansas (Dec 19, 2026), minnesota
(Dec 20, 2026), montana (Dec 22, 2026), texas (Oct 8, 2026, attended-only).
new-hampshire (Dec 31, 2026) and south-dakota (Dec 27, 2026) are not yet
due. None of these fell in this pass's selected batch.

Reviewer: working session, 2027-01-01. No human review is claimed for this
entry.

## 2027-01-02 (full pass finished: 43 confirmed, 1 drift, 2 unreachable)

Records the rest of the full-collection pass started on 2027-01-01 (after the
colorado/connecticut/delaware entry above). That session was interrupted
before it logged or committed; the owner asked on 2027-01-02 for the review to
be finished.

Confirmed on 2027-01-01, zero fidelity failures md + html, re-run on
2027-01-02 against the promoted packets: district-of-columbia, federal,
florida, georgia, idaho, illinois, indiana, kansas, kentucky, louisiana,
maine, maryland, massachusetts, michigan, minnesota, mississippi, missouri,
montana, nebraska, nevada, new-jersey, new-york, north-carolina, ohio,
oklahoma, oregon, pennsylvania, rhode-island, south-carolina, tennessee, utah,
vermont, virginia, washington, wisconsin, wyoming. kansas, minnesota and
montana are browser-read.

Confirmed on 2027-01-02: alabama, alaska, arizona, arkansas, iowa. No source
header moved on any confirmed page in either half.

alabama: recipe source 1 (the Elder Rights Guide PDF, withdrawn and replaced
on 2026-12-31) is still in tools/recipes/alabama.json and now returns a 404
page, so capture.py exits 1. The two sources the standing packet names both
captured. The recipe needs the stale entry removed or replaced.

iowa: source 2 (hhs.iowa.gov) returned HTTP 403 to the recipe's browser user
agent and HTTP 200 to curl's default one; fetched that way and supplied by
hash, same extractor.

west-virginia: DRIFT. The Bureau rebuilt its ombudsman page; the source 4
slice no longer matches. Extracted without the slice: three quoted spans no
longer appear as written (straight apostrophe now curly; "1-800-834-0598" now
"(800) 834-0598"; one "Phone:" line now separate Office and Toll-free lines).
The numbers are the same. Retained without promotion; page and date untouched.
Queue: FA-Q-20270102-02.

new-mexico: UNREACHABLE (partial), second pass running. Sources 1-2
(srca.nm.gov) returned HTTP 403 to curl with browser and default user agents.

north-dakota: UNREACHABLE, second pass running. Source 5 (ombudsman directory
listing) slice matches nothing; the directory moved to a script-rendered
platform.

Not attempted: california, hawaii, texas (attended-only, FA-D-20261130-01;
last checked 2026-12-15, 2026-12-15, 2026-10-08). new-hampshire (2026-12-31)
and south-dakota (2026-12-27) have browser-read sources and were not yet due.

Cursor left at district-of-columbia. Reviewer: working session. No human
review is claimed for this entry.
