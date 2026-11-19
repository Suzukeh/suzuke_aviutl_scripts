# 進捗メモ

> 最終更新: 2026-07-28

各スクリプト・プラグインの詳細は `progress/` 以下の各ファイルを参照。

## 現在の状況

| プロジェクト | 状況 | 詳細 |
|-------------|------|------|
| Curve Editor Su | 試作移植・自動テスト・本体登録確認済み、通し検証は未完了 | [詳細](progress/curve_editor_Su.md) |
| IDgen_Su | ✅ 完了 | [詳細](progress/IDgen_Su.md) |
| Modulator_Su | 🔄 未検証 | [詳細](progress/Modulator_Su.md) |
| CacheMask_Su | 🔄 未検証, 高速化計画済 | [詳細](progress/CacheMask_Su.md) |
| Z変位_Su | ✅ v1.0.0完成、回帰12件・実機55ケース・画素34点の照合済み | [詳細](progress/Z変位_Su.md) |
| 知識ベース整備 | ✅ 完了 | [詳細](progress/knowledge-base.md) |
| WaveGradient_Su | 🔄 未検証, 高速化計画済 | [詳細](progress/WaveGradient_Su.md) |
| 文字種別制御_Su | 🔄 未検証, 高速化計画済, バグ有 | [詳細](progress/文字種別制御_Su.md) |
| GazeHeatmap_Su | 📝 計画中 | [詳細](progress/GazeHeatmap_Su.md) |
| フローフィールド_Su | 🟢 v1.0.1 実機検証済み | [詳細](progress/フローフィールド_Su.md) |
| メタボール_Su | 🟢 実機検証済み（CC Mr. Mercury仕様ベースの粒子系に作り直し）。出力・グループ制御は未検証 | [詳細](progress/メタボール_Su.md) |
| シネマティックライティング_Su | 🟢 実機検証済み（既定値・パラメータ・レターボックス・決定論・解像度変更）。出力・グループ制御は未検証。独立リポジトリ [CinematicLighting_Su](https://github.com/Suzukeh/CinematicLighting_Su) で v1.0.0 公開済み | [詳細](progress/シネマティックライティング_Su.md) |
| 深度マップ_Su | 🟡 実装済み・実機一部未検証（obj2再生とZ変位の外部参照は実機確認済み、解析パイプライン完走は未検証） | [詳細](progress/depth_map_Su.md) |
| 3DGS_Su | 🟢 実機検証済み（PLY/SOG対応・Rust変換でPython不要・合成3,600点・実SOG/PLY 30,000点・カメラ同期・描画25〜32ms）。グループ制御・出力は未検証 | [詳細](progress/3DGS_Su.md) |

## 次にやること

- [ ] 文字種別制御_Su の parse_ranges バグ修正（最優先）
- [ ] Modulator_Su 実機検証
- [ ] 深度マップ_Su の解析パイプライン（フレーム取得〜ワーカー〜配置）を実機で完走させる
- [ ] GazeHeatmap_Su の実装着手
- [ ] Z変位_Su の高速化は必要になった場合に再評価（v1.0.0の実機検証は完了）
- [ ] CacheMask_Su の高速化実装（C-1/C-3）+ 実機検証
- [ ] WaveGradient_Su の高速化実装（W-1, W-2）+ 実機検証

(実装順は `optimization.md` の優先度表を参照)
