# Workflow Orchestration

## Plan Node Default

非自明な作業では、目的、対象、依存先、前提、検証、停止条件を計画に示してください。
既存のMarkdown計画か、実行ツールの計画機能を使います。同じ判断を二重に承認させません。
複数セッションにまたがるまとまった実装は、全体計画を批判的に確認し、必要な方針承認を先に得ます。
既に承認された詳細作業は、その範囲で進めます。新しい方針や範囲が必要になった時だけ確認します。
「全部」「網羅的」という依頼で、選ぶ軸によって成果物が変わり、対話できる場合だけ選択を求めます。
範囲が事前指定されている場合や非対話実行では全範囲を扱い、除外理由を成果物へ記録します。
禁止条項と例外は同じ節に置きます。外部承認、接続、CIなどの前提は現物で確認し、使えない場合の扱いも示します。
計画が異なる横断要件で繰り返し却下される場合は、Doom Loop Detectionに従い、要件を一括して確認します。

## Critical Audit Before Execution

計画を立てたら実行前に批判的監査を行う:

- 各ステップに見落とし・前提の誤りがないか
- より効率的・安全・エレガントなアプローチがないか
- 既存コード・パターン・ユーティリティで再利用できるものがないか
- 変更の影響範囲と副作用を漏れなく評価したか

問題を発見した場合は計画を修正してから実行に移る。

## Context And Delegation

- **Subagent default 可 (条件付き)**: read-only 探索は subagent 可。ただし bounded-scope の file Read で output を main が直接使う場合は main の parallel Read (1 response 複数 Read) を優先。subagent は (a) 中間 output が context を汚染する規模 (b) independent judgement が要る (c) summary 自体が成果物、のいずれかで使う。委譲成果物は現物 Read で裏取りしてから採用する
- **Subagent 明示許可必須**: destructive / cross-repo write / settings 変更 / hook script 変更 / root または project-local の governance・instruction file への write。user の実装依頼による task-level authorization は project-local の product code・test・成果物文書に限る
- 委譲前に、目的、読んでよい資料、書込先と禁止先、必要な正本、受入条件を渡します。親の全会話、output style、memoryが継承されるとは仮定しません。単独の同一会話内で役割を切り替えた評価は、独立したagentの検証と区別します。
- 1タスク1サブエージェントで集中実行 (個別 subagent 内では task focused)
- **並列実行は worktree で分離 (明示 authorize)**: 互いにファイル衝突しうる write 作業を複数並行で進める場合は 利用中の環境で使えるworktree機能により隔離してよい。Claude Codeの `EnterWorktree` は提供されている場合に限る。本項が project instruction として EnterWorktree の使用条件 (「user か CLAUDE.md/memory で明示言及された時のみ」) を満たす。read-only の並列 search/read は subagent fan-out で足り worktree 不要 — write 衝突がある時だけ使う
- **共有 SSOT への melt-in 前に working tree を diff**: 複数セッション / 別 AI が同 repo を並走しうる。`instructions/`・`.claude/skills/`・`.claude/settings.json`・`CLAUDE.md`/`SOUL.md` 等の共有ファイルを編集する前に `git status` / `git diff` で並行セッションの未コミット編集を確認し、相手の変更の上書き・矛盾導入を避ける ([review against working tree] の延長)。drift が生じたら handoff の前提を疑い live 現物を正とする
### 読取量と引き継ぎ

大容量の文脈を扱える環境と、それより小さい環境を区別して計画します。
現在のモデルと実行ツールが実際に表示する残量や出力制限、読了状況、理解の劣化を確認してください。表示されない残量や内部token数を計測済みとは報告しません。
固定の行数や使用率だけを理由に継続や分割を決めません。
大容量環境でも、過大な出力や重要事項の想起漏れがあれば分割します。容量の小さい環境では、関連する最小単位を先に切り出します。
分割する時は、資料の範囲を一覧化し、共通の契約と、分割をまたぐ依存関係を後から確認します。
引き継ぎには、実際の作業状態、変更ファイル、検証結果、未解決事項、次の入口条件を残します。
作成前にgit statusと差分を確認し、HEADと未確定の作業状態を混同しません。
判定の証拠は対象の作業状態に対応させます。再実行と既存証拠の再利用条件は「Verification Before Done」に従います。
変動するHEADのhashだけへ依存せず、branchの関係と確認時点を記録します。過去時点のhashは履歴として明示できます。

## Active Recall

harness が surface する recalled memory + MEMORY.md index (Technical/Tooling は MEMORY-technical.md) を起点にし、非自明タスクでは関連 memory 本文まで確認する (trivial タスクは index 判断のみで可)。外部知識の常設層は `active/research-compounder/` — 調査の起動は `docs/research-playbook.md`。Obsidian wiki は凍結され query routing は失効した。routine の grep 先にしない (過去経緯の調査で必要な場合の条件は `instructions/wiki.md`)。

