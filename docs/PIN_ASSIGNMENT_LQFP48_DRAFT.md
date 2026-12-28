# pps_board — LQFP48 ピン割り当て設計案

- 日付: 2026-11-28
- ID: PB1-PIN-LQFP48-01 / v0.1
- 配置先: `docs/PIN_ASSIGNMENT_LQFP48_DRAFT.md`
- 状態: 資料照合済みの設計候補（ユーザー承認前、実機未検証）
- 基準: 初回コミット `b5eff03`（提示ログ）。以後のローカル変更は未確認。
- 関連: MCU-01, USB-02, PD-02, CC-01/02, PWR-01/02, MEAS-01/03, FW-01/02, EXT-01

## 1. 判断の位置付け

ユーザーの「LQFP48 で検討をします」に基づき、CH32X035C8T6で詳細設計を行う。正式なMCU-01変更ではない。旧QSOP28案を保留し、その他の製品要求は維持する。PD/PPS Explorerの資料・コード・リポジトリは変更しない。

物理48端子をWCH Datasheet §2.1の端子図（画像版V2.2、印刷p.11）、§2.2 Table 2-1（p.15–17の表抽出と画像p.15–16）、§2.3 Table 2-3と照合した。ミラーのテキスト版表記V2.3と画像版V2.2は一致しないため、正式採用前に公式最新版を取得し固定する。下表は端子の主要機能と設計上の用途候補であり、全AF設定値の完全な転記ではない。

## 2. 全48ピン

分類: 汎用=標準基板内に固定用途なし、共用=基板内機能と外部端子で共有、監視=ADC監視用予約、専用=USB/PD/SDI、予約=RESET、電源=3V3/GND。汎用端子は外部引き出し候補、共用端子は用途制約を明記。専用端子は専用コネクタまたは試験パッドのみ。物理番号は候補型番C8T6にのみ適用。

