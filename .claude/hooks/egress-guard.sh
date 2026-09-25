#!/bin/bash
# egress-guard.sh — PreToolUse: 外部送信 channel への credential 漏洩を機械的に止める。
# 新規 (2026-07-24)。governance 正本 = CLAUDE.md Non-Negotiables の egress 条項 +
# docs/quality-foundation-design.md H1 (「事後の機械検証はない」と自認していた空白を埋める)。
#
# Scope (段階導入の第 1 段):
#   BLOCK — prefix-anchored な credential のみ。誤検出がほぼ起きない形式に限定する。
#   FLAG  — 業務機密の疑い (社外秘 marker 等) と generic な key=value 形式。log に記録するだけで通す。
#           precision を実測してから BLOCK 化を検討する (計画 = output/persona-refactor-2026-07/)。
#
# 第 2 段への解除条件 (2026-07-24 設定。CLAUDE.md「temporary な workaround には解除条件または
# 期限を必ず記録する」に対応):
#   .claude/egress-audit.log の FLAG が累計 30 件に到達、または 2026-08-24 のいずれか早い方で、
#   FLAG 判定の precision を実測する。真陽性が 8 割を超える rule のみ BLOCK へ昇格し、下回る rule は
#   FLAG のまま残すか pattern を絞る。どちらの条件も満たさないまま放置しない。
#   件数確認: grep -c "	FLAG	" .claude/egress-audit.log
#   現在の案内 (2026-09-04): 2026-08-24 までの評価の実施・承認は既存記録で確認する。記録が確認できない間は
#   FLAG を維持し、評価済みとは扱わない (2026-09-04 時点の FLAG 累計 16 件、真偽 label なし。精度は未計算)。
#
# Privacy: 記録するのは日時・判定・規則 ID・tool 名の 4 列のみ。payload 本文と指紋は保存しない。
# Fail-open: 判定に必要な入力が取れない / jq が無い / 想定外は必ず exit 0 で通す。
#            この hook は safety net であり、正しさの唯一の担保ではない。
# 検査対象は、登録された tool の引数として現れた一部の文字列だけです。
# ファイル内の秘密、任意の Python/Node 等、間接参照、暗号化・変形された値、未登録の送信経路は保証しません。
# exit 0 は他の権限を解除せず、機密情報を送ってよいという意味ではありません。
#
# 無効化: .claude/settings.json の PreToolUse から本 entry を外す (単独 revert 可)。
set -uo pipefail

LOG="${CLAUDE_PROJECT_DIR:-$PWD}/.claude/egress-audit.log"

command -v jq >/dev/null 2>&1 || { echo "egress-guard: jq not found — guard disabled" >&2; exit 0; }

INPUT=$(cat)
TOOL=$(printf '%s' "$INPUT" | jq -r '.tool_name // empty')
[ -n "$TOOL" ] || exit 0

# 対象 = 外部へ出る可能性のある channel のみ。内部 file 操作は素通し。
case "$TOOL" in
  WebSearch|WebFetch|mcp__*) ;;
  Bash)
    # Bash は curl/wget など送信を伴うものだけ見る
    printf '%s' "$INPUT" | jq -r '.tool_input.command // empty' \
      | grep -qE '(^|[[:space:]])(curl|wget|http|nc|scp|rsync)([[:space:]]|$)' || exit 0
    ;;
  *) exit 0 ;;
esac

PAYLOAD=$(printf '%s' "$INPUT" | jq -r '.tool_input // empty | tostring' 2>/dev/null) || exit 0
[ -n "$PAYLOAD" ] || exit 0

log_event() {
  # 日時 / verdict / rule ID / tool の 4 列のみ。本文と指紋は書かない。
  printf '%s\t%s\t%s\t%s\n' "$(date -u +%Y-%m-%dT%H:%M:%SZ)" "$2" "$1" "$TOOL" >>"$LOG" 2>/dev/null || true
}

# ---- BLOCK 対象: prefix 固定で誤検出がほぼ起きない credential 形式のみ ----
declare -a BLOCK_IDS=(
  "anthropic-key" "openai-key" "openai-project-key" "github-token" "github-pat" "aws-access-key"
  "slack-token" "google-api-key" "private-key-block" "bearer-token"
)
declare -a BLOCK_PATS=(
  'sk-ant-[A-Za-z0-9_-]{20,}'
  'sk-[A-Za-z0-9]{32,}'
  'sk-proj-[A-Za-z0-9_-]{20,}'
  'gh[pousr]_[A-Za-z0-9]{30,}'
  'github_pat_[A-Za-z0-9_]{30,}'
  '(AKIA|ASIA)[0-9A-Z]{16}'
  'xox[baprs]-[A-Za-z0-9-]{10,}'
  'AIza[0-9A-Za-z_-]{35}'
  '-----BEGIN[A-Z ]*PRIVATE KEY-----'
  'Bearer[[:space:]]+[A-Za-z0-9._-]{40,}'
)

for i in "${!BLOCK_PATS[@]}"; do
  # -e 必須: '-----BEGIN...' のように - で始まる pattern を grep が option と誤解する
  if printf '%s' "$PAYLOAD" | grep -qE -e "${BLOCK_PATS[$i]}"; then
    id="${BLOCK_IDS[$i]}"
    log_event "$id" "BLOCK"
    echo "BLOCKED: credential らしき文字列 (${id}) を外部送信 channel (${TOOL}) の引数で検出しました。" >&2
    echo "credential は agent 経由で送らない規約です (CLAUDE.md egress 条項 — precedence で緩和できない hard floor)。" >&2
    echo "意図的な操作であれば、値を除いて呼び直すか、利用者自身が直接実行してください。" >&2
    exit 2
  fi
done

# ---- FLAG 対象: 記録するだけで通す (precision 実測用) ----
if printf '%s' "$PAYLOAD" | grep -qE '(社外秘|極秘|confidential|internal[ _-]only|do not distribute)'; then
  log_event "confidential-marker" "FLAG"
fi
if printf '%s' "$PAYLOAD" | grep -qEi '(api[_-]?key|secret|password|passwd|token)["'"'"']?[[:space:]]*[:=][[:space:]]*["'"'"']?[A-Za-z0-9/_+=-]{24,}'; then
  log_event "generic-secret-assignment" "FLAG"
fi

exit 0
