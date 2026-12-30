# CHG-PW-029 — Site-wide data-refresh health line (published tree)

**Date:** 5 Dec 2026 (Africa/Johannesburg)
**Pre-change commit (rollback):** `ce81d791ab282caac33b1690e406041d5d9fa3be`
**Source:** GrokForum/politicianwatch-sa at `19d40352309f77e4d272879262741b971c8f6242`

This change was prepared in the development environment, in the public site repository, starting from its main branch at `ce81d791ab282caac33b1690e406041d5d9fa3be`. The data-refresh stamp was `2026-12-05T11:19:42+02:00` (last data publish), not a new deployment time. The preparation did not use a production host. The live site remained unchanged until publishing was specifically authorised. Merging and publishing each required separate authorisation of the exact version.

## Goal

Add the data-refresh health line to this published tree. The expected cadence was nightly, with the data marked stale after 30 hours. Later nightly or other publishing must leave `changes/` in place: rsync `--delete` must use `--exclude changes/` (and exclude licence files, `CNAME`, `README.md`, `.git`) and must not use `--delete-excluded`. `_config.yml` excludes `changes/` from the published website.

## What stayed unchanged

Indexing remained off. `CNAME` was untouched. No tracker was added.

## Follow-up (6 Dec 2026)

It was decided to keep the health-line script for the time being, provided its use remained limited. The visitor-facing wording is: one self-hosted script that only shows how fresh the page is; it makes no network calls and sets no cookies or storage; the date shows without it. Tests in this repository fail if those limits do not hold. A server-side heartbeat that could replace the script was noted as a possible future change.

## Follow-up (6 Dec 2026, wording typo)

The privacy sentence had a double period after "without it". It was corrected to a single period. Tests fail if the typo returns.

## Follow-up (6 Dec 2026, script pin)

Tests began to pin the sha256 of `health-line.js` (`13b0de885e0c6d225c07789da19987e960b9334fb62203344ffebf167d85c7e4`) so that any change to the script failed the tests.
Tests also required each `<time>` stamp in the published pages to be non-empty.

## Rollback

Git is the rollback. The previous site commit is `ce81d791ab282caac33b1690e406041d5d9fa3be`.