| Pin | 端子 | 主な機能・代替機能 | 基板用途案 | 外部 |
|---:|---|---|---|---|
| 1 | PA15 | USART2 TX remap | 汎用 | GPIOヘッダー候補 |
| 2 | PA16 | USART2 RX remap | 汎用 | GPIOヘッダー候補 |
| 3 | PA17 | USART2 CTS remap | 汎用 | GPIOヘッダー候補 |
| 4 | PA18 | USART3 TX remap, TIM2 ETR remap | 汎用 | GPIOヘッダー候補 |
| 5 | PA19 | TIM2 ETR, USART2 RX remap | 汎用 | GPIOヘッダー候補 |
| 6 | PA20 | TIM2 BK, USART2 TX remap | 汎用 | GPIOヘッダー候補 |
| 7 | PA21 | RST, TIM2 CH1N, USART2 RTS remap | RESET予約 | RESET端子候補 |
| 8 | PA22 | TIM2 CH2N, CMP2 N0, USART2 CK remap | 汎用 | GPIOヘッダー候補 |
| 9 | PA23 | TIM2 CH3N, CMP1 N1, USART2 CK remap | 汎用 | GPIOヘッダー候補 |
| 10 | PA0 | ADC0, TIM2 CH1, CMP1 P1, USART2 CTS | J1 VBUS監視 | 監視切離し候補 |
| 11 | PA1 | ADC1, TIM2 CH2, CMP1 OUT, OPA1/2 N2, USART2 RTS | J2 VBUS監視 | 監視切離し候補 |
| 12 | PA2 | ADC2, USART2 TX, TIM2 CH3, OPA2 OUT1, CMP3 N0 | 汎用 | GPIOヘッダー候補 |
| 13 | PA3 | ADC3※, USART2 RX, TIM2 CH4, OPA1 OUT0, TIM3 CH1 remap | 汎用 | GPIOヘッダー候補 |
| 14 | PA4 | ADC4, SPI NSS, USART2 CK, OPA2 OUT0, TIM3 CH2 remap | 汎用 | GPIOヘッダー候補 |
| 15 | PA5 | ADC5, SPI SCK, OPA2 N0, USART4 TX remap | 汎用 | GPIOヘッダー候補 |
| 16 | PA6 | ADC6, SPI MISO, TIM3 CH1, OPA1 N0 | 汎用 | GPIOヘッダー候補 |
| 17 | PA7 | ADC7※, SPI MOSI, TIM3 CH2, OPA2 P0, USART1 TX remap | 汎用 | GPIOヘッダー候補 |
| 18 | PC6 | TIM1 CH2N remap, SPI MISO remap | 汎用 | GPIOヘッダー候補 |
| 19 | PC7 | TIM1 CH3N remap, SPI MOSI remap, PIOC IO0 remap | 汎用 | GPIOヘッダー候補 |
| 20 | PB0 | ADC8, USART4 TX, OPA1 P0, TIM1 CH2N remap | 汎用 | GPIOヘッダー候補 |
| 21 | PB1 | ADC9, USART4 RX, OPA2 N1, TIM1 CH3N remap | 汎用 | GPIOヘッダー候補 |
| 22 | PB2 | CMP2 OUT, USART4 CK, USART1 RX remap | 汎用 | GPIOヘッダー候補 |
| 23 | PB3 | USART3 TX, CMP3 OUT, OPA2 P1, TIM2 CH3 remap | 汎用 | GPIOヘッダー候補 |
| 24 | PB4 | USART3 RX, OPA1 P2, TIM2 CH4/TIM3 CH1 remap | 汎用 | GPIOヘッダー候補 |
| 25 | PB5 | OPA1 OUT1, TIM1 BK, USART3 CK, TIM3 CH2 remap | 汎用 | GPIOヘッダー候補 |
| 26 | PB6 | TIM1 CH1N, USART3 CTS, OPA1 N1 | 汎用 | GPIOヘッダー候補 |
| 27 | PB7 | TIM1 CH2N, USART3 RTS, OPA2 P2 | 汎用 | GPIOヘッダー候補 |
| 28 | PB8 | TIM1 CH3N, OPA1 P1, USART3/4 CK remap | 汎用 | GPIOヘッダー候補 |
| 29 | PB9 | TIM1 CH1, MCO, USART1 CK, USART4 TX remap | 汎用 | GPIOヘッダー候補 |
| 30 | PB10 | USART1 TX, TIM1 CH2 | 汎用 | GPIOヘッダー候補 |
| 31 | PB11 | USART1 RX, TIM1 CH3, TIM2 CH1N remap | 汎用 | GPIOヘッダー候補 |
| 32 | PC16/PC11 | USB UDM, TIM1 CH4, USART1 CTS, I2C remap | USB D- | USB/TP |
| 33 | PC17/PC10 | USB UDP, BOOT, USART1 RTS, TIM1 ETR, I2C remap | USB D+/BOOT | USB/TP |
| 34 | PC18 | SDI DIO, PIOC IO0, USART3 TX/I2C/TIM remap | SDI DIO | 専用SDI端子 |
| 35 | PB12 | TIM1 CH4/TIM2 CH2N/USART1 CK remap | 汎用 | GPIOヘッダー候補 |
| 36 | PB13 | USART4 TX remap, GPIO, EXTI13 | INA_ALERT | 共用ヘッダー |
| 37 | PC19 | SDI DCK, PIOC IO1, CMP1 P0, I2C/TIM/USART remap | SDI DCK | 専用SDI端子 |
| 38 | PC14 | USB PD CC1, TIM1 CH3/TIM2 CH2 remap | PD CC1 | 選択回路/TP |
| 39 | PC15 | USB PD CC2, TIM2 CH3/TIM1 ETR remap | PD CC2 | 選択回路/TP |
| 40 | PA8 | USART RTS/CK remap, SPI MISO remap | 汎用 | GPIOヘッダー候補 |
| 41 | PA9 | USART4 RX, SPI MOSI/MISO, TIM2 BK remap | 汎用 | GPIOヘッダー候補 |
| 42 | PA10 | I2C SCL, USART1 TX/USART4 RX/SPI MOSI remap | I2C SCL | 共用ヘッダー |
| 43 | PA11 | I2C SDA, CMP2 P1, USART1 RX/SPI SCK remap | I2C SDA | 共用ヘッダー |
| 44 | PA12 | CMP2 P0, SPI NSS/TIM2 remap | 汎用 | GPIOヘッダー候補 |
| 45 | PA13 | CMP3 P0, I2C SCL/USART RTS CTS/TIM2 remap | 汎用 | GPIOヘッダー候補 |
| 46 | PA14 | CMP3 P1, I2C SDA/USART RTS CTS/TIM2 remap | 汎用 | GPIOヘッダー候補 |
| 47 | GND | 電源 | GND | 電源端子候補 |
| 48 | VDD | 電源 | 3V3 | 電源端子候補 |

