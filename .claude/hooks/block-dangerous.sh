#!/bin/bash
# block-dangerous.sh — PreToolUse(Bash): block catastrophic recursive deletes.
# Fresh rebuild (2026-06-07), hardened after review-loop Phase 1.
#
# Scope (best-effort safety net, honest boundary): blocks a recursive `rm` whose target is
# root `/`, `/*`, the home dir itself (`~`, `$HOME`, with/without a trailing slash), or an
# unrecoverable system root (/usr /etc /var /bin /sbin /lib /System /Library and subpaths),
# plus any `rm --no-preserve-root`. It does NOT block recursive rm of arbitrary home subpaths
# (e.g. ~/code/foo) — too many are legitimate; that risk stays with the operator.
#
# Robustness: splits the command on shell separators and only inspects segments whose COMMAND
# is rm (optionally behind sudo/env/time/nice/... wrappers), so a safe `rm -rf ./dist && ls /`
# or `echo "...rm -rf /..."` is NOT falsely blocked. Tolerates quotes, trailing slashes, double
# slashes, and long-form --recursive; covers root/home/system-root targets.
set -uo pipefail

command -v jq >/dev/null 2>&1 || { echo "block-dangerous: jq not found — safety guard disabled" >&2; exit 0; }

INPUT=$(cat)
CMD=$(printf '%s' "$INPUT" | jq -r '.tool_input.command // empty')
[ -n "$CMD" ] || exit 0
HOME_RE=$(printf '%s' "$HOME" | tr -s '/' | sed 's/[][\\.^$*+?(){}|]/\\&/g')

# Inspect each command segment in isolation (split on ; | & and newlines).
# Best-effort net, NOT a shell parser. Documented limitations (operator is the ultimate guard):
#  - rm wrapped in `bash -c "..."`, `sh -c`, a subshell `(...)`, a brace group `{...}`, or
#    command substitution `$(...)` is not inspected.
#  - a command that merely passes the literal text "rm -rf <root>" as arguments to another
#    program — e.g. `echo "x; rm -rf /"`, `echo rm -rf /`, `time echo rm -rf /` — may
#    false-positive, as may a pathological quoted path like "/tmp/ /". rm is matched by text,
#    not by parsing, so these rare blocks err on the cautious side and are accepted.
while IFS= read -r seg || [ -n "$seg" ]; do
  # the segment's command must BE rm — optionally behind wrapper commands (sudo/env/time/...)
  # and their flags/operands. Detecting rm liberally is safe: the dangerous-target check below
  # is the real gate, so a non-dangerous rm (e.g. of ./dist) still passes.
  printf '%s' "$seg" | grep -qE '^[[:space:]]*((sudo|doas|env|time|nice|ionice|command|exec|xargs)[[:space:]]+([^[:space:]]+[[:space:]]+)*)?rm([[:space:]]|$)' || continue
  # --no-preserve-root on an rm is always catastrophic intent
  if printf '%s' "$seg" | grep -q -- '--no-preserve-root'; then
    echo "BLOCKED: 'rm --no-preserve-root' is not allowed ('$seg')." >&2
    exit 2
  fi
  # must be recursive: -r/-R inside a flag cluster, or long-form --recursive
  printf '%s' "$seg" | grep -qE '[[:space:]]-[A-Za-z]*[rR]|[[:space:]]--recursive([[:space:]]|=|$)' || continue
  # strip quotes and collapse repeated slashes so "/", '$HOME', and // resolve to bare root tokens
  bare=$(printf '%s' "$seg" | tr -d "\"'" | tr -s '/')
  if printf '%s' "$bare" | grep -qE "(^|[[:space:]])(/|/\*|~|~/|\\\$HOME|\\\$HOME/|\\\$\\{HOME\\}|\\\$\\{HOME\\}/|${HOME_RE}/?|/(usr|etc|var|bin|sbin|lib|System|Library)(/[^[:space:]]*)?)([[:space:]]|$)"; then
    echo "BLOCKED: destructive recursive rm targeting a root/home/system path ('$seg'). If intentional, run it yourself outside the agent." >&2
    exit 2
  fi
done < <(printf '%s' "$CMD" | tr ';|&\n' '\n')

exit 0
