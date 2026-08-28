# Modulator_Su 移植計画

> 策定: 2026-07-28 · 更新: 2026-07-28（アルゴリズム特定）

## 概要

[Aodaruma/Modulator](https://github.com/Aodaruma/Modulator) を AviUtl2 に移植し、`@Glitch_Su.anm2` に `@Modulator` として追加する。

## 原作の背景

| レイヤー | 概要 |
|----------|------|
| [Modulation 2](https://aescripts.com/modulation/) (Zaebects) | AE 用商用プラグイン。画像に FM 変調をかけてアナログ歪み風エフェクトを生成 |
| [GenerateMe FM](https://github.com/tsulej/GenerateMe/blob/master/fm/fm.pde) (Tomasz Sulej) | Processing によるオープンソース再実装。アルゴリズムのリファレンス |
| [Modulator](https://github.com/Aodaruma/Modulator) (Aodaruma) | AviUtl 用スクリプト。`Modulator.dll` を呼び出して同効果を実行 |

## コアアルゴリズム (GenerateMe FM より)

```
各走査線について:
  位相積分値 sig_int = 0
  直前の変調値   pre_m  = 0
  for 走査方向の各ピクセル:
    sig = pixel_value を [-max_phase, +max_phase] にマップ
    sig_int += sig                         // 位相積分（輝度→周波数）
    m = cos(omega * x + sig_int)           // FM 変調
    m = quantize(m, quantval)              // 量子化（任意）
    dem = abs(m - pre_m)                   // 微分復調
    pre_m = m
    dem = lpf1(dem); dem = lpf2(dem); ...  // カスケード IIR ローパス
    output = remap(dem, 0..255)
```

### キーパラメータ

| GenerateMe 名 | Modulation 2 名 | 意味 | 範囲 |
|---------------|-----------------|------|------|
| omega | Omega | 搬送波周波数。大きいほど波が細かくなる | 0.1〜200 |
| phase_mult | Phase | 変調深度。輝度が周波数に与える影響度 | 0.05〜50 |
| quantval | - | 量子化レベル。0=オフ、小さいほどグリッチが強くなる | 0〜256 |
| lpf_cutoff | Lowpass | ローパスフィルタのカットオフ。復調後のキャリア除去 | 0〜1 |

## AviUtl2 移植パラメータ設計

原作 Modulator のパラメータ名を尊重しつつ、FM アルゴリズムに即した形に再構成する。

```lua
--information:Modulator_Su v0.1.0 by Suzuke (原作: Aodaruma / GenerateMe)

--group:基本設定,true
--track@omega:Omega,0.1,200,100,0.1
--track@phase:Phase,0.05,50,5,0.01
--track@quantize:量子化,0,256,30,1
--select@direction:方向=0,横(左→右)=0,横(右→左)=1,縦(上→下)=2,縦(下→上)=3
--check@invert:反転,false
--group:

--group:フィルタ,true
--check@lpf1:低域1,true
--check@lpf2:低域2,true
--check@lpf3:低域3,true
--track@lpf4_val:低域4(可変),0,0.1,0,0.0001
--group:

--group:ブレンド,true
--track@opacity:不透明度,0,100,100,0.01
--check@hide_white:白線非表示,false
--select@color_mode:色空間=0,グレースケール=0,RGB=1,CMY=2,CMYK=3,HSV=4
--group:
```

| パラメータ | 型 | 範囲 | デフォルト | 説明 |
|-----------|-----|------|-----------|------|
| omega | track | 0.1〜200 | 100 | 搬送波周波数。高いほど波が細かくなる |
| phase | track | 0.05〜50 | 5 | 変調深度。輝度が周波数に与える影響 |
| quantize | track | 0〜256 | 30 | 量子化レベル。0でオフ |
| direction | select | 0〜3 | 0 | 走査方向 |
| invert | check | - | false | 出力反転 |
| lpf1〜3 | check | - | true | ローパスフィルタ ON/OFF |
| lpf4_val | track | 0〜0.1 | 0 | 可変ローパスフィルタ強度 |
| opacity | track | 0〜100 | 100 | 元画像とのブレンド率 |
| hide_white | check | - | false | 走査線先頭の白いアーティファクト抑制 |
| color_mode | select | 0〜4 | 0 | 処理する色空間 |

## 技術方針

### コンピュートシェーダー (`cs_modulate`)

走査線ごとの逐次処理が必要なため、1スレッド = 1走査線で実装。

```
[numthreads(1, 1, 1)]  // 1スレッド = 1走査線
cs_modulate:
  y = GroupID.y または GroupID.x（方向に依存）
  方向に応じて走査長さ N、対象行/列を決定

  // フィルタ初期化
  reset lpf1, lpf2, lpf3

  float sig_int = 0;
  float pre_m = 0;

  for i = 0 to N-1:
    pixel = src[pixel_index(i)]
    sig = map_luminance(pixel, min_phase, max_phase)
    sig_int += sig
    m = cos(omega_2pi * i + sig_int)
    if (quantize > 0) m = quantize(m, quantize)
    dem = abs(m - pre_m)
    pre_m = m
    if (lpf1_on) dem = lpf(dem, cutoff1)
    if (lpf2_on) dem = lpf(dem, cutoff2)
    if (lpf3_on) dem = lpf(dem, cutoff3)
    v = remap(dem, 0, 1)
    dst[pixel_index(i)] = invert ? 1-v : v
```

### 課題: IIR フィルタのスレッド間独立性

IIR ローパスフィルタは前サンプルに依存するため、各走査線の処理は完全に独立している必要がある。`numthreads(1, 1, 1)` で1走査線1スレッドにすれば問題ない。

### 色空間対応

- グレースケール: 輝度のみ処理
- RGB: R, G, B 各チャンネルを独立に処理
- CMY: C, M, Y チャンネル（R, G, B の補色）を独立に処理
- CMYK: C, M, Y + K を処理
- HSV: H, S, V を独立に処理 → 処理後 RGB に戻す

### 実装の簡略化方針

- **Phase 1**: グレースケールモードのみ実装（RGB の輝度を計算して FM → 結果を全チャンネルに出力）
- **Phase 2**: RGB/CMY/CMYK マルチチャンネル対応
- **Phase 3**: HSV 対応

## 実装手順

### Phase 1: 基本実装（グレースケール）

- [ ] `@Glitch_Su.anm2` に `@Modulator` セクション追加
  1. [ ] UI パラメータ定義
  2. [ ] HLSL コンピュートシェーダー (`cs_modulate`) — 1スレッド1走査線
  3. [ ] Lua グルーコード（方向分岐、定数バインド、dispatch 計算）
  4. [ ] ピクセルシェーダー (`ps_blend`) — 元画像と FM 結果のブレンド
  5. [ ] invert, hide_white, opacity 対応

### Phase 2: 検証・調整

- [ ] `luac -p` 構文チェック
- [ ] 実機動作確認
- [ ] 原作・GenerateMe との見た目比較

### Phase 3: 拡張

- [ ] RGB/CMY/CMYK 色空間対応
- [ ] HSV 色空間対応
- [ ] Phase 周期アニメーション対応（`obj.time` 連動）

### Phase 4: ドキュメント

- [ ] `.agents/progress/Modulator_Su.md` 作成
- [ ] `.agents/progress.md` 更新
- [ ] `README/Modulator_Su.md` 作成

## ファイル変更対象

| ファイル | 変更内容 |
|----------|----------|
| `@Glitch_Su.anm2` | `@Modulator` セクション追加 |
| `.agents/progress.md` | Modulator_Su 行追加 |
| `.agents/progress/Modulator_Su.md` | 新規作成 |
| `.agents/knowledge/scripts.md` | Modulator_Su 追記 |

## 参考実装

- [GenerateMe FM](https://github.com/tsulej/GenerateMe/blob/master/fm/fm.pde) — アルゴリズムの決定版リファレンス
- [modulate.kopanko.com](https://modulate.kopanko.com/) — Rust/WASM による Web 実装（挙動確認用）
- [zhangxiao6776/houdini-ofx-plugins](https://github.com/zhangxiao6776/houdini-ofx-plugins) — Houdini OFX 実装（パラメータ設計の参考）
- `@Glitch_Su.anm2` (既存 @PixelSorty) — CS の実装パターンを踏襲
- `@DataEffect_Su.anm2` — CS + PS 二段処理の参考

## 注意点

- **AI関与表記**: ai-disclaimer.md ルールに従い README に記載
- **ライセンス**: 原作 MIT (Aodaruma)、GenerateMe は Unlicense。本実装は MIT
- **obj.draw() 禁止**: aviutl2-scripting-principle.md に従い tempbuffer 経由で object にコピー
- **可読性優先**: style.md に従う（高速化指示があるまで）
