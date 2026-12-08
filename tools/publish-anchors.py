#!/usr/bin/env python3
"""Publish this repository's anchor chain: copy anchors/ into site/anchors/.

The record standard says anyone can check that a capture existed by a date.
That needs the chain in a reader's hands, and until 2026-11-29 it sat only in
this repository. site/anchors/ is the published copy, served at /anchors/.

anchors/ stays where it is and stays the working chain: tools/anchor.py, the
nightly review, the OpenTimestamps upgrade routine and the portfolio
checkpoint all read and write it there, and none of them changes. This tool
only copies. It never writes to anchors/.

The published copy is allowed to trail. An append-only chain's earlier
entries are final, so a copy that stops a few entries short is still true;
/verify/ says so. Run this when the site is being deployed anyway (it is part
of publishing a change-record issue) and commit site/anchors/ with it.

What is copied: chain.jsonl, entries/, manifests/, ots/, tsa/ and README.md.
What is not: *.bak (debris from `ots upgrade`) and OS files. What the
manifests hash, the capture files under tools/packets/, is not published
here; /verify/ says how to ask for one.

Usage:
  python3 tools/publish-anchors.py          copy, then report
  python3 tools/publish-anchors.py --check  exit 1 if the published copy
                                            disagrees with anchors/

--check does not fail for a copy that is merely behind. It fails when the
published chain is not a prefix of the working chain, or a published entry or
manifest differs from its original: the two things that would mean the copy
says something the record does not.
"""
import shutil, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "anchors"
DST = ROOT / "site" / "anchors"
SKIP_SUFFIX = (".bak",)
SKIP_NAME = {".DS_Store"}

README_FALLBACK = """# External timestamp anchors

This directory holds independently verifiable proof that the capture files
behind this site existed, in exactly their current form, no later than the
anchor dates recorded here. The scheme, and the steps for checking it without
trusting this project, are described at /verify/ on this site.

- `chain.jsonl`: one line per anchor run, each carrying the hash of that
  run's manifest and the hash of the entry before it.
- `manifests/<id>.txt`: the SHA-256 of every anchored file at that run.
- `entries/<id>.json`: the chain entry as a file.
- `tsa/<id>-freetsa.tsr`, `tsa/<id>-digicert.tsr` and, from
  2026-12-08T125706Z, `tsa/<id>-sectigo.tsr`: replies from RFC 3161 timestamp
  authorities over the entry hash. A reply reading `Status: Rejected` is a
  refusal, not a timestamp.
- `ots/<id>.json.ots`: an OpenTimestamps proof committing the entry file to
  the Bitcoin blockchain.

Nothing here is ever edited. Mistakes are superseded by later runs.
"""


def wanted(p: Path) -> bool:
    return (p.is_file() and p.name not in SKIP_NAME
            and not p.name.endswith(SKIP_SUFFIX))


def copy():
    n = 0
    for p in sorted(SRC.rglob("*")):
        if not wanted(p):
            continue
        out = DST / p.relative_to(SRC)
        if out.exists() and out.read_bytes() == p.read_bytes():
            continue
        out.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(p, out)
        n += 1
    readme = DST / "README.md"
    if not (SRC / "README.md").exists() and not readme.exists():
        readme.write_text(README_FALLBACK, encoding="utf-8")
        n += 1
    return n


def check():
    problems = []
    src_chain = (SRC / "chain.jsonl").read_text(encoding="utf-8")
    dst_chain_path = DST / "chain.jsonl"
    if not dst_chain_path.exists():
        return ["site/anchors/chain.jsonl is missing: run python3 tools/publish-anchors.py"], 0, 0
    dst_chain = dst_chain_path.read_text(encoding="utf-8")
    if not src_chain.startswith(dst_chain):
        problems.append("site/anchors/chain.jsonl is not a prefix of anchors/chain.jsonl")
    for sub in ("entries", "manifests"):
        for p in sorted((DST / sub).glob("*")):
            orig = SRC / sub / p.name
            if not orig.exists():
                problems.append(f"site/anchors/{sub}/{p.name} has no original under anchors/")
            elif orig.read_bytes() != p.read_bytes():
                problems.append(f"site/anchors/{sub}/{p.name} differs from anchors/{sub}/{p.name}")
    for p in DST.rglob("*.bak"):
        problems.append(f"{p.relative_to(ROOT)} is upgrade debris and must not ship")
    return problems, len(dst_chain.splitlines()), len(src_chain.splitlines())


if __name__ == "__main__":
    if "--check" not in sys.argv:
        n = copy()
        print(f"copied {n} file(s) into site/anchors/")
    problems, published, working = check()
    if problems:
        print("\n".join(problems))
        sys.exit(1)
    behind = working - published
    print(f"site/anchors/ carries {published} of {working} chain entries"
          + (f" ({behind} behind; that is allowed)" if behind else ""))
