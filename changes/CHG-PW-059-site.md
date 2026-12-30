# CHG-PW-059-site — Open pull requests for publishing branches

| Field | Value |
|---|---|
| Date (SAST) | 30 December 2026 |
| Type | Normal-medium |
| Environment | DEV |
| CIs affected | Pull-request check workflow, publishing pull-request workflow |
| Branch | dev/chg-pw-059-site-publisher-path |
| Pre-change commit (rollback SHA) | 305cd119e885a987696ee509aa84ee2e15c8b662 (main after #6) |

## Request

Allow this repository to make its pull-request check a required status check on main without blocking publishing from GrokForum/politicianwatch-sa.

## What changes

- .github/workflows/pr-check.yml: also runs on pushes to publish/* branches, so the check result is reported for the publishing commit even when the pull request from that branch is opened by a workflow token. The local-only file guard also rejects ENV.production, .envrc and .envrc.* files.
- .github/workflows/publish-pr.yml: on a push to publish/<run id>-<attempt>, opens a pull request from that branch to main if none is open. It has pull-requests: write and contents: read, and never merges, pushes or deploys.
- tests/test_pr_check.py and tests/test_publish_pr.py: tests for the triggers, the guard and the new workflow.
- changes/CHG-PW-059-site.md: this record.

## What stays

Published pages, change records and indexing settings are unchanged. Indexing stays off. The check stays read-only and never deploys.

## Temporary exception to the repository CI rule

One temporary exception to item 2 of the repository CI rule (the pull-request check is a required status check on main) covers GrokForum/politicianwatch-sa and GrokForum/politicianwatch-site together: the required check is not yet set on either repository, because direct pushes from the publisher and from the weekly data refresh would be blocked. The exception ends when CHG-PW-059 and this change land.

## Settings to apply after review and approval

No repository settings are changed by this pull request. After this change and CHG-PW-059 are on main, and after one publishing run has gone through a pull request:

- Actions settings: allow GitHub Actions to create pull requests (can_approve_pull_request_reviews: true). Default workflow permissions stay read.
- An active branch ruleset main-protection on the default branch with required status check pr-check / build-and-test from GitHub Actions (integration 15368), strict policy off, block force pushes, block deletion. No bypass actor for the publisher or any deploy key.
- Fork pull-request workflow approval: all_external_contributors.

## Merge order

Merge this change before CHG-PW-059 in GrokForum/politicianwatch-sa. If the publisher changed first, publishing would wait for a check that never runs and stop without updating main.

## How to revert

Leave the pull request unmerged, or revert its merge with a forward commit. If the required check is set at that time, remove it before reverting.
