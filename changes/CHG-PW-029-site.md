# CHG-PW-029 — Site-wide data-refresh health line (published tree)

**Status:** DRAFT (branch `rfc/CHG-PW-029-health-line`; merge and deploy gated)
**Environment:** DEV — public site repository, cut from `origin/main` at `ce81d791ab282caac33b1690e406041d5d9fa3be`. Built from GrokForum/politicianwatch-sa `CHG-PW-029` at `19d40352309f77e4d272879262741b971c8f6242`. The data-refresh stamp is `2026-12-05T11:19:42+02:00` (last data publish), not a new deploy clock. Does not point at a production host. Merge and deploy stay gated until a named owner GO.
**Pre-change SHA:** `ce81d791ab282caac33b1690e406041d5d9fa3be`.
**Date:** 5 Dec 2026 (Africa/Johannesburg)

Rollback is git. The live site is unchanged until a named deploy GO.

## Goal

Carry the CHG-PW-029 health line in this published tree. Expected cadence is nightly (stale after 30 hours). A later nightly or other publish must leave `changes/` in place: rsync `--delete` must `--exclude changes/` (and licence files, `CNAME`, `README.md`, `.git`) and must not use `--delete-excluded`. `_config.yml` excludes `changes/` from Pages.

## What stays

Indexing off. CNAME untouched. No new tracker.

## Sign-off

Merge and deploy each need a named owner GO on a reviewed head.

## Follow-up (6 Dec 2026)

Owner ruling: leave the health-line script for now if use stays limited. Visitor-facing wording is: one self-hosted script that only shows how fresh the page is; it makes no network calls and sets no cookies or storage; the date shows without it. Tests in this repository fail if those limits do not hold. A later RFC will describe a server-side heartbeat that can retire the script.


## Follow-up (6 Dec 2026, wording typo)

The privacy sentence had a double period after "without it". It now uses a single period. Tests fail if the typo returns.

## Follow-up (6 Dec 2026, script pin)

Tests now pin the sha256 of `health-line.js` (`13b0de885e0c6d225c07789da19987e960b9334fb62203344ffebf167d85c7e4`) so any change to the script fails the tests.
Tests also require each `<time>` stamp in the published pages to be non-empty.
