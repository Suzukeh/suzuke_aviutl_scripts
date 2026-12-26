# suzuke_aviutl_scripts

すずけが制作した AviUtl / AviUtl2 向けスクリプト集です。
試作・開発途中のファイルも含まれるため、利用可能な主なスクリプトは下記の一覧から参照してください。

新しい AviUtl2 向けスクリプト・ツールは、ほとんどを独立リポジトリで配布しています。

## AI利用について

本ソフトウェアの一部または全部はAIによって作成されています。問題や改善については私の責任感に従い誠実な対応をするつもりですが、私の能力を超えて対応不能なケースが生じうることをご理解ください。

## AviUtl2 向けスクリプト・ツール一覧（独立リポジトリ）

| 名称 | 種類 | 概要 | 配布・公開 |
| --- | --- | --- | --- |
| **IDgen_Su** | カスタムオブジェクト | UUIDv4 / NanoID など 8 種類のユニーク ID を表示 | [GitHub](https://github.com/Suzukeh/IDgen_Su) / [カタログ](https://a2cw.sevenc7c.com/package/Suzuke.IDgen_Su) |
| **3DGS_Su** | カスタムオブジェクト＋変換プラグイン | 3DGS（PLY / SOG）をカメラ同期で 3D 表示 | [GitHub](https://github.com/Suzukeh/3DGS_Su) / [カタログ](https://a2cw.sevenc7c.com/package/Suzuke.3DGS_Su) |
| **油絵_Su**（`AnisotropicKuwahara_Su`） | アニメーション効果 | 輪郭に沿った筆致の油絵加工（Anisotropic Kuwahara） | [GitHub](https://github.com/Suzukeh/AnisotropicKuwahara_Su) / [カタログ](https://a2cw.sevenc7c.com/package/Suzuke.AnisotropicKuwahara_Su) |
| **シネマティックライティング_Su** | アニメーション効果 | ティール&オレンジ・ブルーム・ビネット・レターボックスを一括適用 | [GitHub](https://github.com/Suzukeh/CinematicLighting_Su) |
| **Z変位_Su**（＋深度マップ_Su） | アニメーション効果＋汎用プラグイン | 画像の明るさや AI 推定深度でメッシュを Z 方向へ立体化 | [GitHub](https://github.com/Suzukeh/ZDisplacement_Su) |
| **XDoGLine_Su** | アニメーション効果 | XDoG / FDoG による線画・版画加工 | [GitHub](https://github.com/Suzukeh/XDoGLine_Su) |
| **レンズフレア_Su** | アニメーション効果＋カスタムオブジェクト | 光学レンズフレア（映像適用・単体配置の両対応） | [GitHub](https://github.com/Suzukeh/LensFlare_Su) |
| **Mathy_Su** | アニメーション効果 | 28 種類の数学的な曲線に沿った配置・軌跡描画 | [GitHub](https://github.com/Suzukeh/Mathy_Su) |
| **styleconf_Su** | Web ツール | AviUtl2 の `style.conf` をブラウザ上で編集・マージ | [GitHub](https://github.com/Suzukeh/styleconf_Su) / [エディタを開く](https://suzukeh.github.io/styleconf_Su/) |

## このリポジトリ内の主なスクリプト

### 導入方法

- **AviUtl2（`.anm2`）**: `data/Script/` 以下（例: `data/Script/Suzuke/`）に配置してください。
- **AviUtl（`.anm` / `.obj`）**: `AviUtl/script/すずけ` など `script` フォルダ内の適当な場所に、スクリプトと関連ファイルを配置してください。

| スクリプト | 対象 | 関連ファイル |
| --- | --- | --- |
| [WaveGradient_Su.anm2](https://github.com/Suzukeh/suzuke_aviutl_scripts/blob/main/WaveGradient_Su.anm2) | AviUtl2 | なし |
| [@VLL_Suzuke.obj](https://github.com/Suzukeh/suzuke_aviutl_scripts/blob/main/%40VLL_Suzuke.obj) | AviUtl | [char_height_list.csv](https://github.com/Suzukeh/suzuke_aviutl_scripts/blob/main/char_height_list.csv) |
| [斜めブラインド_Su.anm](https://github.com/Suzukeh/suzuke_aviutl_scripts/blob/main/%E6%96%9C%E3%82%81%E3%83%96%E3%83%A9%E3%82%A4%E3%83%B3%E3%83%89_Su.anm) | AviUtl | なし |
| [Hide.anm](https://github.com/Suzukeh/suzuke_aviutl_scripts/blob/main/Hide.anm) | AviUtl | なし |

### WaveGradient_Su（AviUtl2）

波形の境界線に沿って 2 色グラデーションを描画するアニメーション効果です。正弦波・三角波・矩形波・ノコギリ波・正弦波の絶対値・直線・ランダムの 7 種類に対応します。

[解説](README/WaveGradient_Su.md)

### 身長補助線 `@VLL_Suzuke.obj`（AviUtl）

所属するサークル（VLL）向けに制作した、キャラクターの身長の目安となる補助線を引くカスタムオブジェクトです。主なキャラクターの身長をプリセットに登録しています。

[解説](README/身長補助線/README.md)

### 斜めブラインド_Su.anm（AviUtl）

tim さんの [斜めブラインド(改)](https://www.nicovideo.jp/watch/sm17155254) を改変し、基準の範囲を広げたアニメーション効果です。使い方は元スクリプトと同様です。

より広い範囲が必要な場合は、スクリプト内の `--track3:基準,-1000,1000` の値を変更してください。

### Hide.anm（AviUtl）

レンダリング時・プレビュー時・常時非表示を切り替えられるアニメーション効果です。

## 独立リポジトリへの移行案内

- [Z変位_Su](README/Z変位_Su.md) / [深度マップ_Su](README/深度マップ_Su.md) → [ZDisplacement_Su](https://github.com/Suzukeh/ZDisplacement_Su)
- [シネマティックライティング_Su](README/シネマティックライティング_Su.md) → [CinematicLighting_Su](https://github.com/Suzukeh/CinematicLighting_Su)

## ライセンス

他に原著作者が存在するものはそのライセンスのコピーレフト、そうでないものは MIT License です。

<details>
<summary>MIT License（全文）</summary>

Copyright 2024 Suzuke

Permission is hereby granted, free of charge, to any person obtaining a copy of this software and associated documentation files (the "Software"), to deal in the Software without restriction, including without limitation the rights to use, copy, modify, merge, publish, distribute, sublicense, and/or sell copies of the Software, and to permit persons to whom the Software is furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM, OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE SOFTWARE.

</details>
