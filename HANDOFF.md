# pps_board 引き継ぎ（2026-11-28）

## 現在地
- 新製品の初期仕様 v0.2 を `docs/PRODUCT_SPEC.md` に全文保存。
- 初期開発文書・設計判断案・ロードマップ・暫定ピン表を作成。
- 2026-11-28のユーザー提示ログで、ローカルルート `C:\Dropbox\my\circuit\pps_board`、ZIP SHA-256一致、21ファイル配置、Git初期化（main）、PowerShell 5.1、Git 2.54.0、Python 3.13.14、VS Code 1.148.0、KiCad CLI 10.0.8を確認。
- 初期プロジェクトの `.kicad_pro` / `.kicad_sch` / `.kicad_pcb` の存在を確認する更新手順を適用済み。ファイル内容の設計レビューは未実施。
- 初回コミットは未確認。リモート設定・Pushは今回対象外。
- 回路図設計・PCB設計・確定BOM・JLCPCB見積・実機検証は未実施。
- 旧Explorerのファイル、Git、実験ログは変更していない。

## 次の作業
1. 初回コミットの対象をレビューし、ユーザー操作でコミット。結果を確認する。
2. KiCad 10.0.8を当面の基準版とする案で、CH32X035G8R6のQSOP28全ピンとAF、内部結線をWCH公式資料で照合する。
3. J2本体電源の設計電流、最低入力、必要3V3外部供給電流を決め、電源IC/方式/総実装費を比較する。
4. CC/Rd、非給電、USB ISP/SDI、INA226の設計へ進む。

## 新しいチャットで最初に読む
README.md、HANDOFF.md、DEVELOPMENT_RULES.md、ROADMAP.md、docs/PRODUCT_SPEC.md、docs/DESIGN_DECISIONS.md。対象ブロックの資料と現行KiCadデータも添付する。ローカルファイルを自動参照できるとは限らない。

## 未決定
設計電流・電源IC・CC終端・ピン割当・計測定格・PC_VBUS端子・基板サイズ・層数・原価目標・FW環境・ライセンス等。設計案は採用済みではない。
