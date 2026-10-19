# 進捗メモ

> 最終更新: 2026-07-28

各スクリプト・プラグインの詳細は `progress/` 以下の各ファイルを参照。

## 現在の状況

| プロジェクト | 状況 | 詳細 |
|-------------|------|------|
| IDgen_Su | ✅ 完了 | [詳細](progress/IDgen_Su.md) |
| Modulator_Su | 🔄 未検証 | [詳細](progress/Modulator_Su.md) |
| CacheMask_Su | 🔄 未検証, 高速化計画済 | [詳細](progress/CacheMask_Su.md) |
| Z変位_Su | ⏳ 未検証, 高速化計画済 | [詳細](progress/Z変位_Su.md) |
| 知識ベース整備 | ✅ 完了 | [詳細](progress/knowledge-base.md) |
| WaveGradient_Su | 🔄 未検証, 高速化計画済 | [詳細](progress/WaveGradient_Su.md) |
| 文字種別制御_Su | 🔄 未検証, 高速化計画済, バグ有 | [詳細](progress/文字種別制御_Su.md) |
| GazeHeatmap_Su | 📝 計画中 | [詳細](progress/GazeHeatmap_Su.md) |
| フローフィールド_Su | 🟡 実装済み, 実機未検証 | [詳細](progress/フローフィールド_Su.md) |

## 次にやること

- [ ] 文字種別制御_Su の parse_ranges バグ修正（最優先）
- [ ] Modulator_Su 実機検証
- [ ] GazeHeatmap_Su の実装着手
- [ ] Z変位_Su の高速化実装（Z-1, Z-2）+ 実機検証
- [ ] CacheMask_Su の高速化実装（C-1/C-3）+ 実機検証
- [ ] WaveGradient_Su の高速化実装（W-1, W-2）+ 実機検証

(実装順は `optimization.md` の優先度表を参照)
