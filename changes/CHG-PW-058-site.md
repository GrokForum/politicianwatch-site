# CHG-PW-058-site — Neutral wording in site repository files

**Date:** 30 December 2026

**Environment:** DEV

**Pre-change commit (rollback SHA):** bd6a1bd64bafe3a0b02f93fffe7fb15ac5682782

## Change

Use neutral wording in public text.

- README.md: neutral description of the site. The licence text is unchanged.
- changes/CHG-PW-029-site.md, changes/CHG-PW-030-site.md and changes/CHG-PW-031-site.md: retain each record under its existing name and preserve its historical facts in neutral wording, including thresholds, dates, licence details, publishing limits and rollback commits.
- COMMERCIAL.md: add the standard HTML page structure, the DRAFT banner and the robots noindex, nofollow meta to /COMMERCIAL.html. The licence text is unchanged.
- tests/test_health_line_limits.py: shorter module description. The test itself is unchanged.

## What stays

The wording of the generated pages and the licence terms remain unchanged. Repository settings remain unchanged and indexing remains off. COMMERCIAL.md is preserved by publishing. Git history is unchanged. Publishing preserves README.md, changes/ and tests/. The generated pages and _config.yml are updated by CHG-PW-057 in politicianwatch-sa.

## How to revert

Leave the pull request unmerged, or revert its commits with new forward commits.
