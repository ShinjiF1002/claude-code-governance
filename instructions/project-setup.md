# New Project Setup (2026-07-03 刷新)

1. `templates/CLAUDE-STARTER.md` をコピーして `active/{project}/CLAUDE.md` を作成
2. プロジェクト固有の domain 色、ルーティング、デプロイ設定を記入
3. **UI project の routing 正本は root `DESIGN.md` §0** — 新規画面・visual concept の生成 = stratum2、React/code 実装と DLS = stratum。採用手順・非交渉ルール・検証 commands は各 `active/{stratum2,stratum}/CLAUDE.md`。配布 mode (copy / file: / workspace) は最初の実 consumer 案件で user と確定する (B26)
4. UI default は inline first。3 画面以上で reuse 実需 (または 2+ consumer) になったら shared component へ抽出
5. **Clarity (`archive/inactive-active-2026-07-24/clarity`) / Lucent (`archive/inactive-active-2026-07-24/lucent-ui`) は凍結 legacy** — 新規採用不可。既存 consumer の bug fix + gap-fill のみ許可 (歴史値参照: `archive/lucent-era/`)
6. 全成果物共通の中立原則: `design/jp-typography.md` / `design/writing.md` / `design/color.md` (root `DESIGN.md` が入口)
