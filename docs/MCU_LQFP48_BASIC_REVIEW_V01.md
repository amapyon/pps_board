# pps_board — PB1 MCU基本回路＋PB2 v06統合レビュー v01

- 日付: 2026-11-29 JST
- 状態: 設計候補。MCU-01正式変更未承認。ERC/実KiCad XML/PCB/実機 NOT_TESTED。製造不可。
- 関連要求: MCU-01, USB-01/02, PD-01/02, CC-01/02, PWR-01/02, MEAS-01/03, FW-01/02, EXT-01。
- 基準: `pb2_tps709_v06_20261128.zip`（SHA256 53ceddabbaa1f3292e9f3a2612ec679eb8d44626655dfe97d4b5a7aa6f630cbd）。ユーザー提供ログ 2026-11-29 00:31:31 ERC 0/0、23端子+NC 1端子照合PASS。今回の統合版にはその合格を継承しない。

## 1. 設計判断

- U101 CH32X035C8T6 (LQFP48 7x7mm, P0.5mm, JLCPCB C29779902) をレビュー候補として追加。QSOP28の正式仕様はまだ更新しない。
- WCH公式評価回路の全48端子の主要名称と物理番号、既存 `PIN_ASSIGNMENT_LQFP48_DRAFT.md` の全48行、データシートV1.7 p.11の画像を照合。PC16/PC11およびPC17/PC10はそれぞれ内部共有、別パッドを作らない。AF一覧はシンボルに網羅しない。
- VDD 48=3V3、GND 47=GND。v06のU201 TPS70933出力とGNDを同一シートのラベルで接続。C204 10uF、C205 100nFを近傍に配置する。デカップリングの重複追加なし。C202はLDO近傍。LDOの実効負荷容量条件を統合時に確認する。
- v06電源ブロックの物理部品、端子、配線、ラベルを保存。A2に拡張し右側にU101を追加。新プロジェクト名・ルートUUIDを付与。既存部品UUIDは差分追跡のため保持。旧ファイル上書きなし。
- 46信号ピンは予約ネットラベルのみ。外部コネクタ、BOOT抵抗・ボタン、CC/ESD、ADC分圧、I2Cプルアップ、SDI端子は今回未実装。実機で開放ピンを使えるという保証ではない。
- 内蔵クロックを前提とし水晶なし。SW201はLDO ENの電源リセット候補。PA21はGPIO/RST兼用予約（外部RST設定の正式判断は未了）。ユーザーが希望するGPIO最大引き出しのため、外部RST固定を避ける提案。RMのRST_MODEの既存指摘は次工程で照合。PC17 BOOTはPB3。
- J1/J2 VBUSは分離、共通GND、J2のみ給電。J2通常5V、5V以外は検証済み外付け前段電源を使う方針。J1 3.3–20V/60W目標維持。ADC_J1_VBUS/ADC_J2_VBUSは分圧後の信号名であり生VBUSではない。PC_VBUSはv06の給電ネット。

## 2. 端子契約

| Pin | MCU | Net | 用途 |
|---:|---|---|---|
| 7 | PA21 | GPIO_PA21_RST | RESET兼用候補 |
| 10 | PA0 | ADC_J1_VBUS | 分圧後の監視 |
| 11 | PA1 | ADC_J2_VBUS | 分圧後の監視 |
| 32 | PC16/PC11 | USB_DM | J2データ |
| 33 | PC17/PC10 | USB_DP | J2データ兼BOOT |
| 34 | PC18 | SDI_DIO | SDI |
| 36 | PB13 | INA_ALERT | INA226と外部共用 |
| 37 | PC19 | SDI_DCK | SDI |
| 38 | PC14 | PD_CC1 | 排他的CC選択 |
| 39 | PC15 | PD_CC2 | 排他的CC選択 |
| 42 | PA10 | I2C_SCL | INA226/外部共用 |
| 43 | PA11 | I2C_SDA | INA226/外部共用 |
| 47 | GND | GND | 共通GND |
| 48 | VDD | 3V3 | U201出力 |

