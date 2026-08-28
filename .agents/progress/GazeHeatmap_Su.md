# GazeHeatmap_Su

## 状況
実装済み v0.3.0 (未検証)

## 対応内容
- `@GazeHeatmap_Su.anm2` 実装完了
  - `cs_saliency`: 輝度分散 + エッジ強度による顕著性検出
  - `cs_blur_h` / `cs_blur_v`: 分離型ガウシアンブラー
  - `cs_accumulate`: フレーム間蓄積合成 (max ブレンド + 減衰)
  - `ps_heatmap`: 7種類のカラーマップ (Jet/Hot/Turbo/Viridis/Plasma/Inferno/Magma)
  - フレーム間状態永続化 (`_G.__GazeHeatmap_Su`)
  - シーク/巻き戻し検出による蓄積リセット

## TODO
- [ ] AviUtl2 上で実機検証
- [ ] CSV / インジェクション モード (外部データ入力)
- [ ] マウス録画モード
- [ ] ガウシアンスプラット方式 (点群散布)→ 現状は画像ベース顕著性マップ
- [ ] パラメーターインジェクション (`--value@PI`) 対応
