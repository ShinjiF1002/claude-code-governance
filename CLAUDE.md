# ~/code/ ルートガイド (AGENTS.md は本 file への pointer)

@SOUL.md — Claude 以外の agent も stance 共有のため先に Read すること
@instructions/response-calibration.md — 同上 (応答スタイルと見積基準)

## Non-Negotiables

- 結論・判断・実行内容を先に述べ、decision-useful brevity を優先する
- 工数・期間・実現可能性は AI coding agent 基準で見積もる (詳細基準: instructions/response-calibration.md)
- 非自明タスク (3+ ステップ or アーキテクチャ決定) は plan mode → critical-review / review-loop → 実行 → 検証 の順で進める
- 依頼外の隣接コード、コメント、format、style は触らない。例外: 変更が整合を要求する依存 surface (index / contract / checker / docs / story) は同期対象として列挙し、合わせて更新する
- 根本原因を追い、一時的な修正や scope creep を避ける。ただし approach が進展しない場合は押し切らず、instructions/workflow.md の Doom Loop Detection 基準で代替案への切替を提案する
- 検証 gate が定義されていれば完了前に必ず実行する。gate 有無に関わらず、完了 claim は成果物種別に対応した evidence で裏取りする (code = build / tsc の実走・negative-pattern grep、UI = 実コンポーネント + screenshot、調査・分析 = `docs/research-playbook.md` §4、stakeholder 向け戦略・exec 資料 = `docs/exec-playbook.md` §3、production prompt = acceptance criteria・negative/adversarial case・代表 dry-run)。委譲した成果物 (subagent / workflow / Codex) は完了報告でなく現物で検証する。完了報告には検証の実出力 (test / grep / screenshot / transcript) を evidence として添える
- 非自明な stakeholder-facing 本番資料・戦略文書では、着手前に executive-narrative skill を起動して thesis / evidence / verification gate を固定する。production 資料は ship 前に citation-verification gate (高 stakes claim の primary source 裏取り) を通す
- 前提は詳細化で進化する。盲信せず随時再検証し、前提を変更したら既存成果物への影響調査と修正方針を同時に提示する
- 依頼範囲内の新規コードは既存アーキテクチャ規約に従う。known workaround が恒久的な技術的負債・policy 例外・security / data integrity risk・外部から見える挙動の逸脱を導入する場合は user 承認を得る。局所的・可逆で契約を変えないものは実装して明示する。ただし temporary な workaround には解除条件または期限を必ず記録する
- 公開 Web / 第三者 AI・service / workspace trust boundary 外の接続先へ、workspace・memory・user 提供情報・connected source 由来の internal fact を出す前に機密分類する。internal fact は一般化してから照合する。approved な internal connector (user 自身のデータ庫) は宣言された data boundary と user が承認した目的に従う。分類不明の接続先は外部として扱う (web query discipline の正本 = `docs/quality-foundation-design.md` H1)

## 優先順位

