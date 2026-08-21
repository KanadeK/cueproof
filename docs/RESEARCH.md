# Research and non-duplication record

Research was performed on 2026-08-21 using GitHub repository search and Exa web search, after a
read-only inventory of 141 existing local repositories. Developer tooling, repository/release
governance, local file auditors, parameter simulators, game tooling, Home Assistant tooling, and
Codex pets were treated as saturated local categories and excluded.

## User workflow evidence

- [Dramatics: Preparing for Success](https://dramatics.org/preparing-for-success/) identifies the
  preset list and shift plot as core tech-rehearsal documents and says the latter records every
  crew duty, scene move, costume change, and prop handoff.
- [Scene Changes Sheet](https://businessformspro.com/forms/scene-changes/) describes a master sheet
  containing source/destination, assigned person, trigger, and duration, from which individual crew
  run sheets are derived.
- [SMNetwork Show Survival Kit](https://smnetwork.org/forum/uploaded-forms/show-survival-kit/)
  shows practitioners combining scene breakdowns, prop tracking, presets, shift plots, and run
  sheets in large Excel workbooks.

These sources support a concrete gap: the documents exist, but their cross-sheet consistency and
deadline feasibility are still checked manually.

## Closest open-source projects

| Project | Current focus | Why CueProof is not the same product |
| --- | --- | --- |
| [Ontime](https://github.com/cpvalente/ontime) | Live-event clocks, rundowns, cueing, and team views | Does not prove item state or crew travel through scene shifts |
| [DigiScript](https://github.com/dreamteamprod/DigiScript) | Collaborative digital scripts and live cue management | Runs cues; it does not compile physical backstage moves |
| [Proprly](https://github.com/Meryldominguez/proprly) | Theatre inventory and production records | Tracks what a theatre owns, not whether tonight's shift is executable |
| [Manuscript Prop Tracker](https://github.com/loganpendragonmultiverse/manuscript-prop-tracker) | Object continuity through story milestones | Has no venue graph, crew capacity, deadlines, or generated run sheets |

GitHub exact-name searches for `cueproof` and phrase searches for theatre prop continuity, timed
stage movement, and run-sheet proof returned no equivalent repository. This is evidence from the
searched sample, not a claim that no adjacent project can exist.

## Rejected concepts

- MusicXML safe page-turn optimizer: rejected because LilyPond already has closely related optimal
  page-turn breaking based on note-free regions.
- Multi-dish cooking scheduler: rejected after finding active, closely related cooking schedulers.
- Furniture path planning, wire harness tooling, dance formation planning, gallery walls, PDF book
  imposition, and laboratory scheduling: rejected because mature or newly active projects already
  occupy their core behavior.
