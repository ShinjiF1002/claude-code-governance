# claude-code-governance

Claude Code / Codex などの coding agent を、workspace 全体で一貫した判断基準の下に動かすための **統治文書一式**。実際に 1 年近く運用しているものから、個人・業務に依存しない中核だけを抜き出して公開している。

対象は「agent に毎回同じ注意をするのに疲れた人」。個々の tips ではなく、**何を非交渉ルールとし、どの順で優先し、完了をどう証明するか**を文書として固定するのが狙い。

## 中核となる考え方

- **完了 claim には evidence を添える** — 「動くはず」を完了にしない。成果物の種別ごとに何を証拠とするかを決めてある (code なら build 実走と negative grep、UI なら実コンポーネントと screenshot)
- **優先順位を明文化する** — user 指示 > task SSOT > project 規約 > workspace 規約、と階層を切り、「文書が自分を SSOT と称するだけでは優先されない」ことを明記する
- **置き場所は寿命で決める** — 恒久 / project 進行中 / 使い捨て / session 限り、の 4 段で機械的に振り分け、出口条件 (いつ archive するか) まで書く
- **agent には機械作業を渡し、判断は渡さない** — scope 選択・ship 判断・戦略優先度は user 側に残す境界を定義する

## ファイル構成

| ファイル | 役割 |
|---|---|
| `CLAUDE.md` | 入口。非交渉ルール、優先順位、Workspace Map (置き場所の決め方)、知識の書き分け |
| `AGENTS.md` | `CLAUDE.md` への symlink。Codex など `AGENTS.md` を読む agent への配線 |
| `SOUL.md` | 協働スタンス。批評の姿勢、確信度の示し方、自律の境界、長時間 loop 時の挙動 |
| `instructions/workflow.md` | 最も実務的な一本。委譲・plan・検証 gate・context 管理・memory の鮮度 |
| `instructions/response-calibration.md` | 応答スタイルと、AI coding agent 基準の工数見積 |
| `instructions/skills.md` | Skill の scope 判断 (workspace / project / personal) と Codex bridge |
| `instructions/project-setup.md` | 新規 project の立ち上げ手順 |
| `templates/CLAUDE-STARTER.md` | project 単位の `CLAUDE.md` 雛形 |

## 読む順序

1. `CLAUDE.md` — 全体像。ここだけで大枠が掴める
2. `SOUL.md` — なぜそのルールなのか、の姿勢面
3. `instructions/workflow.md` — 実際に運用を変えるのはこの一本
4. 残り 3 本は必要になったときに

## 導入方法

そのままコピーせず、**`CLAUDE.md` の Non-Negotiables を自分の環境の言葉に置き換える**ところから始めるのを勧める。この文書群の価値は個々の条文ではなく、「非交渉ルールを明文化し、違反を検出できる形に落とす」という構造の方にある。

```bash
git clone <this-repo> && cd <your-workspace>
cp -r <this-repo>/{CLAUDE.md,SOUL.md,instructions,templates} .
ln -s CLAUDE.md AGENTS.md   # Codex も使う場合
```

`CLAUDE.md` 冒頭の `@SOUL.md` / `@instructions/response-calibration.md` は Claude Code の import 記法。この 2 本は毎 session 自動で読み込まれる。

## 同梱していない参照先について

本文中の path 参照のうち、**33 個中 28 個は同梱していない層を指す**。文書の論理が欠けないよう参照行はそのまま残してあるので、以下は「そういう層が別にある」と読み替えてほしい。

| 参照先 | 何の層か | 非同梱の理由 |
|---|---|---|
| `instructions/design.md` / `DESIGN.md` / `design/**` | visual 品質層 (charter・色・typography・craft rubric) | 本体が大きく、単体で完結しないため別途 |
| `docs/**` | 調査 playbook・executive 資料 playbook・品質基盤の設計正本 | 同上 |
| `.claude/**` | 実行機構 (PreToolUse hook、workspace 検査 script、memory 保守 script) | ルールを機械的に強制する層。移植には手が要る |
| `instructions/wiki.md` | 凍結済みの旧知識層 | 現行運用では失効 |
| `active/**` `output/**` `tasks/**` | 個別 project・生成物・作業記録 | 本質的に非公開 |

## 前提

- 記述は日本語主体。技術語は英語のまま使う方針 (`SOUL.md` の Collaboration Style に準拠)
- 日付は絶対日付で書かれている。2026 年時点の運用を反映しており、そのまま最新とは限らない
- 検証済みの運用知見に基づくが、**あなたの環境で同じ結果になる保証はない**。特に工数見積の基準 (`response-calibration.md`) は、使っている model と task の性質に強く依存する