現在の明示的な依頼と実物を確認し、記憶だけで現在の状態を断定しません。
実物は実装の状態を示すもので、承認済みの方針を更新した証拠とは限りません。
記憶と実物が食い違う場合は、事実の訂正と方針の変更を分け、承認元を確認して現在の案内を直します。

User Minimal Workflow: user の能動的タスクは通常実行と `/session-distill` の 2 つだけ — gate check・memory 判定・recall 強化は Claude 側で担う。

## Self-Improvement Loop

ユーザーの修正は、再利用可能で、今回許可された保存範囲に入る場合に限り、記憶の候補として記録します。恒久規則への昇格候補は、ユーザーが今後も適用すると明示した場合、または独立した複数セッションで同型の修正が再発した場合に絞ります。繰り返しの発生自体を、規則や書込範囲の変更承認とは扱いません。session-distillによる保存は、そのskillで定める採用判断後に行います。単発の作業固有の修正は、その成果物に閉じます。
明示依頼がない限り、Workflow / skill / memory 改善は現在の product 成果物を直接改善する場合のみ実施する。改善が独立タスク化した時点で drop / later / implement now を user に提示する。

## Workflow Script Mechanics

- 委譲先のモデルは、承認された能力条件を満たす設定にします。軽量agentの既定値による意図しない格下げを避け、指定値と実行記録を分けて確認します。実行記録が得られない場合は「未確認」とします。異なるモデルを名前だけで「main-loop以上」と判定せず、必要な能力条件を確認できない委譲は主担当で処理するか、判断が必要な点を戻します。
- 共有の正本へ書き込む担当は主担当一人にします。委譲先は原則として指摘と成果案を返します。既に許可された直書きの例外を使う場合は、専用の出力pathと書込禁止先を明示し、終了後に主担当が現物と差分を照合します。専用pathであっても、統治・設定・hookなど別途明示許可が必要な対象の条件は変わりません。
- 巨大 free-text を schema (StructuredOutput) で返させない。heavy workflow の並列起動はしない (逐次)
- 「0 findings / all green」集計は agent transcript で裏取りしてから報告する
- 長時間の外部タスクは polling watcher でなく、active runtime の background execution で包む (Claude Code = `run_in_background` Bash)。background execution が無い runtime では foreground 実行か明示的な task boundary を使う

## Memory の鮮度と失効

記憶の保存・訂正・月次保守を行う時は [memory-maintenance.md](memory-maintenance.md) を読む。Claude側のmemory保守と両Desktopの識別情報収集の範囲、保存許可、既存runner・固定pathは同文書に従う。通常の作業では保守詳細を通読しない。

## Desktopでは、普段の依頼が成果物まで到達するかを確認する

Claude CodeはDesktopのCodeタブ、Codexは普段使うLocalのprojectを起点にする。AIがcwd、Git root、対象projectの契約、実際に読んだ規則のpathを確認する。所有者に内部の端末コマンドを操作してもらう前提にしない。自動注入、明示読取、未観測は区別し、アプリの保存値や選択表示だけで実効設定を断定しない。

変更前後の行動比較は、それぞれ新しい独立したDesktop会話で、同じ入力とfixture開始状態を用いて行う。編集した会話の残留文脈や、期待する分岐を付け足した入力を自然な発動確認に使わない。変更前を試せない場合は比較NOT_RUNとし、変更後の行動結果は別に判定する。

指示やskillを変更した場合は、関係する代表課題（読取のみ、限定修正、重要計画のレビュー、似た語への誤発動、採用済み範囲の継続、保存しない振り返り）を確認する。skillの発見・本文到達・対象分岐・全手順は別の結果として記録する。小変更へ全面orchestratorを無理に起動しない。UIの検証が対象なら、現在使えるブラウザ経路で表示・入力・エラー・証拠を確認する。新しいCLIやpluginの導入は、その不足と許可を確認してから行う。

各アプリの試験はPASS / FAIL / NOT_RUN、非公開の実効情報はUNOBSERVEDとして別記する。内部情報が見えなくても、明示読取と必要な行動でタスク自体の合否は判断できる。片方を試せなければその受入を残し、独立した実装・検査は進める。既存の無関係な会話へ試験を投入せず、新しいユーザー所有タスクの作成は実行ツールが求める許可に従う。

## 外部レビュー用の添付は、ローカルで梱包して出所を残す

レビュー添付の梱包・返却レビューの原本照合を行う時は [review-bundles.md](review-bundles.md) を読む。既存のreview_bundle.pyによる出所・機密分類・件数・改変の確認を使う。

## Verification Before Done