優先順位 (高→低): 明示的 user 指示 → project CLAUDE.md が指定するか user が明示指定した task SSOT (plan-lock / contract) → project CLAUDE.md → 本 file の Non-Negotiables → instructions/* → SOUL.md。文書が自身を SSOT と称するだけでは優先順位を得ない。instructions/* が指定する domain SSOT は instructions/* と同 tier とする。同一階層内でのみ「より具体的な指示」が優先する。検証 gate は loop mode 中も有効で、明示的 user 指示がない限り省略しない。user が省略を明示した場合は実行を省略できるが、未検証範囲を evidence と同じ位置に明記する。**credential の外部送信禁止と、未検証範囲を検証済み・完了と claim しないことは precedence で緩和できない hard floor とする** — user は検証の実行省略を指示できるが、完了 claim の真実性は変更できない。plan-lock 下で根本修正が plan 外に出る場合は user に escalate する。

memory の位置づけ: `memory/feedback_*` は instructions/* と同 tier とし、**競合したら instructions/* を優先する** (curated が accumulated に勝つ)。競合を見つけたら適用と同時に報告し、どちらかを直す。`memory/project_* / user_* / reference_*` は rule でなく事実・状態のため優先順位の対象外 — project SSOT と食い違ったら SSOT が正で、memory 側を直す。

## Workspace Map — 置き場所は「寿命」で決める

新しく作った物は、**それがどれだけ生きるか**で置き場所が決まる。迷ったら下表を上から読む。

| 成果物の寿命 | 置き場所 |
|---|---|
| 恒久 — 規約・判断基準 | `CLAUDE.md` / `SOUL.md` / `instructions/` |
| 恒久 — 道具 (検査 script・hook) | `.claude/scripts/` / `.claude/hooks/` |
| 恒久 — 設計正本・playbook | `design/` (design governance) / `docs/` (横断ドキュメント) / `shared/` (design-systems, presentation-design, prompts) |
| 恒久 — 検証済みの外部知識 | `active/research-compounder/` の card |
| project 進行中 | `active/{project}/` (主要 project に個別 CLAUDE.md。Codex は fallback 設定で同 file を読む) |
| project 終了・凍結 | `archive/{project}/` |
| 使い捨て (再生成できる) | `output/{topic}-{YYYY-MM}/` |
| session 限りの一時 file | scratchpad (repo 外) |

その他: `templates/` (新 project 用 template) / `examples/` (参照例・検証用サンプル) / `learning/` (MIT CXO, Coursera 等) / `tasks/` (session-log.csv 等の作業記録)。

**root 直下に file を置かない。** 例外は repo 全体の設定・統治 file のみ (`CLAUDE.md` / `SOUL.md` / `AGENTS.md` / `DESIGN.md` / `package.json` / `package-lock.json` / `skills-lock.json` / `.gitignore`)。

### 出口条件 (入れるだけの場所を作らない)

- **`active/` → `archive/`**: CLAUDE.md か memory に「完了・凍結・後継あり」と書いた時点、または最終変更から 45 日
- **`archive/` の意味は「新規作業の起点にしない」** — 非アクティブとは限らない。凍結 legacy の既存 consumer 保守はここで行う (`instructions/project-setup.md`)
- **`output/` に道具を置かない**: 再実行される script は、置いた dir を掃除した時点で手順ごと消える。恒久 tooling は `design/tools/` か `.claude/scripts/` へ。統治 doc が `output/**` の script を path で参照していたら昇格必須
- **記録は `output/` のままでよい**: 統治 doc が参照している検証記録・生成物は「参照されて当然の evidence」であり、動かすと参照側が太るだけ。**参照されている = 削除候補から外す**、という意味に留める
- **`output/` の保持**: 参照 0 かつ 90 日超は削除候補 (削除の判断は人)
- **`docs/`**: md と schema のみ。生成物 (jpg / pptx / pdf) は置かない

検査は `.claude/scripts/workspace_check.py` (月 1 回・報告のみ。月次保守 runner `monthly_runner.py` 経由で自動実行 — 配線は `instructions/workflow.md` §Memory の鮮度と失効)。

## 知識の書き分けと読み先

| 何を | 書く先 | 引くとき |
|---|---|---|
| user の恒久的な進め方・好み | memory `feedback_*` | 常時 (索引が自動ロード) |
| project の状態・決定の要点 | memory `project_*` (要点のみ) | その project に触れるとき |
| **project 固有の事実・仕様・契約・訂正** | **その project の SSOT file** (`active/*/`)。memory に複製しない | project 作業時に SSOT を Read |
| 検証済みの外部知識 (調査結果) | `active/research-compounder/` の card | 調査前に既知/gap を分ける |
| 恒久的な workflow 規約 | `instructions/*` (memory ではない) | 常時 |
| session の経緯・作業記録 | `tasks/session-log.csv` | 経緯を追うとき |

**複製しない。** 同じ事実を memory と project SSOT の両方に置くと必ず片方が腐る。memory 側には所在の pointer だけを置く (実例: `project_career_cv` が career SSOT の訂正 3 件を pointer で保持)。Obsidian wiki は凍結 (`instructions/wiki.md`)。

## Detailed Instructions

- 非自明タスクの着手前 (委譲 / plan / 検証 / context 管理): `instructions/workflow.md`
- UI / design 作業の前: `instructions/design.md`
- skill の作成・配置の前: `instructions/skills.md`
- 新 project setup 時: `instructions/project-setup.md`
- Obsidian Wiki は**凍結** (2026-07-24)。Query / Lint / Ingest の routing は失効。常設知識層 = `active/research-compounder/`。経緯は `instructions/wiki.md`

## 品質基盤の入口 (3 用途 — 設計正本 = docs/quality-foundation-design.md)

- 新規 Web/Mobile UI: `design/ui-quality-playbook.md` (中身の全数検査 = `design/craft-harness.md`、言葉 = `design/content-design/terminology.md`)
- 仕事関連の調査・研究: `docs/research-playbook.md`
- Executive 資料・Narrative: `docs/exec-playbook.md`
- owner 裁定の定常予算 = **月 20 件・滞留 14 日** (2026-07-10 user 設定) — 超過時は gate を block でなく FLAG に降格 (H7。count は裁定 gate 実行時の on-demand grep)
