# claude-code-governance

Claude Code / Codex などの coding agent を、workspace 全体で一貫した判断基準の下に動かすための **統治文書一式**。実際に 1 年近く運用しているものから、個人・業務に依存しない中核だけを抜き出して公開している。

対象は「agent に毎回同じ注意をするのに疲れた人」。個々の tips ではなく、**何を非交渉ルールとし、どの順で優先し、完了をどう証明するか**を文書として固定するのが狙い。

## 2026-09 の改訂について

前世代の model 向けに積み上がっていた文書を、Claude Fable 5.1 と GPT-6 Astra を既定に使う前提で全面的に書き直した。変わった点は 3 つ。

- **共有 core を 1 本にした。** 協働の姿勢、所有者への文章、作業範囲、機密、検証の規則を `CLAUDE.md` に統合し、`@import` をやめた。Codex のように `@import` を展開しない agent でも同じ本文が届く
- **所有者への文章の規則を足した。** 日常語、完全な文、最初の段落だけで判断できる構成、要点を述べる見出し、表と本文の重複禁止。強い model ほど圧縮した専門語で答えがちで、人が読めない出力になる問題への対処
- **前世代向けの固定手順を外した。** 毎回の再質問、固定件数の対案、旧 model の容量数値、強調語の連発を除き、規則は「目的・判断基準・境界・検証条件」で書いた

改訂は GPT-6 Astra に現物を分析させた仕様書を土台にし、Claude Fable 5.1 が実装した。効果は同じ課題を旧規則と新規則で解かせて所有者が読み比べる方法で確かめ、その結果で 2 度直している。

## 中核となる考え方

- **完了 claim には evidence を添える** — 「動くはず」を完了にしない。未実行・失敗・対象なし・検査の故障を合格と区別する
- **優先順位を明文化する** — 所有者の依頼 > 作業契約 > project 規則 > 共通規則 > 用途別の指示。「文書が自分を正本と称するだけでは優先されない」ことを明記する
- **所有者への文章は読み手が判断できる形に** — 最初の段落で結論と判断事項、続きは根拠。略語や矢印に説明を押し込まない
- **置き場所は寿命で決める** — 恒久 / project 進行中 / 使い捨て / session 限り、の 4 段で振り分け、出口条件まで書く
- **agent には機械作業を渡し、判断は渡さない** — 方針・範囲・公開・優先順位は所有者側に残す

## ファイル構成

| ファイル | 役割 |
|---|---|
| `CLAUDE.md` | 共有 core。適用と正本 / 協働姿勢 / 所有者への文章 / 作業範囲と自律 / 機密 / 検証と報告 / 作業負荷 / 置き場所 / 必要な時に読む文書 |
| `AGENTS.md` | `CLAUDE.md` への symlink。Codex など `AGENTS.md` を読む agent への配線 |
| `instructions/workflow.md` | 最も実務的な一本。計画・委譲・読取量と引き継ぎ・検証・memory の鮮度・長時間の自律継続 |
| `instructions/project-setup.md` | 新規 project の立ち上げと、配置・保持の規則 |
| `instructions/skills.md` | Skill の scope 判断 (workspace / project / personal) と Codex bridge |
| `SOUL.md` | 旧参照の案内。本文は `CLAUDE.md`「協働姿勢」に統合済み |
| `instructions/response-calibration.md` | 旧参照の案内。本文は `CLAUDE.md`「所有者への文章」「作業負荷と仕組み」に統合済み |
| `templates/CLAUDE-STARTER.md` | project 単位の `CLAUDE.md` 雛形。埋める項目だけを置き、存在しないコマンドを例として残さない |
| `templates/feedback-template.md` | agent の memory (所有者の指示・事故事例) の雛形 |
| `codex/AGENTS.md` | Codex の global 指示 (`~/.codex/AGENTS.md` に置く)。共有 core の読取と、Codex 固有の確認事項 |

## 読む順序

1. `CLAUDE.md` — 全体像。ここだけで大枠が掴める
2. `instructions/workflow.md` — 実際に運用を変えるのはこの一本
3. `instructions/project-setup.md` — 置き場所と保持
4. `codex/AGENTS.md` — Codex も使う場合

## 導入方法

そのままコピーせず、**`CLAUDE.md` を自分の環境の言葉に置き換える**ところから始めるのを勧める。この文書群の価値は個々の条文ではなく、「規則を明文化し、違反を検出できる形に落とす」という構造の方にある。

```bash
git clone <this-repo> && cd <your-workspace>
cp -r <this-repo>/{CLAUDE.md,instructions,templates} .
ln -s CLAUDE.md AGENTS.md            # Codex も使う場合
cp <this-repo>/codex/AGENTS.md ~/.codex/AGENTS.md   # Codex の global 指示
```

`SOUL.md` と `instructions/response-calibration.md` は、旧版を参照している文書や memory を壊さないための案内だけの file。新規に導入する場合は不要。

## 同梱していない参照先について

本文中の path 参照 32 個のうち、**28 個は同梱していない層を指す**。文書の論理が欠けないよう参照行はそのまま残してあるので、以下は「そういう層が別にある」と読み替えてほしい。

| 参照先 | 何の層か | 非同梱の理由 |
|---|---|---|
| `instructions/design.md` / `DESIGN.md` / `design/**` | visual 品質層 (charter・色・typography・文章・craft rubric) | 本体が大きく、単体で完結しないため別途 |
| `docs/**` | 調査 playbook・executive 資料 playbook・品質基盤の設計正本 | 同上 |
| `.claude/**` | 実行機構 (PreToolUse hook、workspace 検査 script、memory 保守 script) | ルールを機械的に強制する層。移植には手が要る |
| `instructions/wiki.md` | 凍結済みの旧知識層 | 現行運用では失効 |
| `active/**` `output/**` `archive/**` `shared/**` | 個別 project・生成物・凍結資産 | 本質的に非公開 |

## 前提

- 記述は日本語主体。技術語は英語のまま使い、初出で言い換えを添える方針
- 日付は絶対日付で書かれている。2026 年 9 月時点の運用を反映しており、そのまま最新とは限らない
- 検証済みの運用知見に基づくが、**あなたの環境で同じ結果になる保証はない**。model と task の性質に強く依存する
