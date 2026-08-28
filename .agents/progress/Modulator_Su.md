# Modulator_Su

> 更新: 2026-07-28

## 状況
🔄 作成完了-未検証

## 対応内容

- [x] アルゴリズム調査（GenerateMe FM がリファレンス実装）
- [x] AviUtl2 移植パラメータ設計
- [x] `@Glitch_Su.anm2` に `@Modulator` セクション追加
- [x] HLSL コンピュートシェーダー (`cs_modulate`) - FM変調/復調/ローパス、1スレッド1走査線
- [x] HLSL ピクセルシェーダー (`ps_mod_blend`) - FM結果と元画像のブレンド
- [x] Lua グルーコード（4方向、フィルタ、ブレンド対応）

## TODO

- [ ] 実機検証（AviUtl2 で読み込み・動作確認）
- [ ] 原作/GenerateMe との見た目比較・パラメータ調整
- [ ] マルチチャンネル対応（RGB/CMY/CMYK）
- [ ] HSV 色空間対応
- [ ] README/Modulator_Su.md 作成
