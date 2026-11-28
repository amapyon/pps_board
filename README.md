# pps_board

電源制御と電圧・電流計測が得意な汎用マイコンボード。旧PD/PPS Explorerとは独立。
- ローカルルート：`C:\Dropbox\my\circuit\pps_board`
- MCU：CH32X035G8R6（QSOP28）
- 回路・PCB：KiCad / 製造・実装：JLCPCB
- 状態：2026-11-28 初期文書21件配置・Git初期化を確認。KiCad 10.0.8のプロジェクト3ファイルを確認。初回コミットは別途確認。回路設計・PCB設計・実機検証は未実施。

## 正本と入口
- [製品仕様](docs/PRODUCT_SPEC.md)：引き継ぎv0.2の全文を保存。決定と候補を区別する。
- [開発環境](docs/DEVELOPMENT_ENVIRONMENT.md)：環境・配置・確認手順。
- [設計判断](docs/DESIGN_DECISIONS.md)：判断と理由、保留事項。
- [ピン表](docs/PIN_ASSIGNMENT.md)：引き継ぎの暫定表、メーカー照合待ち。
- [回路ブロック](docs/HARDWARE_ARCHITECTURE.md)：境界と設計順序。
- [ロードマップ](ROADMAP.md)：段階と通過条件。
- [検証計画](docs/VALIDATION_PLAN.md)：試験項目と実施状態。
- [資料](docs/REFERENCES.md)：根拠、版、移植元。
- [開発ルール](DEVELOPMENT_RULES.md)：運用案。
- [引き継ぎ](HANDOFF.md)：新チャットの入口。

## ディレクトリ
`hardware/kicad/` は設計正本、`hardware/libraries/` は独自ライブラリ、`hardware/manufacturing/` は承認済み製造リリース、`firmware/` は新製品FW、`pc/` はPCソフト、`examples/` は応用例、`scripts/` は開発補助。空の場所には説明用READMEのみ。実装済みを意味しない。

## 注意
PD_VBUSとPC_VBUSは直結しない。共通GNDで非絶縁。負荷遮断は標準搭載しないため、MCU停止時もVBUSが残り得る。3.3〜20VのJ2 PPS動作、60W、計測定格は未検証。初期文書だけで実機を配線・通電しない。
