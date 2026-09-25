# CLAUDE.md — 作業の記憶の仕組み

## 目的と読み手

Claude Code と Codex が、会話をまたいで作業の状態と所有者の指示を引き継ぐ仕組み（2026-09-25 所有者承認）を、運用し、効果を測り、直すためのプロジェクトである。利用者は所有者1人。仕組みそのものの案内は `../../docs/work-memory/INDEX.md` にある。

## 共通規則と作業範囲

~/code/内では、rootのCLAUDE.mdを共通規則として使います。
この文書には、プロジェクト固有の要件、実行方法、検証、正本の場所だけを置きます。
共通規則、`instructions/`、`.claude/settings.json`、`.codex/hooks.json`、`~/.claude`、`~/.codex` の変更は、所有者の承認が要る。道具（`../../.claude/scripts/memory/work_memory.py`）と試験の直しは、この作業の範囲で行ってよい。所有者の発言の記録（`../../tasks/work-memory-runtime/`）は外へ送らず、読むのは同じ提供元のAIだけにする（`../../docs/work-memory/decisions.md` の D-20260925-02）。

## 正本

- `STATE.md`: この仕組みの運用と直しの、現在の状態。
- `../../docs/work-memory/decisions.md`: 所有者の決定（レポ全体の物として、ここに置く）。
- `../../docs/work-memory/INDEX.md`: 仕組みの案内（置き場、自動で行うこと、AIが行うこと、点検）。
- `worklog.md`: 経緯。設計と比較の記録は `../../output/2026-09-25-1149-repo-memory-continuity/` にある。

## 開発と検査

- 試験: `/opt/homebrew/bin/python3 .claude/scripts/memory/tests/test_work_memory.py`（~/code で実行。終了0で全件合格）。
- 点検: `/opt/homebrew/bin/python3 .claude/scripts/memory/work_memory.py check`（~/code で実行。読むだけ）。
- フックの動作: `tasks/work-memory-runtime/hook-runs-claude.jsonl` と `hook-runs-codex.jsonl` の記録で確かめる。

## 提出と配置

道具は `.claude/scripts/memory/`、案内と決定は `docs/work-memory/`、型は `templates/` に置く。報告は日本語で行う。