※ ADC3/7はロット制約。GPIO公称46本からUSB/PD/SDI 6本、RESET 1本、ADC監視2本、I2C 2本、ALERT 1本を引いて未予約GPIO34本。I2CとALERTの共用3本を加えて37本の外部引き出し候補。SDI・RESET・電源等は別枠。監視を切り離せばPA0/PA1も再利用候補（そのポートの監視を失うためFW制限が必要）。端子数・外形は未決定。

## 3. 設計判断候補

| ID | 状態 | 推奨案 | 理由・留保 |
|---|---|---|---|
| PB1-PKG-01 | 検討方針合意 | LQFP48 C8T6で検討 | 独立I2CとGPIO拡張。正式採用は別判断 |
| PB1-PIN-01 | 提案 | USB PC16/17、CC PC14/15、SDI PC18/19 | 固定機能を予約。USB共有PC10/11はフローティング入力 |
| PB1-PIN-02 | 提案 | I2C1 PA10/PA11 | AFIO I2C1_RM=000、3.3Vプルアップ。ハードウェア非対応ロット向け同一端子ソフトI2Cを検証 |
| PB1-PIN-03 | 提案 | ALERT=PB13 | ADC/OPA/CMP/PWMを消費しない。USART4の標準TX PB0を維持。EXTI13はPA13と共用。入力のみ、外部もオープンドレイン・3.3V整合 |
| PB1-PIN-04 | 提案 | J1/J2 ADC=PA0/PA1 | ADC0/1は既知のADCロット制限対象外。CMP1/OPA/TIM2の競合あり。分圧回路の物理切離し候補を検討（DNP/0Ω等）。非給電時注入対策を別設計。監視なしのPD運用を安易に許さない |
| PB1-PIN-05 | 提案 | RESET=PA21 | RST_MODE設定が必要。RM V1.9 p.247では初期値11b(GPIO)、00bで有効。BOOT時PC17の条件は別検証 |
| PB1-PIN-06 | 提案 | USART2 PA15/PA16へremap、SPI PA4–7、USART1 PB10/11、USART3 PB3/4、USART4 PB0/1 | ADC2/3やOPA端子をUART2用途から解放できる。UART/SPI/ADC/OPAを同時に全て使えるわけではない。AFIOの組合せはFW試験で確認 |
| PB1-PIN-07 | 提案 | GPIOは2.54mmの未実装スルーホール候補、I2C/ALERTも共用端子へ | 低コストと拡張性。電力端子は別定格・別配置。外形や列数は未決定 |

## 4. 重要な競合と制約

- I2Cロット: WCH Datasheet V2.2 §2.2 Note 3とV2.3 §1.4.16の記載ではロット番号末尾から5桁目が0の場合I2C機能が利用不可。ADC3/7/11/15も該当。V2.3抽出の§2.2注ではI2Cへの言及が脱落しているが、無条件に動作するとは判断しない。ロット指定可否・現品表示・実動作の確認が必要。
- 同一配線のソフトI2C代替は候補。オープンドレイン相当、タイムアウト、PD割込み遅延、バス復旧を検証。自動切替は未決定。
- Datasheet §2.2 Note 9にI2C時PC16の外部プルアップの記述あり。PA10/11を使う場合の適用範囲が未確定。USB DMに無条件に抵抗を追加しない。WCH公式EVT・メーカー確認・USB/PD/I2C同時実機試験をゲートとする。
- PC10/17、PC11/16は内部共有。USB利用時PC10/11は浮動入力。QSOP28限定のPA12/PC14、PA13/PC15短絡はC8T6に適用しない。PB1/5もC8T6では別端子。
- PA10/11のI2Cは代替SPI・USART1等と競合。PA11はCMP2 P1でもあるがPA12のCMP2 P0が残る。PA13/14をI2Cに使う別案はCMP3の正入力2本と競合するため第一候補としない。
- PA0のCMP1 P1、PC19のCMP1 P0を監視/SDIで予約するため、CMP1外部正入力の自由度に制約あり。PA1もOPA/CMP/TIM2と競合。OPA全機能やPWM全出力の同時利用は保証しない。
- SPI PA4–7を使うとADC4–7やOPA等と競合、USART4 PB0/1を使うとADC8/9等と競合する。USART1 PB10/11はTIM1 CH2/3と競合。必要に応じてリマップ又は用途別構成を選ぶ。
- PIOCはPC7のIO0代替候補を使えるが、IO1=PC19はSDIと競合する。SDIを維持したまま全機能のPIOC利用は保証しない。
- ADCは公称外部10ch（PA0–7/PB0–1）、監視2chを予約すると未予約8ch、ロット制限ADC3/7を除くと6ch。SPI等を併用する場合はさらに競合する。ADC基準・入力電圧・非給電時の注入を別途設計。

