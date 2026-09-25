# 現在の状態
> project: work-memory | aliases: 作業の記憶, 記憶の仕組み, work memory
> stage: 第1段階を入れた（2026-09-25） | next: 10-09 に効果を測って見直す | waiting_owner: 0 | due: 2026-10-09

この文書だけが、この仕組みの運用と直しの、現在の状態の置き場である。所有者の決定は `../../docs/work-memory/decisions.md`、経緯は `worklog.md`。

## 段階

| 段階 | 状態 | 確かめた成果物・証拠 |
|---|---|---|
| 設計と比較（Claude の案と GPT-6 Pro の案） | 完了（所有者承認 2026-09-25） | `../../output/2026-09-25-1149-repo-memory-continuity/comparison.md` |
| 第1段階の導入（道具、フック、型、規則） | 完了（commit `85556cd4`。ルートの `CLAUDE.md` と `.gitignore` は未 commit） | `../../output/2026-09-25-1149-repo-memory-continuity/proposal/README.md` |
| Claude Code でのフックの動作 | 検証済み: CLI で開始時・発言の受信時・会話の終わり（2026-09-25 19:56 JST）。Desktop で発言の受信時（20:03）。Desktop の新しい会話で開始時（20:19、要約が会話の文脈に入ったことを会話の記録で確認） | `../../tasks/work-memory-runtime/hook-runs-claude.jsonl` |
| Codex でのフックの動作 | 検証済み（CLI）: 所有者が `~/code` の Codex で3つを信頼し（`~/.codex/config.toml` に記録）、普通の `codex exec` で開始時・発言の受信時が「完了」、会話の終わりも記録された（2026-09-25 20:15 JST）。要約の先頭が「[」だと Codex が JSON と誤って失敗扱いにしたので直した。検証済み（Desktop）: 所有者が Codex Desktop（0.155.0-alpha.16.4、`~/code`）で「test」を送り、開始時と発言の受信時がエラー無しで動いた（2026-09-25 20:16 JST）。会話の終わりは、会話を閉じた時か30分使わなかった時に動くので未確認 | `../../tasks/work-memory-runtime/hook-runs-codex.jsonl` |
| 試行（山手線、E235） | 完了。はなあかりは、その会話へ渡す文を所有者に渡した | 各 `STATE.md`、`DECISIONS.md` |
| 効果の測定と見直し | 未着手（2026-10-09） | — |

## 次の作業

1. 2026-10-09: 効果を測る（所有者が同じ指示を繰り返した回数、再開で間違えた回数、仕組みが作業を止めた回数、次の会話に持ち越された書き漏れの数）。`work_memory.py check` の結果と合わせて、次の段階の案（ルートの規則を12KBへ縮める、両方のAIが読める好みの置き場）を出すかを所有者に諮る。

## 所有者の判断待ち・外部待ち

- 所有者の判断待ちは無い（Codex のフックの信頼は 2026-09-25 に済んだ）。
- 所有者（任意）: はなあかりの会話へ、`../../output/2026-09-25-1149-repo-memory-continuity/relay-hanaakari.md` の文を渡すか。

## 前提

- 利用者のフック（`~/.codex/hooks.json` の5つ）は、無くなった状態表示のアプリ（SuperIsland）を呼んで毎回失敗していたので、所有者の許可で消した（2026-09-25。控えは `~/.codex/hooks.json.bak-2026-09-25`）。あわせて `~/.codex/config.toml` の非推奨の `[features].codex_hooks` を `hooks` へ書き換えた（控えは `config.toml.bak-2026-09-25`）。Codex で動くフックは、このレポの3つだけになった。

- 所有者は、普段は Codex Desktop を使う（2026-09-25 の発言）。Codex の確認は、Desktop での動作を最後の受入にする。

## 実行中の担当

- なし

## 最重要の制約の要約

正本は `../../docs/work-memory/decisions.md`。

- 返答の終わりに Stop フックを使わない（D-20260925-04）。
- 過去の発言は、同じ提供元の中だけで読む（D-20260925-02）。
- 状態と決定の記録は、毎回聞かずに書いてよい。規則と記憶の新設・変更は含まない（D-20260925-03）。
- 自動化の作業は1日相当まで（D-20260925-01）。

## 再開の手順

1. `CLAUDE.md`、`../../docs/work-memory/INDEX.md`、この文書を読む。
2. 実行記録（`../../tasks/work-memory-runtime/`）と `work_memory.py check` で、実物を確かめる。
3. 「次の作業」の上から進める。