残り34ピンはGPIO_<端子名>、PA21をGPIOとして利用できる場合は35本。I2CとALERTを含め最大38本の一般/共用引き出し候補（PA21設定・外部ヘッダ未確定）。UART1 PB10/PB11はGPIO_PB10/GPIO_PB11のまま予約。全48端子およびv06の24端子は `PB1_PB2_PIN_NETS.csv` に収録。

## 3. 参照・照合範囲

- WCH公式評価回路原本: https://github.com/openwch/ch32x035/blob/main/EVT/PUB/SCHPCB/CH32X035C8T-R0/CH32X035C-R0.kicad_sch (blob SHA 06fca1f65ce34a41cd42eccd45f8ce5b63e1963c)。シンボルの番号と主要名称を読み取り、独自の簡潔なシンボルを生成（原シンボルの図形はコピーしない）。
- WCH Datasheet V1.7 p.11: https://akizukidenshi.com/goodsaffix/CH32X035.pdf （画像確認）。V2.2/V2.3の配布ミラーは画像取得に失敗し、抽出テキストの上辺番号に誤読が見られるため、根拠にせず、正式な最新版の固定は保留。
- WCH製品ページ https://www.wch-ic.com/products/CH32X035.html 、JLCPCB https://jlcpcb.com/partdetail/WCH_Jiangsu_Qin_Heng-CH32X035C8T6/C29779902 。価格・在庫・実装条件は未確定。
- `PIN_ASSIGNMENT_LQFP48_DRAFT.md` と `POWER_SUPPLY_TPS709_V06_VALIDATION.md`、初期 `docs/PRODUCT_SPEC.md` を参照。XIAO/UGE/WeActの前回調査記録は参考として保持。今回これらの回路原本は再確認していない。

## 4. 検証範囲と残件

- PASS (静的): 48ピン名/番号、埋め込みと外部ライブラリ一致、48本の配線端点・ラベル、既存v06シンボル・配線・ラベルの保持、CSV 72行の一意性。ネットリスト検証スクリプトは合成XMLの正常ケース受理、端子重複異常ケース拒否を確認。合成XMLは実KiCad出力ではない。
- NOT_TESTED: KiCad表示/ERC/XML、フットプリントの実ファイル/48パッド/寸法、PowerShell、電気的機能、製造。単一ラベルのネットがKiCad XMLで出力されるかは未確認。検証スクリプトは71の期待名前付き端子（46予約信号を含む）とNC 1端子を検査する。予約信号は周辺回路との接続を意味しない。実XMLが予約端子を省略する場合はログを確認して修正する（黙って無視しない）。
- PB2のTVS DNP、PPTC電圧降下、熱、逆流、EN復帰、突入は残件。v06の合格は本レビューに自動継承しない。
- I2Cロット制限、PC16プルアップの適用範囲、PC10/11浮動入力条件は旧ピン割り当て記録の疑義を維持。PA10/11のソフトI2C代替を用意する候補。非給電時CC/ADC/USB/SDIからの注入をPB3/4で評価する。
- BOOT/SDI、CC 4本のRdと内蔵Rd、切り替え時の排他性、J1/J2のVBUS分離は次工程。J1のみ接続時は本体停止、負荷物理遮断は保証しない。

## 5. 引き継ぎ・正本更新案

本ZIPは追加配置のみ。既存正本、Git、旧Explorerは変更しない。ローカル正本の現状未取得のため、次回ユーザー承認後に MCU-01、PIN_ASSIGNMENT、DESIGN_DECISIONS、HARDWARE_ARCHITECTURE、VALIDATION_PLAN、ROADMAP、HANDOFF を更新する。PB1は回路ドラフト作成、実ERC待ち。PB2はv06単体静的PASS・電気性能未検証。PB3/4/5は未実装。次は本統合レビューのERCとネットリスト結果を受けてMCU採用確認、USB/CC/BOOT/SDIを設計。
