# suzuke_aviutl_scripts

すずけのスクリプトを雑多に置いています。

作り途中でGitHubを使ったためゴミが散らばっています。

以下のもの以外はまだゴミ。
```
身長補助線@VLL_Suzuke.obj
斜めブラインド_Su.anm
Hide.anm
IDgen_Su (ID生成)
WaveGradient_Su
Z変位_Su
```

ライセンスは、他に原著作者の存在するものはそれのコピーレフト、そうでないものはMITライセンスとしておきます。
<details>
  Copyright 2024 Suzuke

  Permission is hereby granted, free of charge, to any person obtaining a copy of this software and associated documentation files (the "Software"), to deal in the Software without restriction, including without limitation the rights to use, copy, modify, merge, publish, distribute, sublicense, and/or sell copies of the Software, and to permit persons to whom the Software is furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM, OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE SOFTWARE.</details>

スクリプトの一部はAIによって作成されています。問題や改善については私の責任感に従い誠実な対応をするつもりですが、私の能力を超えて対応不能なケースが生じうることをご理解ください。

## 導入方法

`AviUtl/script/すずけ` などscriptフォルダ内の適当な場所にスクリプトと関連ファイルを置く。

|スクリプト|関連ファイル|
|---|---|
|[@VLL_Suzuke.obj](https://github.com/Suzukeh/suzuke_aviutl_scripts/blob/main/%40VLL_Suzuke.obj)|[char_height_list.csv](https://github.com/Suzukeh/suzuke_aviutl_scripts/blob/main/char_height_list.csv)|

## 各ファイルの概要

### @VLL_Suzuke.obj

所属するサークル(VLL)の関連で使うことを想定しているカスタムオブジェクト。

#### 身長補助線

キャラの身長の目安になる補助線を引く。Unity用のやつはあったけど、AviUtlでも使いたくなったので作った。

身長がはっきりしてるボカロキャラクターはプリセットに登録してあります。

[解説/身長補助線](https://github.com/Suzukeh/suzuke_aviutl_scripts/tree/main/README/%E8%BA%AB%E9%95%B7%E8%A3%9C%E5%8A%A9%E7%B7%9A)

### 斜めブラインド_Su.anm

timさんの[斜めブラインド(改)](https://www.nicovideo.jp/watch/sm17155254)を改変して基準の範囲を大きくしました。<br>~~配布するまでもないとは思う~~

使い方は変えてないので元のスクリプトの解説を見てください。

いくらでも大きく設定できるように処理を書き換えたので、各自必要なだけスクリプトの `--track3:基準,-1000,1000` の部分を大きくするとよいかと。

### Hide.anm

レンダリング時に非表示にするアニメーション効果です。
一応プレビュー時に非表示にするとか、常時非表示とかも設定できるようにしてあります。

### ID生成 (IDgen_Su)

AviUtl2用カスタムオブジェクト。UUIDv4、NanoID、ULID、CUID、UUIDv7、ShortID、KSUID、Snowflake の8種類のユニークIDを生成します。

[@IDgen_Su.obj2](https://github.com/Suzukeh/IDgen_Su/blob/main/%40IDgen_Su.obj2) | [解説](https://github.com/Suzukeh/IDgen_Su)

### WaveGradient_Su

波形の境界線に沿って2色グラデーションを描画するAviUtl2用アニメーション効果。正弦波、三角波、矩形波、ノコギリ波、ランダム波、直線の6種類の波形に対応。

[解説](README/WaveGradient_Su.md)

### Z変位_Su

元画像の明るさ、または別レイヤー・画像・動画の高さマップを使って、メッシュをZ方向へ変形するAviUtl2用アニメーション効果。連続面・ブロック・側面付きブロックに対応し、回転・カメラ制御に追従します。

[解説](README/Z変位_Su.md)

### 深度マップ_Su

写真・動画の深度を事前解析してPNG連番として保存し、時間に合わせて読み出す高さマップ素材（カスタムオブジェクト）。解析は汎用プラグイン `depth_map_su.aux2` が担当します。

[解説](README/深度マップ_Su.md)

### シネマティックライティング_Su

YouTube風のシネマティックな色と光（ティール&オレンジ、ブルーム、ハレーション、ビネット、グレイン、レターボックス）を1つのフィルタ効果にまとめたAviUtl2用アニメーション効果。フィルタオブジェクトにも対応します。

独立リポジトリで配布しています（カタログ登録用データ・Release あり）。

[シネマティックライティング_Su](https://github.com/Suzukeh/CinematicLighting_Su) | [解説](README/シネマティックライティング_Su.md)
