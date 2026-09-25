#!/bin/bash
# Claude Code status line: dir · model · effort · context-left · 5h/1wk limit-left (color; all %=remaining, green=good)
input=$(cat)

model=$(echo "$input"  | jq -r '.model.display_name // "unknown"')
effort=$(echo "$input" | jq -r '.effort.level // "N/A"')
ctx=$(echo "$input"    | jq -r '.context_window.remaining_percentage // empty')
proj=$(echo "$input"   | jq -r '.workspace.project_dir // empty')
cwd=$(echo "$input"    | jq -r '.workspace.current_dir // .cwd // empty')
rl5=$(echo "$input"    | jq -r '.rate_limits?.five_hour?.used_percentage? // empty')
rl7=$(echo "$input"    | jq -r '.rate_limits?.seven_day?.used_percentage? // empty')

# --- ANSI colors ---
R=$'\033[0m'; B=$'\033[1m'; DIM=$'\033[2m'
CYAN=$'\033[36m'; GREEN=$'\033[32m'; YELLOW=$'\033[33m'; RED=$'\033[31m'; MAG=$'\033[35m'

# --- effort color by level ---
case "$effort" in
  low)            ec=$GREEN ;;
  medium)         ec=$CYAN ;;
  high|xhigh|max) ec=$MAG ;;
  *)              ec=$DIM ;;
esac

# --- directory segment: project root (~ abbreviated) › cwd relative to root ---
home_tilde() { case "$1" in "$HOME"*) printf '~%s' "${1#$HOME}";; *) printf '%s' "$1";; esac; }
if [ -n "$proj" ]; then
  proj_disp=$(home_tilde "$proj")
  if [ "$cwd" = "$proj" ] || [ -z "$cwd" ]; then
    rel="·"
  else
    rel="${cwd#$proj/}"                # cwd relative to project root
    [ "$rel" = "$cwd" ] && rel=$(home_tilde "$cwd")   # cwd outside root → show abbreviated abs path
  fi
  seg_dir="${DIM}${proj_disp} ›${R} ${YELLOW}${rel}${R}"
elif [ -n "$cwd" ]; then
  seg_dir="${YELLOW}$(home_tilde "$cwd")${R}"
else
  seg_dir="${DIM}dir N/A${R}"
fi

# --- git branch (from cwd; silent if not a repo) ---
branch=""
[ -n "$cwd" ] && [ -d "$cwd" ] && branch=$(git -C "$cwd" branch --show-current 2>/dev/null)
[ -n "$branch" ] && seg_dir="${seg_dir}  ${DIM}⎇${R} ${GREEN}${branch}${R}"

# --- model segment ---
seg_model="${CYAN}${B}◆ ${model}${R}"
seg_effort="${ec}${effort}${R}"

# --- context segment: % remaining (same format/direction as rate-limit: label NN% left) ---
if [ -n "$ctx" ]; then
  ctx=${ctx%.*}                       # strip any decimal
  if   [ "$ctx" -ge 50 ]; then cc=$GREEN
  elif [ "$ctx" -ge 20 ]; then cc=$YELLOW
  else cc=$RED; fi
  seg_ctx="${DIM}ctx ${cc}${ctx}% left${R}"
else
  seg_ctx="${DIM}ctx N/A${R}"
fi

# --- rate-limit segment: 5h + 1week REMAINING (same direction as ctx: high%=green=good; absent until first API reply / non-Pro) ---
# usage_seg <label> <used_pct> -> colored "label NN% left" ; empty if no data
usage_seg() {
  local label="$1" used="$2"
  [ -z "$used" ] && return
  used=${used%.*}                       # strip decimal
  case "$used" in ''|*[!0-9]*) return ;; esac   # numeric guard: skip non-integer (no stderr leak / false 0%)
  [ "${#used}" -gt 3 ] && used=100      # >3 digits → clamp before arithmetic (avoid int overflow)
  used=$((10#$used))                    # force base-10 (strip leading-zero octal interpretation)
  [ "$used" -gt 100 ] && used=100       # enforce 0-100 contract (fail-safe)
  local rem=$((100 - used)) uc          # show REMAINING to match ctx direction
  if   [ "$rem" -ge 50 ]; then uc=$GREEN
  elif [ "$rem" -ge 20 ]; then uc=$YELLOW
  else uc=$RED; fi
  printf '%s%s %s%d%% left%s' "$DIM" "$label" "$uc" "$rem" "$R"
}
s5=$(usage_seg "5h" "$rl5")
s7=$(usage_seg "1wk" "$rl7")
seg_rl=""
[ -n "$s5" ] && seg_rl="$s5"
[ -n "$s7" ] && seg_rl="${seg_rl:+$seg_rl ${DIM}·${R} }$s7"
[ -z "$seg_rl" ] && seg_rl="${DIM}limits N/A${R}"

printf '%s  %s│%s  %s  %s│%s  %s  %s│%s  %s  %s│%s  %s' \
  "$seg_dir" "$DIM" "$R" \
  "$seg_model" "$DIM" "$R" "$seg_effort" "$DIM" "$R" "$seg_ctx" "$DIM" "$R" "$seg_rl"
