# 作業の記憶の入口

Claude Code と Codex の両方が使う、作業の状態と所有者の決定の置き場の案内である。進捗や決定の本文は、ここに書かない。設計と採否は `output/2026-09-25-1149-repo-memory-continuity/comparison.md`（2026-09-25 所有者承認、`decisions.md` の D-20260925-01〜04）。

## 置き場

| 記憶 | 置き場 |
|---|---|
| 現在の状態 | `active/<p>/STATE.md`（型は `templates/STATE.md`） |
| プロジェクトの決定 | 既存の計画・契約。無ければ `active/<p>/DECISIONS.md`（型は `templates/DECISIONS.md`） |
| レポ全体の決定 | `docs/work-memory/decisions.md` |
| 作業の履歴 | `active/<p>/worklog.md` |
| この仕組みの運用と直し | `active/work-memory/`（状態、次の作業、見直しの期日） |
| 所有者の発言と処理の結果 | `tasks/work-memory-runtime/`（git に入れない。発言した道具ごとに分ける） |
| 好み・事故の事例・判断の理由 | 当面は Claude の記憶。両方の道具の共通の置き場へ移すかは、次の段階で決める |

Claude Code と Codex の自動の記憶は、正本にしない。

## 自動で行うこと

道具は `.claude/scripts/memory/work_memory.py` で、モデルもネットワークも使わない。フックは、Claude Code は `.claude/settings.json`、Codex は `.codex/hooks.json` にある。

- **開始・再開・圧縮の後:** 対象のプロジェクトの要約と、前回の未処理を知らせる。`STATE.md` の見出しに期日（`due: YYYY-MM-DD`）があれば、その2日前から知らせる（最近更新していないプロジェクトでも）。
- **発言の受信:** 発言を記録し、名前の出たプロジェクトの要約と、書き漏れを知らせる。
- **会話の終わり:** 書込担当の登録を外し、未処理の数を残す。

返答の終わりには、フックを使わない（D-20260925-04）。書き漏れは、次の発言の受信時と次の開始時に知らせる。

## AI が行うこと

- 区切りで `STATE.md` を更新する。
- 所有者の指示・承認・取り消しを、関係する操作の前に正本へ書く。
- 処理した発言に、`work_memory.py mark --tool <道具> --session <会話> --upto <番号> --result <結果>` で結果を付ける。結果は、反映、既存、今回だけ、判断待ち、なし のどれか。
- 過去の発言は、同じ提供元の記録だけを読む（D-20260925-02）。Claude は Claude Code の記録を、Codex は Codex の記録を読む。

## 点検

`work_memory.py check` で、次を調べる。月次の回にも実行する。

- 大きさ（行数とバイト数、1KiBを超える1行）
- `STATE.md` の古さ
- `STATE.md` が無いのに動いているプロジェクト
- Codex の指示の上限
- 記憶の索引の大きさ
- 未処理の発言
- フックの動作の記録