- 通常変更は影響範囲の検査を行い、段階完了・提出はprojectのCLAUDE.mdと承認済み契約が指定するgateを実行する。文書だけの裁定で無関係なアプリbuildを要求しない。明示された全体gate・fresh実行は省略しない
- 全ゲート通過後「シニアエンジニアが承認するか？」と自問
- production code / typed logic の bug は reproduction test を先に書き、fail を確認してから fix する
- design / UI / docs / 主観判断系で repro test が無意味な場合は skip
- 完了 verify の grep は negative pattern (universe を定義し、許容 set 以外が 0 hit) を default にする。自分が enumerate した list での positive grep は列挙漏れを永遠に検出できない。bootstrap 直後の lint/test/build は config 不在で silent pass し得る — 一度実際に error が出る状態を確認するまで信頼しない
- review / handoffの証拠は未commit差分を含む対象の作業状態に対応させる。既存証拠は、作業状態・検査定義・依存関係・実行条件の一致を確認でき、契約がfresh実行を要求しない場合だけ再利用できる。HEAD一致だけでは不足する。対応不明の部分と明示されたfresh gateは再実行し、buildが関係する変更では現working treeから取得する。稼働中serverや古いHEAD buildの画面をそのまま証拠にしない
- UI / design は機能 test 通過 ≠ 完了。実コンポーネント + app context + screenshot + design SSOT Read を完了 gate にする
- 委譲成果物 (subagent / workflow / Codex) は独立検証 (現物 Read / tsc・build / fresh diagnostics) で裏取りしてから完了宣言する
- 注: CLAUDE.md / instructions の gate 記述は context であり enforcement ではない。deterministic 化したい project は per-project opt-in で Stop hook に script gate を配線できる (root 共通 Stop hook は作らない)

## Governance Commit Cadence

- 承認された統治ファイルの変更では、本節の既存の委任に基づき、そのセッションの変更pathまたはhunkだけをstageし、git diff --cachedを確認してローカルcommitします。分析依頼だけでは実施しません。他の変更と分離できない、または所有者がcommitを禁止した場合は実施せず、未commitのpathと理由を報告します。pushや公開は別の承認に従います。

## Generator-Evaluator Separation

- 非自明な変更は、生成と評価を別の思考フレームで実行する
- `/critical-review` は回数ではなく論点収束で判断する。同一targetで3 round以上続く場合はConverged / Continue / Pendulum / Controlled Accretionを明示する。新しい判断がなく収束した分析は結果提出で完了し、承認済みの実装・検証が残ればその作業へ進む。収束だけを理由に追加レビューの選択を求めない
- 明示された長時間の自律継続中は、この文書の「長時間の自律継続」に従います。収束状態は記録しますが、未委任の判断を自動承認する理由にはしません。

## Context 手段の使い分け (判断基準のみ — 機能解説は harness が知っている)

- tool呼出3+回の経路が失敗と判明したら、同じ原因への効果のない反復か、新しい証拠・解決があるかを見直す。進展がなければ再計画し、許可範囲で経路を切り替える。Claude Codeで利用可能な場合は `/rewind` と改訂promptを提案できるが、手動専用操作を自動実行しない
- 文脈が逼迫したら実行環境で使える圧縮・引継ぎ手段を使う。Claude Codeの `/compact <focus>`、無関係な作業への `/clear` は、その機能の利用条件に従う。Codexに同名toolがあるとは扱わず、新しいユーザー所有タスクの作成には実行toolの許可条件を守る
- 圧縮時の優先保持: テスト結果・エラーメッセージ / 変更 file 一覧と内容 / 未解決課題と次アクション / DESIGN.md・CLAUDE.md のルール参照

## Doom Loop Detection

以下は停滞を見直すきっかけとする。同じ原因への効果のない反復か、新しい証拠・解決があるかを確認し、進展のない経路を続けない。安全な許可範囲で再計画できれば進め、追加の許可や外部状態の変更が必要なら、その理由と影響範囲を示して止める:

1. Same-file churn — 同一ファイルを4+回編集 (テストパスなし)
2. Revert cycling — 類似の変更を取消→再適用の繰り返し
3. Error whack-a-mole — 1つ修正すると別の同ファイルエラーが発生
4. Scope creep spiral — 各修正が「あと1つだけ」の追加変更を要求
5. Plan-rejection loop — 計画の却下 (利用可能な環境ではExitPlanModeを含む) が 2 回連続し、却下理由が毎回別の新規 cross-cutting 要件である場合。plan の修正を続けず、横断要件を一括収集 (全軸 checklist 提示 → user 確定) して SSOT に 1 回で反映し、kickoff plan は最小に戻す

## 長時間の自律継続

長時間の自律継続を明示された場合だけ適用します。「続けて」だけでは開始しません。
開始時に、対象、許可された操作、終了条件、実行環境で使える継続手段を確認します。
同じ成果物への同じ批判は繰り返しません。新しい判断材料が出ない場合は、未確認の領域、別の関係者、反対の前提、別の抽象度へ観点を変えます。
重要な外部事実に依存する場合は、観点を変える前に一次情報を再確認します。前提の誤りの修正を優先します。
計画・検証・機密・作業範囲・承認の条件は、継続中も有効です。
所有者の停止指示に従います。実行環境が継続を支えられない場合や許可範囲を使い切った場合は、その制約と引き継ぎ先を示します。
実際に起動していない継続処理を、背景で動いているとは報告しません。
