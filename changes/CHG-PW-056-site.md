# CHG-PW-056-site — Build and test pull requests from a fresh checkout

| Field | Value |
|---|---|
| Date (SAST) | 30 December 2026 |
| Type | Normal-medium |
| Environment | DEV |
| CIs affected | Pull-request workflow, repository ownership file, site publication exclusions |
| Branch | dev/chg-pw-056-site-pull-request-check |
| Pre-change commit (rollback SHA) | bd6a1bd64bafe3a0b02f93fffe7fb15ac5682782 |

## Request

Add a read-only build and test check for pull requests to main, and prepare repository protection.

## What changes

- .github/workflows/pr-check.yml: new check on pull requests to main and on manual dispatch. It checks out the repository without persisted credentials, fails on local-only files, runs the site tests with pinned packages, and verifies the manifest and indexing settings.
- .github/CODEOWNERS: GrokForum owns /.github/.
- _config.yml: exclude .github/ from the served site.
- manifest.json: update the checksum of _config.yml only.
- tests/test_pr_check.py: tests for the workflow, local-only file check, exclusions and indexing.
- changes/CHG-PW-056-site.md: this record.

## What stays

Profile data, page content and existing change records stay unchanged. Change records remain in the repository and are not published on the site. Indexing stays off: robots.txt disallows all paths, and every page carries noindex, nofollow and the DRAFT banner. The new workflow reads contents only, never deploys and uploads no artifacts.

## Repository settings

At the time of this change, main has no classic branch protection and no rulesets. Fork pull-request workflow approval is first_time_contributors. The default workflow token has read permission and cannot approve pull requests.

After this change reaches main and the check has run, the following repository settings are to be applied:

- An active branch ruleset named main-protection for the default branch: required status check pr-check / build-and-test from GitHub Actions (integration 15368), with no requirement that the branch be up to date; block force pushes and block deletion.
- Bypass for the repository administrator role, so that the existing administrative account can recover from a failed check. No pull-request approval requirement, because there is a single repository account.
- Fork pull-request workflow approval: all_external_contributors.
- Default workflow permissions remain read-only.

Read the settings back through the repository API to verify them.

## Risks

GitHub Pages serves main only. A branch or pull request does not change the served site; the repository itself is public, so its branches can be read on GitHub.

## Testing

Run the test suite, including tests that execute the local-only file check against clean and prohibited files, lint the workflow, and verify indexing settings. Results are recorded in the pull request.

## Implementation plan

Merge only after the required approval of the exact head. CHG-PW-055 in politicianwatch-sa preserves .github/ when publishing to this repository and should reach main first.

## How to revert

Leave the pull request unmerged, or revert its commits with a new forward commit. If the check has become required, remove or disable the main-protection ruleset first, then restore the previous fork approval policy first_time_contributors.

## Approval

Merging requires two independent passing reviews of the exact head commit.

## Seen, not touched

The scheduled publishing workflow pushes directly to main with a deploy key. A required status check on main will block those pushes unless publishing moves to pull requests or the deploy key is given an explicit bypass. Administrator bypass does not grant a bypass to a deploy key.
