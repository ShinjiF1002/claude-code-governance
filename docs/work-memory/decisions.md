# レポ全体の所有者の決定

新しい物を上に足す。型は `templates/DECISIONS.md` と同じ。規則にする物は、所有者が承認した後、ルートの `CLAUDE.md` か `instructions/` に本文を置き、ここには承認の事実と参照だけを残す。

## D-20260926-01: Kevin への設定共有は、公開 repo claude-code-governance の更新で行う

- 種類: 承認
- 範囲: `~/claude-code-governance`（GitHub `ShinjiF1002/claude-code-governance`、公開）への同期・追加・push。同梱は共有 core、hook 一式（repo と home）、作業の記憶の仕組みと実例（`active/work-memory`）、critical-review のみ。review-loop は同梱しない
- 期間・終了条件: 今回の更新。次回以降の「最新版」も同じ repo の更新で渡す
- 原文: 「Aで。」（直前の発言: 「review-loopは使いたくなくて、critical-reviewを使いたいってよ。私もその意見には大賛成です。」）
- 発言が指す提案: 2026-09-26 の会話で示した渡し方 4 案の A（既存の公開 repo を同期し hook / STATE / critical-review を追加して push）。skill の範囲と home 側 hook は推奨どおり
- 出所: claude 95bf5e36、発言 3
- 正本: `output/2026-09-26-0746-kevin-governance-update/VERIFY.md`（同梱物、置き換え箇所、検査結果）
- 未確定: なし

## D-20260925-04: 返答の終わりの点検に Stop フックを使わない

- 種類: 承認
- 範囲: レポ全体（Claude Code と Codex）
- 期間・終了条件: 運用の効果を測って見直すまで
- 原文: 「次の発言と開始で知らせる」（選択肢への回答）
- 発言が指す提案: `output/2026-09-25-1149-repo-memory-continuity/comparison.md` の判断事項4（推奨の選択肢）
- 出所: claude e8bcb20c
- 正本: `docs/work-memory/INDEX.md`「自動で行うこと」
- 未確定: 最後の返答での書き漏れが多い場合に、Stop で1回だけ続けさせる方式へ変えるか

## D-20260925-03: 状態と決定の記録は、毎回聞かずに書いてよい

- 種類: 承認
- 範囲: `STATE.md`、決定の記録（`DECISIONS.md`、`docs/work-memory/decisions.md`）、`worklog.md`、発言の処理の結果。規則と記憶の新設・変更は含まない
- 期間・終了条件: 取り消しまで
- 原文: 「この範囲に限って許可」（選択肢への回答）
- 発言が指す提案: `comparison.md` の判断事項3
- 出所: claude e8bcb20c
- 正本: ルートの `CLAUDE.md`「置き場所と記憶」

## D-20260925-02: 過去の発言は、同じ提供元の中だけで読む

- 種類: 承認
- 範囲: 過去の会話の記録を AI に読ませて整理する時。Claude は Claude Code の記録を、Codex は Codex の記録を読む。提供元をまたいで送らない
- 期間・終了条件: 取り消しまで
- 原文: 「同じ提供元の中だけ」（選択肢への回答）
- 発言が指す提案: `comparison.md` の判断事項2
- 出所: claude e8bcb20c
- 正本: ルートの `CLAUDE.md`「置き場所と記憶」
- 未確定: この決定の前（2026-09-25 の夜）、Claude が試作の評価のため、両方の道具の記録から所有者の発言の短い抜粋を約60件読んだ。所有者には報告済み

## D-20260925-01: 作業の記憶の仕組みを採用する

- 種類: 承認
- 範囲: レポ全体（Claude Code と Codex）。自動化の作業は1日相当までとし、超えそうなら止めて最小案で運用する
- 期間・終了条件: 2週間ほど運用して、効果（指示の繰り返し、再開の誤り、仕組みが作業を止めた回数、持ち越した書き漏れ）を測って見直す
- 原文: 「推奨の設計」（選択肢への回答）
- 発言が指す提案: `comparison.md` の「採用する設計」（GPT-6 Pro の案を土台に、実測した事実で4か所を直した物）
- 出所: claude e8bcb20c
- 正本: `docs/work-memory/INDEX.md`
