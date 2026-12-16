# MADSC55 TV V2 — Operational status

## Run
```bash
python3 master.py --run
```

GitHub Actions runs the read-only audit twice daily. Reports are uploaded as a workflow artifact (not committed into the live playlist).

## Reports
- `turkish-tv-health.json`: live playlist network probes, responsive Turkish candidates, YouTube metadata, and sampled ffprobe codec checks.
- `assets-health.json`: EPG/logo HTTP reachability.
- `epg-integrity.json`: bounded XMLTV structural checks and programme counts.
- `logo-attribution.json`: source domains and unverified ownership.
- `master-summary.json`: consolidated results and verification limitations.

## Decoder coverage
The default `MADSC55_DECODER_SAMPLE=30` tests a rotating subset of responsive entries. For a **manual** full-sample run, set `MADSC55_DECODER_SAMPLE=1039` before `python3 master.py --run`. A full run may take hours, so it is **not** used in the 25-minute scheduled GitHub workflow. ffprobe stream identification does **not** prove continuous audio/video playback.

## Protection and outstanding verification
All audits are read-only against `MADSC55_TV_IBO_CALISANLAR_TEST.m3u8`. Master compares SHA-256 before and after. No candidate is automatically added to IBO or favorites. Remote HTTP responses, XMLTV validity and logo reachability do not establish playback continuity, channel mapping, or official logo ownership. Those require independent, per-channel evidence.

## Full decoder workflow
The GitHub Actions workflow `V2 Full Decoder Verification (manual, read-only)` uses `MADSC55_DECODER_SAMPLE=1039` and allows up to 180 minutes. It also runs automatically every Sunday at 02:15 UTC. To start immediately, use **Actions → V2 Full Decoder Verification → Run workflow**. It checks decodability for all *responsive* entries (not all entries if unreachable). Reports remain evidence of codec detection, not sustained playback or official logo provenance.


## Held stream-health dry-run (16 December 2026)

- Exact reviewed `stream-health-monitor.yml`: daily 05:23 UTC observations to obtain consecutive calendar days; Monday 05:23 UTC run evaluates the weekly report. No other scheduler, discovery, publishing, move or merge is enabled. Both jobs remain held unless the OWNER sets repository variable `STREAM_HEALTH_DRY_RUN_ENABLED=true`. No workflow dispatch, PR, push or publisher trigger.
- Before enabling, provision a **dedicated** S3 history bucket with versioning enabled, Object Lock COMPLIANCE default retention at least 365 days, no lifecycle rules, and narrowly scoped credentials that can read bucket configuration, conditionally create/read only `madsc55-stream-health-v1/*` objects and read exact versions/retention. No delete, overwrite, ACL, retention bypass or repository write grants. Allow `s3:ListBucket` only on the dedicated bucket with `s3:prefix` matching `madsc55-stream-health-v1/????-??-??.json` and `s3:max-keys` at most 1 (no general list). This is used only when an ordinary daily-key read returns AccessDenied/403: a successful empty exact-prefix response proves absence; existing or ambiguous results fail closed. The workflow never deletes or prunes history. Retention expiry is not a deletion schedule; the bucket must be maintained indefinitely by the OWNER.
- Repository variables: `STREAM_HEALTH_S3_BUCKET`, `STREAM_HEALTH_S3_REGION`. Repository secrets: `STREAM_HEALTH_S3_ACCESS_KEY`, `STREAM_HEALTH_S3_SECRET_KEY`, `STREAM_HEALTH_HISTORY_KEY` (independent unpredictable key at least 32 bytes). Do not place keys in files, chat, logs, artifacts or PRs. Credentials must not be shared with the probe job. No storage secret is assumed configured.
- The probe job consumes pinned existing exclusion evidence and validates all 22 canonical parts and the playlist digest before and after the observation. Incomplete archive access permits root-only diagnostic observations, never candidate generation or subresource decode. Missing scope, altered playlist, corrupted input or unsafe host fails closed. Reports contain only host, hash, sanitized category/name and observation outcomes; no full stream URLs.
- The archival job accepts the same MAIN scheduled run/attempt/commit only, conditionally creates one signed daily object with no overwrite, verifies exact version, compliance lock and readback. Missing configuration produces an explicit blocked receipt rather than claiming a durable day. Monday evaluation needs three consecutive authenticated archive-complete days and the same exact occurrence. Distinct working alternatives are not inferred from names. Without independent alternative verification, a clear failure is a manual decision. Restoration is a report only, and the ten-record guard remains.
- OWNER-local configuration preflight: with the five storage settings supplied securely in the process environment and `STREAM_HEALTH_DRY_RUN_ENABLED` unset/false, run `PYTHONPATH=v2:. python -m v2.stream_health_job storage-preflight`. It checks bucket policy configuration and current-date read/absence without writing, scanning, or counting a dry-run day; it does not prove conditional write/readback or archive acceptance. Never paste credentials into chat or shell history.
- Start the 14-day dry-run only after real storage and archive acceptance is verified. Repository variable remains unset/false until explicit OWNER activation. The move workflow is absent and refused by the security gate. Device acceptance and separate OWNER approval remain mandatory before any physical move, even after 14 days.
