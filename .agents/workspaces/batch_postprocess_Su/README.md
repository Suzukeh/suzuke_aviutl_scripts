# BatchPostProcess_Su

AviUtl2 v2.1.4向けのバッチ後処理プラグインの検証用スパイクです。

## Phase 1の機能

- 編集メニューから実行スクリプトを選択
- 編集メニューから監視を開始・停止
- `EditState`の変化をAviUtl2ログへ出力
- `data\Batch\*.completed.aup2`の変化を記録
- `data\*.batch.tmp`の変化を記録
- `Plugin\BatchPostProcess_Su\phase1.log`へ同じ検知情報を記録
- 出力終了候補の検知時に設定済みスクリプトを起動

出力終了候補は、`Save`から`Edit`への状態遷移と完了ファイルの変化を組み合わせた暫定判定です。
誤検知の検証後に正式な完了判定へ置き換えます。

## ビルドと配置

ソースはAviUtl2のPluginフォルダ外で管理します。

```powershell
pwsh -File .\deploy.ps1 -Configuration Release
```

`deploy.ps1`はAviUtl2が終了していることを確認し、DLLだけを次へコピーします。

```text
C:\AviUtl2\data\Plugin\BatchPostProcess_Su\batch_postprocess_Su.aux2
```
