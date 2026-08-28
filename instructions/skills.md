# Skill Management

- Skills の description は「何をするか。いつ使うか。」の2文構成にする
- 新規 Skill 作成時は必ず既存 skills の配置先を確認してから scope を決定する

| Scope     | Path                                      | 配置基準                                                                 |
| --------- | ----------------------------------------- | ------------------------------------------------------------------------ |
| Workspace | `~/code/.claude/skills/`                  | 複数プロジェクトで共通 (critical-review, review-loop, session-distill)   |
| Project   | `~/code/active/{project}/{.claude/skills,skills}/` | 特定プロジェクト専用 (bank-ai-weekly, project-local workflow helpers)    |
| Personal  | `~/.claude/skills/`                       | 原則使わない。例外は OS / machine-global tool (例: kanary) のみ          |

- Personal 例外 (machine-global tool) は home 側 SSOT `~/.agents/skills/<name>/` に本体を置き、`~/.claude/skills/` と `~/.codex/skills/` から symlink する (kanary, eli5)。workspace の SSOT 方向 (§Codex Bridge) とは逆になる

## Codex Bridge

- skill body の SSOT は `.claude/skills/` に置く
- `.agents/skills/` は Codex discovery 用 bridge とし、canonical への symlink または pointer-stub のみ許可する
- `.agents` 側に fork した本文を置かない。方向混在は禁止
- `.claude/skills/` と `.agents/skills/` を同時に更新・stage する。片側だけの commit は dangling symlink / stale fork を作る

## Commands / Plugins

- `.claude/commands/*.md` は冒頭に SSOT header を置く。bank-* command の既存 pattern を規範にする
- project で使う plugin は repo settings.json に置く。user scope は workspace 横断 utility のみ
- Personal scope に置く場合は、他 workspace へ漏れてよい machine-global tool かを明記する
