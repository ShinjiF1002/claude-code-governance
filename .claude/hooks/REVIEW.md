# Hooks Review Sign-off — 2026-06-07

Post-implementation review (review-loop skill) of 4 fresh Claude Code hooks + their
`~/code/.claude/settings.json` registration.

**Status: CONVERGED.** Post-fix Codex round (round 3) returned **0 BLOCKER / 0 HIGH** outside
documented accepted-limitations. Claude breadth bookend re-validated structure + contract.

## Artifacts
- `block-dangerous.sh` (PreToolUse Bash) — heavily revised during review
- `boai-generated-guard.sh` (PreToolUse Edit|Write) — anchored + hardened during review
- `boai-lint-on-edit.sh` (PostToolUse Edit|Write) — clean from round 1, untouched
- ~~`active-recall.sh` (SessionStart)~~ — passed review, but **DROPPED 2026-06-07** post-review:
  a parallel audit + this session's own "silent at the ~/code hub" caveat both found it redundant
  with harness-native recall (system-reminder). Removed from disk + settings.json; `instructions/
  workflow.md §Active Recall` (harness-native) is the SSOT. Restore trivially if project-cwd recall is wanted.
- `settings.json` — clean (matchers, $CLAUDE_PROJECT_DIR, JSON) from round 1; SessionStart entry removed with active-recall

## Severity trend
| round | reviewer | BLOCKER | HIGH | MED | LOW/NIT | net action |
|---|---|---|---|---|---|---|
| 0 | Claude breadth (4-dim fan-out) | 1 | 2 | 3 | 4 | all on block-dangerous → full rewrite (anchored-segment) |
| 1 | Codex depth | 3¹ | — | — | — | 3 real false-positives fixed (--no-preserve-root scoping, `//`, segment anchoring); 3 wrapper-bypass down-adjudicated to documented limitations |
| 2 | Codex confirm | 1 | — | — | 1 | sudo operand-flag gap → wrapper-aware regex; doc bullet added |
| 3 | Codex confirm | 0 | 0 | 1² | — | **CONVERGED**; MED accepted as documented limitation |

¹ Codex labeled 6 findings BLOCKER; triaged against SSOT (best-effort net + ratified scope) →
3 were real false-positives (block legit work) and fixed; the rest were inherent regex-guard
limitations, documented not fixed.
² `time echo rm -rf /` style false-positive (literal "rm -rf /" as an argument behind a wrapper).
Codex classed it MED / not-a-regression; accepted + documented in the script header.

## What the review caught (highest value)
- **BLOCKER (round 0):** the first block-dangerous applied two independent greps over the whole
  command string → `rm -rf ./dist && ls /` and `echo "...rm -rf /..."` were falsely blocked.
  Fixed by per-segment, command-anchored matching.
- **False-negatives (rounds 1-2):** quoted/trailing-slash targets (`rm -rf "$HOME"`, `rm -rf '/'`,
  `rm -rf ~/`), `rm -rf //`, system roots, long-form `--recursive`, sudo/env/time wrappers with
  operand-taking flags. All now blocked.
- Final block-dangerous behavior matrix: **27 block / 19 allow, 0 wrong** (incl. all Codex repros).

## Accepted limitations (documented in block-dangerous.sh header — best-effort net, not a parser)
- rm wrapped in `bash -c`/`sh -c`/subshell/brace-group/`$(...)`/xargs-from-stdin is not inspected.
- a command passing literal text "rm -rf <root>" as an argument (e.g. `echo rm -rf /`) may
  false-positive; pathological quoted path `"/tmp/ /"` may false-positive. Rare; cautious side.
- block-dangerous does NOT block recursive rm of arbitrary home subpaths (e.g. `~/code/foo`) —
  too many are legitimate. Catches root / home-itself / system-roots only.
- NotebookEdit (`.ipynb`) is not covered by the Edit|Write guards (no notebooks in the project).

## Open decision for the user (not a defect — scope choice)
- Should block-dangerous expand beyond rm to other irreversible patterns it currently allows
  (`dd of=/dev/disk*`, `> /dev/disk*`, `find / -delete`)? Deferred as scope-expansion; zero-FP
  candidates exist if wanted. Default = keep rm-focused.

## Housekeeping
- Hook scripts + settings.json are **uncommitted** in `~/code` git. `format-on-edit.sh` /
  `distill-reminder.sh` remain retired (not part of the rebuilt set).
- External Codex pass: **yes** (3 rounds). Verification surface: standalone JSON-piped test
  harness `/tmp/test-bd.sh` (46 cases) + `bash -n` + settings jq-validation.
