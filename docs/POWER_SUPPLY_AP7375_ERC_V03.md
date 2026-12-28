# PB2 AP7375 + PPTC ERC修正 v03

日付: 2026-11-28。PB2-09: v02 ERC 2 errors / 17 warnings。製造不可・PC接続不可。

## 修正内容
- REG_IN、GNDへ非物理のPWR_FLAGを各1個追加。外部供給を宣言するだけで、電源保護の成立を保証しない。
- 同名のレビュー専用 .kicad_pro を追加し、全インスタンスのproject名を統一。ローカルsym-lib-tableを維持。グローバル設定は変更しない。
- D201/D202: Diode_SMD:Nexperia_CFP3_SOD-123W に変更（PMEG4030ERのCFP3）。実際のKiCad 10ライブラリとランド寸法は要確認。
- 回路の物理部品15個・38端子の接続表は変更なし。ERC設定は抑制しない。旧版と正本は上書きしない。
- v02の警告原因はプロジェクトファイル不在が有力だが、実機での再ERCをもって確認する。

## 検証
S式の括弧整合、埋め込みと外部シンボル定義一致、既存ワイヤ・ラベル・全物理インスタンスの保持、接続表同一を静的確認。KiCad CLIなし、実際のERCは未実施。

## 残課題
逆電圧0.3V上限、5V低側起動、外部からの逆給電、TVSクランプ、突入、電流・温度の保護、TPS3701の起動時出力状態と低入力でのEN成立、実装原価、ランド照合。PPTCは定電力保護ではない。採用済み電源方式はAP7375＋PPTC、追加保護部品は未承認。ERCが0件でも製造承認ではない。次はCLIで再ERCおよびネットリスト照合、その後電気設計レビュー。

## 参照
- https://docs.kicad.org/master/en/eeschema/eeschema.html
- https://kicad.github.io/footprints/Diode_SMD
- https://www.nexperia.com/packages/SOD123W.html
