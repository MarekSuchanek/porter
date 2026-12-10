# 0004: The update feed is written once, after every platform uploads

**Status:** Accepted · **Date:** 2026-12-08 · **Plan:** [PLAN, Milestones M7](../../PLAN.md#milestones)

## Context

The installed app updates itself from `latest.json` on the latest GitHub release. In the
v0.1.0 release the three desktop jobs each merged their entries into `latest.json` at about
the same time: macOS failed with `already_exists`, Linux's entries were overwritten, and only
Windows was left.

## Decision

The desktop jobs upload their signed packages only (`includeUpdaterJson: false`). A final
`feed` job, after all of them, writes `latest.json` once from the packages on the release
with `scripts/updater-json.py`, using tag-specific URLs and the CHANGELOG notes. The same
script can repair a draft release by hand.

## Consequences

- The feed is complete or absent, never partial.
- The app jobs must never write `latest.json` again.
- A release takes one more job, and the feed appears only when every platform succeeded.

## Alternatives rejected

- Letting tauri-action merge the feed from each job: the jobs race, as v0.1.0 showed.