## 5. MCU基本回路候補と受入条件

- VDD pin48=3.3V、GND pin47。データシートFigure 3-1の4.7uF+0.1uFを起点にデカップリング選定、近接配置。電源回路の定数はPB2で確定。
- RSTはPA21、BOOTはPC17/USB D+。抵抗/ボタンの定数はWCH公式例とUSB ISP実機で確認。外部RESETオプションバイトを不用意に変更しない。
- シンボルC8T6専用、フットプリント候補 `Package_QFP:LQFP-48_7x7mm_P0.5mm`。ローカルKiCad 10.0.8での存在、ピン1方向、全48パッド、メーカー寸法と照合すること。JLCPCB C29779902は候補、現時点の在庫・実装原価未確定。
- I2C/ALERT/ADC/USB/SDI、3V3/GNDの試験点。非給電時の保護、CCのRd/ESD、3.3V給電電流は未設計。
- 検証: 端子図/表/フットプリント照合、USB CDC/ISP・SDI、I2Cハード/ソフト、PD共存・両CC向き、ALERT入力/EXTI、VBUS監視の電圧範囲・切離し時FW動作、リセット・復旧。実機試験は未実施。

## 6. 引き継ぎ

PB0完了（b5eff03）。PB1はLQFP48で検討中。48ピン表の照合と割当候補を作成。ユーザー承認、公式最新版の固定、KiCad部品確認、JLCPCB見積、I2Cロット/PC16プルアップの疑義は残る。次は割当方針合意、PB2本体電源の候補比較、PB3 CC/USB/ISP/SDI。正式採用時にPRODUCT_SPEC/PIN_ASSIGNMENT/DESIGN_DECISIONS/HARDWARE_ARCHITECTURE/ROADMAP/HANDOFFへ反映する。本ファイルは追加用、既存ファイルを上書きしない。KiCad回路図/PCB/BOM/Git/旧プロジェクトは未変更。PCへの保存は未確認。

## 7. 根拠資料

- WCH製品ページ: https://www.wch-ic.com/products/CH32X035.html
- WCH Datasheet公開ミラー: https://ch32-riscv-ug.github.io/CH32X035/datasheet_en/CH32X035DS0.PDF （§1.4.16、§2.1 p.11、§2.2 Table 2-1 p.15–17、Notes p.18–19、§2.3 Table 2-3 p.20–22、Figure 3-1。検索テキストV2.3/取得画像V2.2の版不一致あり）
- 別掲載のV2.3 §1.4.16: https://www.rlocman.cn/datasheet/pdf.html?di=188659&p=9
- 添付CH32X035RM.PDF V1.9: AFIO I2C1_RM/SPI1_RM、§8.3.2.2 EXTI、p.247 Option bytes USER RST_MODE。
- JLCPCB: https://jlcpcb.com/partdetail/WCH_Jiangsu_Qin_Heng-CH32X035C8T6/C29779902
- 初期要求: `pps_board_KiCad_HANDOFF.md` v0.2 §2, 6–8, 11。前回検討記録 `MCU_LQFP48_STUDY.md`（ローカル配置未確認）。
