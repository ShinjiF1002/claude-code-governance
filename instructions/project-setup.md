# New Project Setup (2026-07-03 刷新)

1. `templates/CLAUDE-STARTER.md` をコピーして `active/{project}/CLAUDE.md` を作成
2. プロジェクト固有の domain 色、ルーティング、デプロイ設定を記入
3. **UI project の routing 正本は root `DESIGN.md` §0** — 新規画面・visual concept の生成 = stratum2、React/code 実装と DLS = stratum。採用手順・非交渉ルール・検証 commands は各 `active/{stratum2,stratum}/CLAUDE.md`。配布 mode (copy / file: / workspace) は最初の実 consumer 案件で user と確定する (B26)
4. UI default は inline first。3 画面以上で reuse 実需 (または 2+ consumer) になったら shared component へ抽出
5. **Clarity (`archive/inactive-active-2026-07-24/clarity`) / Lucent (`archive/inactive-active-2026-07-24/lucent-ui`) は凍結 legacy** — 新規採用不可。既存 consumer の bug fix + gap-fill のみ許可 (歴史値参照: `archive/lucent-era/`)
6. 全成果物共通の中立原則: `design/jp-typography.md` / `design/writing.md` / `design/color.md` (root `DESIGN.md` が入口)

## 配置と保持

恒久的な規約はCLAUDE.mdとinstructions/、設計の規範はdesign/、横断資料はdocs/、共有する資産はshared/へ置きます。
検証済みの外部知識はactive/research-compounder/、進行中の作業はactive/{project}/、終了または凍結した作業はarchive/{project}/を使います。
生成し直せる出力はoutput/{topic}-{YYYY-MM}/、セッション限りの一時ファイルはリポジトリ外の一時領域へ置きます。
templates/は雛形、examples/は参照例、learning/は学習資料、tasks/は作業記録に使います。
root直下にはリポジトリ全体の設定と統治ファイルだけを置きます。

終了・凍結・後継ありと記録したproject、または最終変更から45日経過したprojectは、移動の候補として報告します。
移動の実施は所有者の判断に従います。archiveは新しい作業の起点にしない場所であり、許可された既存consumerの保守まで禁止するものではありません。
output/の中に再利用する道具を置きません。統治文書が参照するscriptは.claude/scripts/またはdesign/tools/へ移し、参照元を同時に直します。
検証記録や成果物はoutput/に残せます。参照されている記録は削除候補から外し、参照されるという理由だけで移動しません。
参照がなく90日を超えた出力は削除候補として示し、削除は所有者が判断します。
docs/にはMarkdownとschemaを置き、生成した画像、PDF、PowerPointは置きません。

配置の検査は既存の.claude/scripts/workspace_check.pyをmonthly_runner.pyから実行する仕組みを使います。
検査は候補の報告であり、移動や削除の自動承認にはしません。
