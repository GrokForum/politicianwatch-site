# CHG-PW-031-site — Closed-use licence: revenue share or fixed fee

**Date:** 6 Dec 2026 (Africa/Johannesburg)
**Pre-change commit (rollback):** `3888b7a8110cf948f05cee3af8a72c600b4da7c1` (the main branch when this change started, 6 Dec 2026, Africa/Johannesburg)
**Repository:** https://github.com/GrokForum/politicianwatch-site

This was a documentation-only change, prepared in the development environment alongside the corresponding change in politicianwatch-sa. It did not point at a production host, database, mailbox or DNS. When this record was written, the change had not been merged. Merging required two unqualified positive assessments of the same exact version and a further specific authorisation.

## Decisions (6 Dec 2026, Africa/Johannesburg)

- 03:51: The revenue-share wording in `COMMERCIAL.md` was to be clarified.
- 04:15: The revenue share goes to the licensor (grokforum.site). The fixed-fee option, where revenue cannot be measured, is kept. The project is described as run without a profit motive. The open-licence sentence requires the attribution and notices those licences require; credit to grokforum.site remains required for closed use.

## Goal

State, in plain language, how a separate closed-use licence works, without limiting the AGPL-3.0 or CC BY-SA 4.0 rights that already allow commercial use on their own terms.

## Change

Files changed:

- `COMMERCIAL.md`
- this change record

[COMMERCIAL.md](../COMMERCIAL.md) was changed to say:

- the project is run without a profit motive
- the open licences already allow commercial use on their terms, with the attribution and notices those licences require, and this file does not limit those rights
- a closed or proprietary licence, outside those terms, is available only by written agreement
- any such agreement includes a share of revenue for the licensor (grokforum.site), or a fixed fee where revenue cannot be measured
- the rate is set in that written agreement, not in this file
- credit to grokforum.site is required
- requests go to privacy@grokforum.site

No percentage is stated. This is an offer of a separate licence, not a restriction on the open licences.

## What stayed unchanged

`LICENSE`, `LICENSE-DATA`, `README.md`, code, data, tests, workflows, indexing and `robots.txt` were untouched. Existing change records remained as history. Indexing stayed off. `changes/` was kept.

The README licence section already pointed to `COMMERCIAL.md` for closed or proprietary use and was left as it was.

## Verification

1. `COMMERCIAL.md` carries the clause above and does not set a rate.
2. The automated documentation and content checks report no findings on the changes.

## Rollback

Git is the rollback: leave the change unmerged, revert it, or restore `3888b7a8110cf948f05cee3af8a72c600b4da7c1`. No data, host or setting was changed.
