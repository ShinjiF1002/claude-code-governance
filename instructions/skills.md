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
- canonical本文を更新した時は、同じ採用単位でbridgeの参照先と有効なdescriptionを確認します。symlinkの参照先が変わらなければ、本文の変更だけを理由にbridge自体を書き換える必要はありません。pointer-stubの説明や参照が変わる場合は、その箇所も同期します。stageとcommitは既存の承認済み委任に従います。

## Commands / Plugins

- `.claude/commands/*.md` は冒頭に SSOT header を置く。bank-* command の既存 pattern を規範にする
- project で使う plugin は repo settings.json に置く。user scope は workspace 横断 utility のみ
- Personal scope に置く場合は、他 workspace へ漏れてよい machine-global tool かを明記する
- 配置場所だけで管理主体を決めません。symlinkの実体、配布元、更新方法を確認し、plugin cacheやsystem skillを直接編集しません。利用者管理の指示で補える内容はそこへ書き、配布物の更新・無効化・置換は、対応機能と対象を確認してから許可された範囲で行います。
- 同名のskill、独立した貼り付け用文書、テンプレートは、本文が同じでも適用場面を別に確認します。実際に選択されたskillのpathと参照先を記録し、別配置の本文を読んだ証拠へ流用しません。
- Desktopでの到達確認では、自然な日本語の依頼と、語が似ていても発動不要な依頼を分けます。発見、canonical本文の読取、今回使う分岐、全手順の完遂を同じ合格にしません。確認できた誤発動・未発動がある場合だけ、所有者管理のdescriptionや本文を局所修正し、変更した経路を再確認します。pointer-stubの読取だけでcanonicalも読んだとは報告しません。
- skill内の接続設定、認証、追加権限、有料API、公開の手順は、その操作の許可を意味しません。利用不能な機能を使えるとは仮定せず、許可された代替だけを使います。

## 技術skill・配布元資料を使う時の境界

skillのMUST、NEVER、ASK、コード例、推奨値は、対象の製品・版・作業・設計条件に合うかを先に確かめます。今回の明示的な依頼、承認済みの設計、機密保護、許可範囲を上書きする権限はありません。既に分かる条件は聞き直さず、適用できない例は理由を示して使いません。

install、認証、課金、外部通信、CI実行、commit、push、公開、権限昇格、sandbox無効化、processの強制終了は、参考手順にあるだけでは許可されません。ログ、HAR、trace、環境変数、cookie、認証状態を保存・送信する前に、保存先と情報区分を確認し、秘密値を表示しません。

mockや架空データでの合格を実接続の合格と扱いません。対象0件、全件skip、未実行、検査故障、欠けた集計、非数、期待した失敗、再試行後の成功は、その状態と対象範囲を残します。性能の参考値やサンプルの「検証済み」を、この環境の実測値にしません。

同名skillが複数ある場合は、実体path、管理元、適用版を確認します。配布元管理のcache・system skillは直接編集せず、この入口と既存のworkspace規則で適用条件を示します。技術内容に修正が必要なら、所有者管理の実体と許可範囲を特定してから別変更として扱います。

## accessibilityのコントラスト単位の局所修正

2026-09-05の所有者の修正依頼に基づき、`.claude/skills/accessibility/SKILL.md`のコントラスト節の2箇所を利用者管理の局所差分として維持します。配布元は引き続き`addyosmani/web-quality-skills`です。`skills-lock.json`の導入時の記録は保持し、局所変更を配布元の更新と偽ってhashを書き換えません。Codex側の`.agents/skills/accessibility`は同じ実体へのsymlinkです。

大きな文字の閾値は通常18ptまたは太字14ptで、CJK字体ではそれに相当する大きさを確認します。CSS換算は18pt = 24px、14pt = 56/3pxです。AA/AAAの比率は変えません。根拠は[W3Cのコントラスト解説](https://www.w3.org/WAI/WCAG22/Understanding/contrast-minimum.html)です。

このskillを更新・再取得する前に、現行の局所差分をGitから確認して保全します。上流版にも正しいpt基準が含まれるかを比較し、未訂正なら同じ2箇所の局所修正を再適用してから更新完了とします。更新ツールへ無条件に上書きを任せません。上流で同じ修正を確認できたら局所差分と本節の保持指定を外せます。復旧時もskill全体を古い版へ戻さず、この2箇所だけを対象にします。
