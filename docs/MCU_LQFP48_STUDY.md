# pps_board — LQFP48設計検討方針

- 日付：2026-11-28
- 判断ID：PB1-PKG-01（新規記録ID案）
- 関連要求：MCU-01、MEAS-01、EXT-01、USB-02、CC-02、FW-01/02
- 配置先：`docs/MCU_LQFP48_STUDY.md`
- 状態：検討対象の選択済み／製品型番の正式変更は未確定
- 根拠：ユーザー指示「LQFP48 で検討をします」

## 決定した検討方針

PB1の以後の設計検討はCH32X035C8T6（LQFP48）を基準にする。従来のCH32X035G8R6（QSOP28）のピン割り当て案とソフトウェアI²C採用案は保留する。正式採用は、ピン割り当て・調達・実装条件を確認し、ユーザーが承認してから製品仕様MCU-01に反映する。他の製品要求は変更しない。

## 判断理由

- PA10/SCL、PA11/SDAを使用することで、USBFS、PD PHY、SDIから独立したハードウェアI²Cが成立する見込み。
- 追加GPIOを活用して、独立計測・汎用周辺機能・外部拡張の両立を図れる。
- LQFP48は7×7mm、0.5mmピッチのリード付きパッケージで、JLCPCBに実装対応品が掲載されている。
- 部品単価、在庫、追加実装費、配線面積は未確定。低コスト化の判断はこれらを含む総原価で行う。

## 初期機能割り当て候補（未承認）

| 用途 | 信号候補 |
|---|---|
| INA226 ハードウェアI²C | PA10 / PA11 |
| PD PHY | PC14 / PC15 |
| USBFS・USB ISP | PC16 / PC17 |
| SDI | PC19 / PC18 |
| VBUS ADC | PA0 / PA1 |
| RESET | PA21（設定条件要確認） |
| INA226 ALERT | 未選定 |
| 外部I²C、SPI、UART、PWM、OPA、CMP、GPIO | 外部引き出しと競合を検討 |

I²C候補 PA10/SCL=42、PA11/SDA=43 は公開データシート記載と整合する。その他の物理ピン番号は、検索結果の図抽出に不一致があるため、この記録では確定しない。全48ピンをメーカー原本の端子図、端子表、AF表で再照合するまで回路図へ転記しない。

## 次の作業

1. WCHデータシートの版を固定し、全48ピン・内部共有・AF・電源・RESET/BOOT条件を照合。
2. KiCad 10.0.8のシンボル／フットプリントを調査。候補 `Package_QFP:LQFP-48_7x7mm_P0.5mm` はメーカー寸法と照合。
3. 必須機能を優先してピン表を作成し、利用可能GPIO、ADC、UART、SPI、PWM、OPA、CMPを明示。I²C外部引き出しは候補として検討。
4. JLCPCB C29779902（Extended、Economic/Standard対応）の発注時在庫・総原価を確認。
5. ユーザー承認後に `docs/PRODUCT_SPEC.md`、`docs/PIN_ASSIGNMENT.md`、`docs/DESIGN_DECISIONS.md`、`docs/HARDWARE_ARCHITECTURE.md`、`HANDOFF.md`、`ROADMAP.md` へ反映する。
6. PB2（J2 VBUSから3.3Vを生成する電源設計）も並行して検討可能。

## 参照資料・制約

- WCH製品ページ： https://www.wch.cn/products/CH32X035.html
- WCHデータシート公開ミラー V2.3： https://ch32-riscv-ug.github.io/CH32X035/datasheet_zh/CH32X035DS0.PDF （§2.1–2.3。原本の版確定とページ画像確認は未完了。今回画像取得に失敗）
- JLCPCB： https://jlcpcb.com/partdetail/WCH_Jiangsu_Qin_Heng-CH32X035C8T6/C29779902
- 既存比較記録：`docs/MCU_PACKAGE_REVIEW.md`（ローカル配置未確認）
- 基準コミット：`b5eff03`（ユーザー提示ログで確認）。その後の文書適用状況は未確認。

本記録は設計検討方針のみ。既存製品仕様、ローカルGit、KiCad回路図、PCB、BOMは変更していない。旧Explorerも変更していない。
