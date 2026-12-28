# PB4 INA226 独立計測回路 v02 検証記録

- 製品: pps_board（旧 PD/PPS Explorer とは別）
- 検証日時: 2026-11-29 02:57:32 JST（ユーザー提供ログ）
- 対象: `hardware/kicad/drafts/pb4_measurement_v02/pb4_measurement_review_v02.kicad_sch`
- 配布ZIP: `pb4_measurement_v02_20261129.zip`
- SHA-256: `2290af9bd5e69b1aaaab09c84f647b965eaa00fb9ccf902587baf2f24c6d30a2`（配布ファイルの計算値。ユーザーログはPASS）
- スクリプト: `Test-PB4-MEASUREMENT-V02.ps1`
- ERCレポート: `erc_review_20261129_025731_307.rpt`
- 判定: **STAGE ACCEPTED / NETLIST PASS / raw ERC FAIL (expected warnings only) / electrical performance NOT_TESTED**
- 根拠: ユーザー提示ログおよび配布ZIP。ローカルのXML・レポート原本は取得していない。

## 1. 検証実績

| 項目 | v01 (02:54:56) | v02 (02:57:32) |
|---|---|---|
| ZIP SHA-256 | PASS | PASS |
| MCUフットプリント | FOUND | FOUND |
| INA226フットプリント | 不一致 | FOUND |
| ERC errors | 0 | 0 |
| ERC warnings | 36 | 35 |
| 既知予約ラベル | 35 | 35 |
| 想定外警告 | 1 | 0 |
| raw ERC exit | 5 | 5 |
| 中間工程判定 | FAIL | ACCEPTED |
| XMLネットリスト | 204 named + 9 NC | 204 named + 9 NC |
| verify_netlist.py exit | 0 | 0 |
| 電気性能 | NOT_TESTED | NOT_TESTED |

v01のU401 footprint_link_issuesをv02で解消。INA226AIDGSRは維持し、`Package_SO:VSSOP-10_3x3mm_P0.5mm` を `Package_SO:TSSOP-10_3x3mm_P0.5mm` に変更した。フットプリント存在確認は寸法・ランドパターンの適合確認ではない。

既存の除外チェック: Global label only appears once in the schematic / Four connection points are joined together / SPICE model issue / Assigned footprint doesn't match footprint filters。PB6で妥当性を確認する。予約ラベル警告は抑制せず、接続先の追加によって解消する。NCはネットリストからの省略も許容するため、PCBパッドや実装状態の保証ではない。

## 2. PB5へ引き継ぐ予約ラベル35件

配布ZIPの `expected_erc_labels.txt` に基づく一覧。ユーザー実行ログは全件照合合格。

- `GPIO_PA12`
- `GPIO_PA13`
- `GPIO_PA14`
- `GPIO_PA15`
- `GPIO_PA16`
- `GPIO_PA17`
- `GPIO_PA18`
- `GPIO_PA19`
- `GPIO_PA2`
- `GPIO_PA20`
- `GPIO_PA21_RST`
- `GPIO_PA22`
- `GPIO_PA23`
- `GPIO_PA3`
- `GPIO_PA4`
- `GPIO_PA5`
- `GPIO_PA6`
- `GPIO_PA7`
- `GPIO_PA8`
- `GPIO_PA9`
- `GPIO_PB0`
- `GPIO_PB1`
- `GPIO_PB10`
- `GPIO_PB11`
- `GPIO_PB12`
- `GPIO_PB2`
- `GPIO_PB3`
- `GPIO_PB4`
- `GPIO_PB5`
- `GPIO_PB6`
- `GPIO_PB7`
- `GPIO_PB8`
- `GPIO_PB9`
- `GPIO_PC6`
- `GPIO_PC7`

## 3. 残課題（製造・通電許可とは区別）

- INA226、10mΩシャント、独立V_SENSE、外部シャントの排他選択、ALERT共用のレビュー回路を維持する。
- R411/R413（VBUS ADC分圧上側）はDNP。ADCが0V相当でも実際のVBUS 0Vとは解釈しない。非給電時注入対策を確定してから有効化する。
- J401等の端子台定格・配線・Kelvin配線・シャント温度・計測校正、外部測定入力の過渡保護、I²Cロット制約とUSB共存、外部I/Oの逆給電は未検証。
- PB2電源のTVSとPPTC、PB3のCC終端・ESD・VBUS短絡保護、BOOT/RESET/SDIの実機性能は未確定。PC接続・高電圧試験・製造は未承認。
- MCU LQFP48はレビュー基準であり、正式な製品型番変更は未確定。

## 4. PB5の作業条件

- PB4 v02を基準に既存213端子を保持し、35本のGPIO予約を外部端子へ接続する。I2C SCL/SDA・ALERTは共用端子候補（ALERTはJ403にも存在）。
- PD_VBUS/GNDとPC_VBUS/GNDを独立して引き出す案を検討。PC_VBUS外部化は推奨案であり正式採用未確定。PC_VBUSを固定5Vと表示しない。両VBUSの短絡禁止。
- 3V3/GND、ヘッダーのピッチ・分割・DNP、外部電流容量、基板形状・端子の誤接続防止を検討。3V3からの外部給電は非対応。外部負荷への3V3供給能力は未確定。
- 全新規部品のフットプリント存在確認、全端子ネットリスト照合、ERC 0 errors / 0 warningsを目標とする。電気的妥当性は別途評価。

## 5. 正本更新

本記録は検証履歴として docs に保存する。既存の正本、KiCad、Gitは未変更。採用決定・残件はレビュー後に正本文書へ反映する。
