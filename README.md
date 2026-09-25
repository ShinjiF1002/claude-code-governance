# claude-code-governance

Claude Code / Codex などの coding agent を、workspace 全体で一貫した判断基準の下に動かすための **統治文書一式**。実際に 1 年近く運用しているものから、個人・業務に依存しない中核だけを抜き出して公開している。

対象は「agent に毎回同じ注意をするのに疲れた人」。個々の tips ではなく、**何を非交渉ルールとし、どの順で優先し、完了をどう証明するか**を文書として固定するのが狙い。

## 2026-09-26 の更新について

前回 (2026-09-05) から変わった点は 3 つ。

- **共有 core を 2026-09-25 時点の現物に同期した。** `CLAUDE.md` (eli5 の適用条件、作業の状態と決定の置き場の規則)、`instructions/workflow.md` (Claude 固有の実行手順を分離して短くした)、`instructions/project-setup.md` (配置と保持の規則)、`instructions/skills.md`。`CLAUDE.md` が link する `instructions/memory-maintenance.md` と `instructions/review-bundles.md` も加えた
- **前回「非同梱」とした実行機構のうち、hook 一式と「作業の記憶」の仕組みを同梱した。** PreToolUse の 2 本 (危険 command、credential の外部送信)、会話の開始・発言・終了で動く `work_memory.py`、その登録 (`.claude/settings.json`、`.codex/hooks.json`)、home 側の SessionEnd hook と status line。仕組みの案内、雛形 (`STATE.md` / `DECISIONS.md`)、project 1 つ分の実例も入れた
- **critical-review skill を同梱した。** 多段レビューの review-loop は同梱せず、critical-review 側の review-loop への参照 2 か所を、独立性の条件を本文に書く形へ書き換えた

同梱物は運用中の現物のコピー。所有者の絶対 path と git の名義だけを置き換えた (「置き換えた箇所」を参照)。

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
- **作業の状態と所有者の決定は、会話の外に置く** — 現在の状態は project ごとの `STATE.md` だけに、決定は `DECISIONS.md` に書く。会話の開始時に hook が要約を差し込むので、agent の自動記憶に頼らない

## ファイル構成

### 共有 core と雛形

| ファイル | 役割 |
|---|---|
| `CLAUDE.md` | 共有 core。適用と正本 / 協働姿勢 / 所有者への文章 / 作業範囲と自律 / 機密 / 検証と報告 / 作業負荷 / 置き場所と記憶 / 必要な時に読む文書 |
| `AGENTS.md` | `CLAUDE.md` への symlink。Codex など `AGENTS.md` を読む agent への配線 |
| `instructions/workflow.md` | 最も実務的な一本。計画・委譲・読取量と引き継ぎ・検証・memory の鮮度・長時間の自律継続 |
| `instructions/project-setup.md` | 新規 project の立ち上げと、配置・保持の規則 |
| `instructions/skills.md` | Skill の scope 判断 (workspace / project / personal) と Codex bridge |
| `instructions/memory-maintenance.md` | agent の memory の保存・訂正と月次保守の規則。呼び出す script は同梱していない |
| `instructions/review-bundles.md` | 外部レビューに添付を渡す時の梱包と返却照合の規則。呼び出す script は同梱していない |
| `SOUL.md` | 旧参照の案内。本文は `CLAUDE.md`「協働姿勢」に統合済み |
| `instructions/response-calibration.md` | 旧参照の案内。本文は `CLAUDE.md`「所有者への文章」「作業負荷と仕組み」に統合済み |
| `templates/CLAUDE-STARTER.md` | project 単位の `CLAUDE.md` 雛形。埋める項目だけを置き、存在しないコマンドを例として残さない |
| `templates/STATE.md` | project の現在の状態の雛形。先頭 2 行は hook が機械で読む |
| `templates/DECISIONS.md` | 所有者の指示・承認・取り消しの記録の雛形 |
| `templates/feedback-template.md` | agent の memory (所有者の指示・事故事例) の雛形 |
| `codex/AGENTS.md` | Codex の global 指示 (`~/.codex/AGENTS.md` に置く)。共有 core の読取と、Codex 固有の確認事項 |

### 作業の記憶 (状態と決定を会話の外に置く仕組み)

