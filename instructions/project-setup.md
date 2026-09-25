# New Project Setup (2026-07-03 刷新)

1. `templates/CLAUDE-STARTER.md` をコピーして `active/{project}/CLAUDE.md` を作成
   - 複数の会話にまたがる作業になったら、`templates/STATE.md` から `STATE.md` を作る。所有者の決定の置き場が既存の計画・契約に無ければ、`templates/DECISIONS.md` から `DECISIONS.md` を作る（`docs/work-memory/INDEX.md`）
2. プロジェクト固有の domain 色、ルーティング、デプロイ設定を記入
3. **UI project の routing 正本は root `DESIGN.md` §0** — 新規画面・visual concept の生成 = stratum2、React/code 実装と DLS = stratum。採用手順・非交渉ルール・検証 commands は各 `active/{stratum2,stratum}/CLAUDE.md`。配布 mode (copy / file: / workspace) は最初の実 consumer 案件で user と確定する (B26)
4. UI default は inline first。3 画面以上で reuse 実需 (または 2+ consumer) になったら shared component へ抽出
5. **Clarity (`archive/inactive-active-2026-07-24/clarity`) / Lucent (`archive/inactive-active-2026-07-24/lucent-ui`) は凍結 legacy** — 新規採用不可。既存 consumer の bug fix + gap-fill のみ許可 (歴史値参照: `archive/lucent-era/`)
6. 全成果物共通の中立原則: `design/jp-typography.md` / `design/writing.md` / `design/color.md` (root `DESIGN.md` が入口)

## 配置と保持

恒久的な規約はCLAUDE.mdとinstructions/、設計の規範はdesign/、横断資料はdocs/、共有する資産はshared/へ置きます。
検証済みの外部知識はactive/research-compounder/、進行中の作業はactive/{project}/、終了または凍結した作業はarchive/{project}/を使います。
生成し直せる出力はoutput/{YYYY-MM-DD-HHMM}-{topic}/、セッション限りの一時ファイルはリポジトリ外の一時領域へ置きます。
templates/は雛形、examples/は参照例、learning/は学習資料、tasks/は作業記録に使います。
root直下にはリポジトリ全体の設定と統治ファイルだけを置きます。

終了・凍結・後継ありと記録したproject、または最終変更から45日経過したprojectは、移動の候補として報告します。
移動の実施は所有者の判断に従います。archiveは新しい作業の起点にしない場所であり、許可された既存consumerの保守まで禁止するものではありません。
output/は1作業1dirにします。作業を始めた時刻を先頭に置いた{YYYY-MM-DD-HHMM}-{topic}/の形でdirを新しく作り、既存のdirへ追記しません。日付と時刻はJSTの24時間表記、topicは英小文字とハイフンで中身が分かる語にします。例はoutput/2026-09-05-2053-worktree-cleanup/です。先頭を日時にするのは、名前順に並べた時が作業順になるようにするためです。
固定名で月ごとに追記する台帳はこの命名の対象外です。output/memory-monthly/とoutput/memory-capture-log/は、monthly_runner.pyとinstructions/workflow.mdがpathを固定しているため、名前を変えると検査と手順が壊れます。
2026-09-05より前に作ったdirは旧形式の{topic}-{YYYY-MM}/のまま残します。改名すると他の文書からの参照と、SHA256SUMSで固定した監査証拠が壊れるためで、新旧の混在は想定どおりです。
output/の中に再利用する道具を置きません。統治文書が参照するscriptは.claude/scripts/またはdesign/tools/へ移し、参照元を同時に直します。
検証記録や成果物はoutput/に残せます。参照されている記録は削除候補から外し、参照されるという理由だけで移動しません。
参照がなく90日を超えた出力は削除候補として示し、削除は所有者が判断します。
docs/にはMarkdownとschemaを置き、生成した画像、PDF、PowerPointは置きません。

配置の検査は既存の.claude/scripts/workspace_check.pyをmonthly_runner.pyから実行する仕組みを使います。
終了状態を機械点検にも渡す場合は、projectのCLAUDE.md（無い場合はREADME.md）の冒頭、第2階層見出しより前に `> 状態: **終了（根拠の日付等）**。` と書き、裁定原本への参照を添えます。状態語は「終了」「完了」「凍結」「後継へ移行」を扱います。これは既存判断を案内する表示であり、終了の承認を新たに作るものではありません。検査は先頭32行だけを確認し、本文の過去記録やcode例を現在の状態へ読み替えません。新しいcommitがあっても明示された終了状態は候補に残し、未commit変更中のprojectは従来どおり別枠にします。
検査は候補の報告であり、移動や削除の自動承認にはしません。
