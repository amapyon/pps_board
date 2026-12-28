# PB3 USB-C / PD / ISP / SDI 統合レビュー v01 検証記録

- 製品: pps_board（旧 PD/PPS Explorer とは別）
- 検証日時: 2026-11-29 02:47:22 JST（ユーザー提供ログ）
- 対象: `hardware/kicad/drafts/pb3_usb_pd_v01/pb3_usb_pd_review_v01.kicad_sch`
- 配布ZIP: `pb3_usb_pd_v01_20261129.zip`
- SHA-256: `eade6c5a86aff11d5979be66fa7140133aff40a0e19243a47a403a767f862ddc`（配布元実ファイルと検証スクリプトを照合。ユーザーログではPASS）
- スクリプト: `Test-PB3-USB-PD-V01.ps1`
- ERC記録: `erc_review_20261129_024721_452.rpt`
- 判定: **STAGE ACCEPTED / NETLIST PASS / raw ERC FAIL (expected warnings only) / electrical performance NOT_TESTED**
- 記録根拠: ユーザーが提示した実行ログ。ローカルのレポート・XML・PCBそのものを取得して再実行したわけではない。

## 1. 検証実績

| 項目 | 実績 | 判定 |
|---|---|---|
| MCUフットプリント存在 | FOUND | PASS（存在のみ） |
| ZIP SHA-256 | PASS | PASS |
| ERC errors | 0 | PASS |
| ERC warnings | 40 | 既知の isolated_pin_label のみ、想定外0 |
| ERC raw exit | 5 | 既知警告による非ゼロ、raw ERCはFAIL |
| verify_erc.py | ERC STAGE ACCEPTED | 中間工程合格 |
| XMLネットリスト | 145 named physical pins（40予約含む）+ 9 isolated NC | PASS |
| verify_netlist.py exit | 0 | PASS |
| 電気性能・実機 | NOT_TESTED | 未検証 |

検証スクリプトはKiCad出力と期待ネット名を端子単位で照合する。NCはネットリストからの省略または単独unconnectedネットを許容する。物理パッドの存在・実配線・DNP実装状態・電気的適合は証明しない。警告を抑制するための追加設定変更は行っていない。

ERC除外項目（ユーザーログ）:
- Global label only appears once in the schematic
- Four connection points are joined together
- SPICE model issue
- Assigned footprint doesn't match footprint filters

PB6で除外設定の妥当性を評価する。現段階の合格は製造・通電許可ではない。

## 2. 予約ラベル解消予定

配布ZIP内 `expected_erc_labels.txt` の40件を工程別に分類した。PB1の46件からUSB/CC/SDIの6件が解消した。

### PB4: 5件

- `ADC_J1_VBUS`
- `ADC_J2_VBUS`
- `I2C_SCL`
- `I2C_SDA`
- `INA_ALERT`

### PB5: 35件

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

目標: PB4後35件、PB5後0件。新規回路の警告は別途検証し、既知警告の種類・名前の完全一致とエラー0を中間工程の条件にする。最終統合はERC 0 errors / 0 warnings、ネットリスト照合PASSを目標とする。

## 3. 継承する設計と未確定事項

- PB2 TPS70933DBVR + PPTC v06: 単体ERC・ネットリストPASSを維持。通常J2 5V、J1/J2 VBUS分離、GND共通。J2の高電圧は外付け前段電源で対応。
- PB1 CH32X035C8T6 LQFP48: レビュー基準。正式な製品型番変更・パッド寸法照合は未確定。
- PB3: J1 PD、J2 PC/USB、PD PHY排他切替。0Ω選択とDNPの2×3ヘッダー候補。両側を同時短絡しない。
- 外付けRdと内部終端の重複、非給電時の注入、CCの持続的VBUS短絡、D+/D-のESD、USB信号品質、コネクタ寸法・定格、BOOT/RESET/SDI実機試験は未完了。
- D301〜306のESD候補およびD203のTVSはDNP。保護部品の型番・実装条件未確定。PC/充電器への直接接続・高電圧試験は未承認。
- I²Cのロット制限・USB共存も未解決。

## 4. 次工程 PB4: INA226独立計測

参照: 初期引き継ぎ `pps_board_KiCad_HANDOFF(1).md` §6（MEAS-01〜03）および PB3 v01設計記録。

| 項目 | 継承する要求・候補 |
|---|---|
| 電流計測 | INA226、内蔵10mΩと外部シャント検出の排他選択 |
| 内蔵電力経路 | I_IN/I_OUT、PD_VBUSとは固定接続しない、Kelvin検出 |
| 電圧計測 | 独立V_SENSE（IN−に固定しない） |
| I²C | PA10/PA11、3.3Vプルアップ候補 |
| ALERT | PB13および外部端子、オープンドレイン |
| VBUS監視 | PA0: J1、PA1: J2。入力保護・非給電安全の検討を含む |
| 計測定格 | ボードの常用上限・精度・電流定格は未確定。ICの定格をそのまま基板保証としない |

次のレビュー版では既存154端子の接続を保持し、追加回路の端子接続表・BOM・予約ラベル一覧と検証スクリプトを更新する。候補部品・定数は採用判断を経ること。PB3以前のレビュー版は上書きしない。

## 5. 変更範囲

本記録のみ新規作成。ユーザーのPC上の回路図、製品仕様・ロードマップ正本、Git、BOM確定、製造は変更・実行していない。
