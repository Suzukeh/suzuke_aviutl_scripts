# AviUtl2 バッチ後処理_Su プラグイン計画

## 目的

AviUtl2のバッチ出力完了後に、ユーザーが指定したBAT、PowerShell、EXE等を一度だけ実行できる汎用プラグイン（`.aux2`）を作る。

## 前提

- 手元のAviUtl2はv2.1.4。
- 新規プラグインは`aviutl2-rs 0.43.0`を使用する。
- 既存の`text_reader_mod2`は`aviutl2 = "0.39"`のまま変更しない。
- `.aux2`はRust製`GenericPlugin`として実装する。
- AviUtl2本体のバッチ登録・開始APIは公開されていない。

## ファイル配置と開発運用

開発ソースはAviUtl2の実行用フォルダから分離し、`.agents`配下で管理する。

```text
.agents\workspaces\batch_postprocess_Su\
├─ Cargo.toml
├─ aviutl2.toml
├─ src\
├─ scripts\
└─ target\
```

- ソース、Cargoファイル、ビルド中間生成物は`.agents\workspaces\batch_postprocess_Su`に置く。
- `C:\AviUtl2\data\Plugin`にはソースを置かない。
- 開発ビルド後、成果物の`.dll`だけを`.aux2`へ変更してPluginフォルダへコピーする。
- 開発時の配置先は`C:\AviUtl2\data\Plugin\BatchPostProcess_Su\batch_postprocess_Su.aux2`とする。
- 設定、ジョブ、ログなど実行時データは配置先の`BatchPostProcess_Su`フォルダに保存する。
- ビルドとコピーを行う`deploy.ps1`を作り、コピー先の存在確認とAviUtl2終了確認を行う。
- リリース時だけ`.au2pkg.zip`を作成し、開発中は手動コピーまたは`deploy.ps1`を使う。

## 実装状況

- Phase 1の`GenericPlugin`、監視ワーカー、編集メニューを実装済み。
- `EditHandle::get_edit_state()`、`data\Batch\*.completed.aup2`、`*.batch.tmp`を監視する。
- 実行スクリプトは編集メニューのファイルダイアログから選択し、`Plugin\BatchPostProcess_Su\script.txt`に保存する。
- `Save`から`Edit`への遷移と完了ファイルの変化を検知した場合、設定済みスクリプトを一セッション一回だけ起動する。
- 検知と起動の詳細は`Plugin\BatchPostProcess_Su\phase1.log`へ保存する。
- 埋め込みEframeWindow、JSON設定、正式な完了判定、終了コード取得は後続フェーズ。

## 実現範囲

### 初期版で実現すること

- AviUtl2内に監視・設定用の埋め込みウィンドウを追加する。
- 実行するスクリプトのパス、引数、作業フォルダを設定する。
- バッチ後処理の監視開始・停止をメニューまたはUIから操作する。
- バッチ出力の完了、失敗、中断を表示する。
- 完了時に指定スクリプトを一度だけ起動する。
- 実行結果をAviUtl2のログとジョブJSONに保存する。

### 初期版で実現しないこと

- 公開APIを使ったバッチ項目の追加。
- 公開APIを使ったバッチ出力の開始。
- `.batch.tmp`の直接生成や、内部メニューIDへの依存。
- AviUtl2本体の改造。

## 想定操作

1. プラグイン設定でスクリプトを指定する。
2. AviUtl2標準の出力ダイアログで出力をバッチ登録する。
3. プラグインで「監視開始」を押す。
4. AviUtl2標準の「ファイル → バッチ出力 → 開始」を実行する。
5. 全出力完了後、指定スクリプトを一度だけ実行する。

## プラグイン構成

```text
batch_postprocess_Su/
├─ Cargo.toml
└─ src/
   ├─ lib.rs          # GenericPlugin登録、UI登録
   ├─ config.rs       # 設定の読み書きと検証
   ├─ session.rs      # セッション状態機械
   ├─ completion.rs   # バッチ完了検知
   ├─ command.rs      # 外部プロセス起動
   └─ manifest.rs     # ジョブ情報の保存
```

### UI

`aviutl2-eframe::EframeWindow`を使い、AviUtl2内に以下を表示する。

- スクリプトファイル選択
- 引数テンプレート
- 作業フォルダ
- 成功時のみ実行する設定
- 監視開始・停止ボタン
- 待機中、出力中、完了、失敗、中断の状態
- 最後の実行結果
- ジョブフォルダを開く操作

### メニュー・編集API

- `GenericPlugin`でプラグインを登録する。
- `register_window_client`でUIを登録する。
- `register_menus`または編集メニューで監視開始・停止を登録する。
- `GlobalEditHandle`はプロジェクト情報取得が必要な場合だけ使う。
- ワーカースレッドから`call_edit_section`を直接呼ばない。

## 完了検知

公開SDKにはバッチ全体の完了イベントがないため、次の情報を組み合わせる。