| ファイル | 役割 |
|---|---|
| `docs/work-memory/INDEX.md` | 仕組みの案内。置き場、hook が自動で行うこと、agent が行うこと、点検 |
| `docs/work-memory/decisions.md` | 所有者の決定の実例 (この仕組みに関する D-20260925-01〜04 と、この repo の更新に関する D-20260926-01)。記録の書き方の見本にもなる |
| `examples/active/work-memory/` | project 1 つ分の実例 (`CLAUDE.md` / `STATE.md` / `worklog.md`)。仕組み自身を運用する project。本文の相対 link は workspace の配置 (`active/<project>/` が root の 2 階層下) を前提にしているので、この repo 内では解決しない |
| `.claude/scripts/memory/work_memory.py` | 補助 script。会話の開始・発言・終了で hook から呼ばれ、`STATE.md` の要約と未処理の発言を差し込む。モデルもネットワークも使わない |
| `.claude/scripts/memory/tests/test_work_memory.py` | その試験 (`python3 .claude/scripts/memory/tests/test_work_memory.py`) |

### hook (規則を機械的に強制する層)

| ファイル | 役割 |
|---|---|
| `.claude/settings.json` | Claude Code の hook 登録。PreToolUse 2 本 + SessionStart / UserPromptSubmit / SessionEnd |
| `.claude/hooks/block-dangerous.sh` | PreToolUse (Bash): `rm -rf /` 系や強制 push など、破壊的 command を exit 2 で止める |
| `.claude/hooks/egress-guard.sh` | PreToolUse (WebSearch / WebFetch / Bash / mcp): 外部送信 channel に credential 形式の文字列があれば止める。記録は日時・判定・規則 ID・tool 名だけ |
| `.claude/hooks/tests/test-egress-guard.sh` | egress-guard の positive / negative test |
| `.claude/hooks/REVIEW.md` | hook 導入時のレビュー記録と、受け入れた限界 (wrapper 経由の bypass など) |
| `.codex/hooks.json` | Codex 側の hook 登録。同じ `work_memory.py` を `--tool codex` で呼ぶ |
| `claude/settings.excerpt.json` | `~/.claude/settings.json` から hook・statusLine・deny 権限 (`.env`、鍵、secret を読まない) だけを抜粋 |
| `claude/hooks/memory-autocommit.sh` | SessionEnd (home 側): session を台帳に記録し、agent の memory store の `.md` 変更を自動 commit する。内容の判断はしない |
| `claude/statusline.sh` | status line。dir・branch・model・effort・残 context・残 rate limit |

### skill

| ファイル | 役割 |
|---|---|
| `.claude/skills/critical-review/SKILL.md` | 批判的レビュー。前提の検証、対案、比較と推奨、所有者の判断。収束で止める基準 (Converged / Continue / Pendulum / Controlled Accretion) を含む |

## 読む順序

1. `CLAUDE.md` — 全体像。ここだけで大枠が掴める
2. `instructions/workflow.md` — 実際に運用を変えるのはこの一本
3. `instructions/project-setup.md` — 置き場所と保持
4. `docs/work-memory/INDEX.md` → `templates/STATE.md` → `examples/active/work-memory/STATE.md` — 状態と決定を会話の外に置く仕組み
5. `.claude/settings.json` と `.claude/hooks/` — 何を機械で止めているか
6. `codex/AGENTS.md` と `.codex/hooks.json` — Codex も使う場合

## 導入方法

そのままコピーせず、**`CLAUDE.md` を自分の環境の言葉に置き換える**ところから始めるのを勧める。この文書群の価値は個々の条文ではなく、「規則を明文化し、違反を検出できる形に落とす」という構造の方にある。

```bash
git clone <this-repo> && cd <your-workspace>
cp -r <this-repo>/{CLAUDE.md,instructions,templates} .
ln -s CLAUDE.md AGENTS.md            # Codex も使う場合
cp <this-repo>/codex/AGENTS.md ~/.codex/AGENTS.md   # Codex の global 指示
```

hook と作業の記憶を入れる場合は、続けて次を行う。

```bash
cp -r <this-repo>/.claude <this-repo>/.codex .        # hook 登録・script・skill (既存の .claude があれば merge する)
mkdir -p docs && cp -r <this-repo>/docs/work-memory docs/
mkdir -p ~/.claude/hooks
cp <this-repo>/claude/hooks/memory-autocommit.sh ~/.claude/hooks/
cp <this-repo>/claude/statusline.sh ~/.claude/
# ~/.claude/settings.json には claude/settings.excerpt.json の hooks / statusLine / permissions.deny を手で merge する
```

前提と確認:

- `jq` (block-dangerous / egress-guard / statusline が使う。無ければ egress-guard は fail-open で素通し)、`python3` (work_memory.py。所有者は 3.14 で運用)
- hook の command は `$CLAUDE_PROJECT_DIR` 基準。workspace の直下に `active/<project>/STATE.md` を置く配置を前提にしている (`instructions/project-setup.md`)
- 入れた後に `bash .claude/hooks/tests/test-egress-guard.sh` と `python3 .claude/scripts/memory/tests/test_work_memory.py` が exit 0 になることを確かめる
- `work_memory.py` は `tasks/work-memory-runtime/` に所有者の発言をそのまま記録する。この dir は `.gitignore` に入れる (`.gitignore` の該当行は同梱していない)

`SOUL.md` と `instructions/response-calibration.md` は、旧版を参照している文書や memory を壊さないための案内だけの file。新規に導入する場合は不要。

## 置き換えた箇所

運用中の現物から、所有者の環境に固有の値だけを置き換えた。自分の環境に合わせて直す所でもある。

| ファイル | 置き換え | 理由 |
|---|---|---|
| `.claude/settings.json`、`.codex/hooks.json` | python は `/opt/homebrew/bin/python3` 固定のまま | hook の環境の PATH に依存しないため。自分の `python3` の絶対 path にする |
| `.codex/hooks.json` | workspace の path を `/ABSOLUTE/PATH/TO/your-workspace` に | Codex の hook は絶対 path で登録していた。自分の path にする |
| `.claude/settings.json` | 原本にあった `enabledPlugins` を外した | 環境依存 |
| `claude/hooks/memory-autocommit.sh` | 先頭の `WORKSPACE` と、commit 名義の `MEMORY_COMMIT_NAME` / `MEMORY_COMMIT_EMAIL` | 所有者の path と名義を外した。memory store の path は `WORKSPACE` から計算する |
| `.claude/hooks/tests/test-egress-guard.sh` | script の場所からの相対 path と `mktemp -d` | 所有者の絶対 path を外した |
| `.claude/skills/critical-review/SKILL.md` | review-loop への参照 2 か所を、独立性の条件を本文に書く形に。記憶 file の絶対 path を名前だけに。`~/code/instructions/workflow.md` を相対 path に | review-loop を同梱しないため |

## 同梱していない参照先について

本文中の path 参照には、同梱していない層を指すものが残っている。文書の論理が欠けないよう参照行はそのまま残してあるので、以下は「そういう層が別にある」と読み替えてほしい。

| 参照先 | 何の層か | 非同梱の理由 |
|---|---|---|
| `instructions/design.md` / `DESIGN.md` / `design/**` | visual 品質層 (charter・色・typography・文章・craft rubric) | 本体が大きく、単体で完結しないため別途 |
| `docs/**` の他の文書 (`quality-foundation-design.md`、`research-playbook.md`、`exec-playbook.md`) | 調査 playbook・executive 資料 playbook・品質基盤の設計正本 | 同上 |
| `.claude/scripts/` の他の script (`monthly_runner.py`、`workspace_check.py`、`review_bundle.py` など) | agent の memory の月次保守、配置の検査、外部レビューの梱包 | 所有者の memory store と `output/` の配置に依存する。規則の本文 (`instructions/memory-maintenance.md`、`instructions/review-bundles.md`) は同梱した |
| `.claude/skills/` の他の skill (review-loop、autonomous-build-flow、session-distill、citation-verification など) | 多段レビュー、自律開発フロー、振り返り、引用検証 | review-loop は受け手の希望で外した。他は review-loop を正本として参照するため今回は外した |
| `instructions/wiki.md` | 凍結済みの旧知識層 | 現行運用では失効 |
| `active/**` `output/**` `archive/**` `shared/**` `tasks/**` | 個別 project・生成物・凍結資産・所有者の発言記録 | 本質的に非公開 |
| `~/.claude/projects/**/memory/` | agent の memory (所有者の好み・事故事例) | 個人情報を含む。雛形は `templates/feedback-template.md` |

## 前提

- 記述は日本語主体。技術語は英語のまま使い、初出で言い換えを添える方針
- 日付は絶対日付で書かれている。2026 年 9 月 25 日時点の運用を反映しており、そのまま最新とは限らない
- 検証済みの運用知見に基づくが、**あなたの環境で同じ結果になる保証はない**。model と task の性質に強く依存する
- hook は安全網であり、正しさの唯一の担保ではない。`egress-guard.sh` の冒頭に、検査対象と保証しない範囲を書いてある
