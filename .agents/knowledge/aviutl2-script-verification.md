# AviUtl2スクリプトの検証手順（Lua構文・HLSL・実GPU）

AviUtl2本体を起動せずに、`.anm2`のスクリプトとしての妥当性を可能な範囲で確認する手順。
`フローフィールド_Su.anm2` の制作時に確立したもの。

## 1. Lua構文チェック（AviUtl2と同一の処理系）

`C:\AviUtl2\luaJIT.dll` をctypesで読み、`luaL_loadstring` にスクリプト全文を渡す。
AviUtl2が実際に使うLuaJITそのものなので、`luac`が無い環境でも構文の真偽は確定できる。

- パラメータ行（`--track@`など）はLuaのコメントなのでそのまま読ませてよい。
- `obj` は未定義なので、**ロード（構文）チェックのみ**が目的。実行チェックは次項。

## 2. Lua実行チェック（obj APIのスタブ）

`obj = {w=1920, h=1080, time=1.5, framerate=30, ...}` と各メソッドの空実装を前置してから
スクリプト本体を `lua_pcall` する。`obj.computeshader` / `obj.pixelshader` を差し替えて
引数の個数を出力させると、定数バッファの要素数とグループ数の食い違いを検出できる。

HLSLのcbufferは `float` 4個で1レジスタに詰められるので、**定数の個数は4の倍数**にする。
`#c` がcbufferの宣言数と一致しているかを必ず確認する。

## 3. HLSLのコンパイル

`--[[computeshader@名前: ... ]]` / `--[[pixelshader@名前: ... ]]` を正規表現で抜き出し、
Windows SDKの `fxc.exe` でコンパイルする。

```
fxc /T cs_5_0 /E cs_flowfield_Su /Fo cs.cso cs_flowfield_Su.hlsl
fxc /T ps_5_0 /E ps_flowfield_comp_Su /Fo ps.cso ps_flowfield_comp_Su.hlsl
```

`AviUtl2`のシェーダーモデルはcs_5_0 / ps_5_0 で通る。

**必ず `/WX` を付ける。** AviUtl2本体は警告をエラーとして扱う（`error X3129: warning treated as error`）。
例: 符号付き `int` の除算は警告 X3556 になり、本体ではシェーダーが作られず出力が真っ黒/透明になる。
`/WX` なしの fxc では通ってしまうため、フローフィールド_Su v1.0.0 はこれで実機で何も描画されなかった。
本体のエラーは `data/Log/aviutl2_*.log` に `D3DCompile() failed` として残る。

## 4. 実GPUでの描画確認（D3D11ハーネス）

AviUtl2の画像バッファは **HF64 = DXGI_FORMAT_R16G16B16A16_FLOAT（乗算済みα）**。
同じ形式のテクスチャをD3D11で用意し、`.cso` を読み込んでコンピュート/ピクセルを実行すれば、
本体なしで実際の出力を画像として確認できる。

要点（ハマりどころ）:

- **ビューポートを明示的に設定する**。設定しないとラスタライズされず、出力が真っ黒になる。
- ピクセルシェーダーをフルスクリーンで走らせるには頂点シェーダーが必要
  （`SV_VertexID` から3頂点を生成する定番の三角形）。
- コンピュートの完了待ちは `Flush()` では不十分。`D3D11_QUERY_EVENT` を `End()` して
  `GetData` が `S_OK` になるまで回す。
- **`obj.clearbuffer("cache:...", w, h)` のバッファはfloat**。1.0を超える値を保持できる
  （`GParticle.obj2` が座標をそのまま格納していることで確認）。
  蓄積型のエフェクトは加算値が1.0を超えるため、8bitだと思ってスケーリングすると壊れる。
- 複数スレッドが同一画素へ `rw_tex[t] = ... + a` すると取りこぼしが出るが、
  濃淡がわずかに揺らぐだけで実用上は問題ない（`GParticle.obj2` も同じ書き方）。

ハーネスの実体は作業用フォルダに置き、リポジトリには含めない。

## 5. 本体での確認（最後に必ず）

`.agents/workspaces/<機能>/.aviutl2-cli/development` に分離した検証用AviUtl2（AviUtl2-MCP導入済み）を
コピーして使う。`mcp_client.py` 経由で `add_media`→`add_effect`→`set_track_values`→`render_preview`。

- 起動はPowerShellの `Start-Process`（Git Bashから直接起動すると落ちたことがある）。
  起動直後・「スクリプト・プラグインの追加」確認中にMCPを呼ぶと本体が落ちたので、10秒ほど待ってから接続する。
- `set_track_values` の選択項目（`--select@`）は**番号ではなく表示名**を `raw_value` に渡す（例: `"透明"`）。
- `render_preview` の `max_width`/`max_height` は800以下。


上記で確認できるのはシェーダーとLuaの整合まで。以下はAviUtl2でしか確認できない。

- スクリプトエラーが出ないこと（パラメータ定義の書式、`--label` の重複）
- 実際のプレビューでの見た目・速度
- 後続エフェクトとの干渉（`obj.draw()` を使わない設計なら基本は問題ない）
