# External timestamp anchors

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
