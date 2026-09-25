#!/usr/bin/env bash
# session の台帳記録 + memory store の自動 commit (SessionEnd)。
#
# 目的:
#   1. session が起きた事実を無条件に ledger へ残す (session-log の記録漏れ検出の材料)
#   2. git commit 日付を記憶の鮮度 signal にするため、未 commit を残さない
#
# 範囲の限定 — これは「起きたことを記録する」だけで、
# 「何を書くか」の判断は一切しない。内容の生成・編集・削除は行わない。
#
# 安全側の設計:
#   - 失敗しても常に exit 0 (session 終了を妨げない)
#   - ledger 記録は memory 差分の有無より**先**に行う (差分なしの early-exit で
#     session の痕跡が消えるのを防ぐ)
#   - stdin が空・不正でも黙って続行する (ledger 記録を諦めるだけで commit 処理は継続)
#   - JSON 解析は jq でなく python3 で行う (この環境で存在が保証されるのは python3)
#   - git 管理外なら何もしない
#   - .md 以外は無視 (.gitignore で除外済だが二重に確認)
#   - 追加/変更のみを stage する。削除は stage するが、それ自体は行わない
set -uo pipefail

# 自分の workspace の絶対 path に合わせる。Claude Code の memory store は
# ~/.claude/projects/<workspace の path の "/" を "-" に置換した名前>/memory にある
WORKSPACE="$HOME/code"
MEM="$HOME/.claude/projects/$(printf '%s' "$WORKSPACE" | tr '/' '-')/memory"
LEDGER="$WORKSPACE/.claude/scripts/memory/session-ledger.jsonl"
# 自動 commit の名義。未設定なら下の既定値を使う
MEMORY_COMMIT_NAME="${MEMORY_COMMIT_NAME:-memory-autocommit}"
MEMORY_COMMIT_EMAIL="${MEMORY_COMMIT_EMAIL:-memory-autocommit@localhost}"

# --- 1. session 台帳への記録 (memory 差分の有無に関わらず必ず通る) ---
#
# SessionEnd hook は stdin に JSON (session_id / transcript_path 等) を渡す。
# 環境変数 CLAUDE_SESSION_ID は SessionEnd には渡らない — 実 commit の
# `session: unknown` はこれが原因だった。よって stdin を session ID の正本とする。
#
# ledger を JSONL (1 行 1 JSON) にしているのは、追記が 1 回の write で済み
# 並行 session でも行が壊れないため。読み手は行単位で復元できる。
hook_input=""
if [ ! -t 0 ]; then
  # 端末に繋がっている時 (手動実行) は読まない。無ければ空のまま進む
  hook_input=$(cat 2>/dev/null) || hook_input=""
fi

sid=$(printf '%s' "$hook_input" | LEDGER="$LEDGER" python3 -c '
import datetime, json, os, sys

# 解析できない入力は「記録しない」で握り潰す。session 終了を妨げないことが優先
try:
    raw = sys.stdin.read()
except Exception:
    raw = ""
try:
    data = json.loads(raw) if raw.strip() else {}
    if not isinstance(data, dict):
        data = {}
except Exception:
    data = {}

sid = str(data.get("session_id") or "").strip()
if not sid:
    # ID が取れなければ突合の key を持たないので ledger には書かない
    sys.exit(0)

tpath = str(data.get("transcript_path") or "").strip()
try:
    tbytes = os.path.getsize(os.path.expanduser(tpath)) if tpath else None
except Exception:
    tbytes = None

record = {
    "session_id": sid,
    "date": datetime.date.today().isoformat(),
    "transcript_path": tpath,
    "transcript_bytes": tbytes,
}
path = os.environ.get("LEDGER", "")
try:
    d = os.path.dirname(path)
    if d:
        os.makedirs(d, exist_ok=True)
    with open(path, "a", encoding="utf-8") as fh:
        fh.write(json.dumps(record, ensure_ascii=False) + "\n")
except Exception:
    pass

sys.stdout.write(sid)
' 2>/dev/null) || sid=""
[ -n "$sid" ] || sid="unknown"

# --- 2. memory store の自動 commit ---
[ -d "$MEM/.git" ] || exit 0
cd "$MEM" || exit 0

# 変更が無ければ黙って終了 (ledger には記録済み)
[ -n "$(git status --porcelain -- '*.md' 2>/dev/null)" ] || exit 0

n_mod=$(git status --porcelain -- '*.md' | grep -c '^ *M' || true)
n_new=$(git status --porcelain -- '*.md' | grep -c '^??' || true)
n_del=$(git status --porcelain -- '*.md' | grep -c '^ *D' || true)

# 既にstageされた非Markdownを、このhookのcommitへ混ぜない。
check_staged_scope() {
  python3 - <<'PYGUARD'
import subprocess
import sys
result = subprocess.run(["git", "diff", "--cached", "--no-renames", "--name-only", "-z"],
                        stdout=subprocess.PIPE, stderr=subprocess.PIPE)
if result.returncode != 0:
    print("memory autocommit: staged paths could not be checked; skipped", file=sys.stderr)
    sys.exit(1)
paths = [p for p in result.stdout.split(b"\0") if p]
if any(not p.endswith(b".md") for p in paths):
    print("memory autocommit: non-Markdown changes are staged; skipped", file=sys.stderr)
    sys.exit(1)
PYGUARD
}
check_staged_scope || exit 0
git add -A -- '*.md' >/dev/null 2>&1 || exit 0
check_staged_scope || exit 0

# 事前検査後に別writerが非Markdownをstageしても、commit --onlyの対象へ含めない。
# Gitのindex競合は成功とせず、既存のexit 0方針で終了する。
# stage 後に差分が無ければ (例: .gitignore 対象のみ) 終了
git diff --cached --quiet && exit 0

git -c user.name="$MEMORY_COMMIT_NAME" \
    -c user.email="$MEMORY_COMMIT_EMAIL" \
    commit --only -q -m "auto: memory store の変更を記録 (新規 ${n_new} / 更新 ${n_mod} / 削除 ${n_del})

SessionEnd hook による自動 commit。内容判断は伴わない版管理のみ。
session: ${sid}" -- '*.md' >/dev/null 2>&1

exit 0