- `EditHandle::get_edit_state()` の `EditState::Save` による出力中状態のポーリング。
- `HostAppHandle::register_event_listener` は編集イベント4種類だけで、出力・バッチ完了イベントには使えない。
- `data\Batch`内の`*.completed.aup2`生成。
- `*.batch.tmp`の生成・削除。
- 出力ファイルの存在、サイズ、最終更新時刻。
- ファイル生成後の安定待ち。

`EditState::Save` は出力中かどうかを示す状態値であり、完了・成功・失敗・中断を通知しない。
最初に2件以上の小さなバッチを使った検証用スパイクを行い、AviUtl2 v2.1.4で安定した完了シグナルを特定する。
完了ファイルや`.batch.tmp`は公開仕様ではないため、依存を1箇所に隔離する。

### 状態機械

```text
Idle
  -> Armed
  -> SawOutput
  -> WaitingForCompletion
  -> Completed / Failed / Aborted
  -> Launching
  -> Finished
```

監視開始前の出力や古い完了ファイルではスクリプトを実行しない。セッションIDと開始時刻で重複実行を防ぐ。

## ジョブデータ

プラグインのデータフォルダにジョブ単位で保存する。

```text
Plugin\BatchPostProcess_Su\jobs\YYYYMMDD_HHMMSS_xxxx\
├─ request.json
├─ status.json
├─ manifest.json
├─ result.json
├─ stdout.txt
└─ stderr.txt
```

`manifest.json`にはセッションID、プロジェクト、出力ファイル、完了状態、開始・終了時刻を保存する。

## 外部スクリプト実行

- `.exe`は直接起動する。
- `.bat`は`cmd.exe /d /c`で起動する。
- `.ps1`は`pwsh.exe`または`powershell.exe`で起動する。
- 任意のコマンド文字列をそのままシェルに渡さず、引数を分離して構築する。
- 長い出力ファイル一覧は引数ではなく`manifest.json`で渡す。
- スクリプト終了コードを`result.json`とAviUtl2ログに記録する。
- 必要に応じてWindows Job Objectで子プロセスツリーを管理する。

## 実装フェーズ

### Phase 1: 完了検知スパイク

- 最小の`.aux2`を作成する。
- `EditHandle::get_edit_state()` の値と`data\Batch`をログへ出力する。
- 2件以上のバッチでファイル変化と状態遷移を記録する。
- 成功、失敗、中断、完了ファイル自動削除の挙動を確認する。

### Phase 2: セッション管理

- 監視開始・停止を実装する。
- セッションID、開始時刻、監視対象の基準状態を保存する。
- 状態機械と重複実行防止を実装する。

### Phase 3: 設定UIと永続化

- `EframeWindow`を追加し、現在の編集メニュー式設定を置き換える。
- スクリプトパスと実行条件をJSONで保存する。
- パス、拡張子、引数、作業フォルダを検証する。

### Phase 4: 外部プロセス実行

- BAT、PowerShell、EXEを実行する。
- マニフェスト、標準出力、標準エラー、終了コードを保存する。
- AviUtl2終了時のワーカー停止処理を実装する。

### Phase 5: パッケージ化と実機検証

- `aviutl2.toml`に`.aux2`成果物を定義する。
- `.agents\workspaces\batch_postprocess_Su`でビルドする。
- `deploy.ps1`でリリースDLLを`C:\AviUtl2\data\Plugin\BatchPostProcess_Su\batch_postprocess_Su.aux2`へコピーする。
- コピー前にAviUtl2を終了し、コピー後に起動して確認する。
- `au2 release`で`.au2pkg.zip`を作成する。
- AviUtl2 v2.1.4で実機検証する。

## 検証項目

- プレビューだけでは実行されない。
- 監視開始前の単体出力では実行されない。
- バッチ成功時に一度だけ実行される。
- 複数出力で正しい完了判定になる。
- 出力失敗時の実行条件が守られる。
- 出力中断時に誤って成功扱いしない。
- 古い完了ファイルを誤検知しない。
- 日本語・空白を含むパスで動作する。
- BAT、PowerShell、EXEを実行できる。
- スクリプトの非0終了コードを記録できる。
- AviUtl2を終了・再起動しても設定が壊れない。
- ffmpegOut、NVEnc、標準出力など出力プラグインを変えても監視できる。

## 将来の完全自動化

バッチ項目の追加・開始・完了通知を公開APIで扱うには、AviUtl2 SDK側に以下のAPIが必要になる。

- バッチジョブ追加API
- バッチ出力開始API
- バッチ全体完了コールバック
- 成功、失敗、中断の結果情報
- 出力ファイル一覧

それまでは、UI自動操作や内部ファイルの直接操作を本体機能に組み込まない。

## 参考実装

- `sevenc-nanashi/aviutl2-rs`の`metronome-plugin`、`scripts-search-plugin`
- `sevenc-nanashi/insert.aux2`
- `beive60/aviutl2-alias-inserter`
- `beive60/aviutl2-audio-rec`
- 手元の`data\Plugin\FontPreview\README.md`
- 手元の`data\Plugin\SAM3\Jobs\*\launcher.log.txt`
