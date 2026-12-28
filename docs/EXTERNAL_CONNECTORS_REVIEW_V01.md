# PB5 外部端子レビュー v01

- pps_board（旧 PD/PPS Explorer と別製品）
- 2026-11-29 JST
- 状態: REVIEW ONLY / NOT FOR FABRICATION / electrical performance NOT_TESTED
- 基準: PB4 v02 ZIP SHA-256 `2290af9bd5e69b1aaaab09c84f647b965eaa00fb9ccf902587baf2f24c6d30a2`、ユーザーの2026-11-29 02:57:32 検証ログ（ERC 0 errors / 35 expected warnings, 204 named + 9 NC）
- 要求根拠: 初期 pps_board_KiCad_HANDOFF v0.2, EXT-01、MEAS-03、外部端子節8。MEASUREMENT_INA226_V02_VALIDATION.md。

## 1. 設計候補

J501/J502: 1x22 2.54mm THT 各DNP、ピン1=GND、ピン2=3V3出力。J503/J504: 独立した1x02 5.08mm端子台各DNP。J503 pin1 PD_VBUS pin2 GND、J504 pin1 PC_VBUS pin2 GND。J504の外部化は正式承認前の候補。J401と同じ端子台フットプリント候補、実部品定格未確認。3V3出力電流未確定、入力禁止。両VBUSの短絡・外部からの電源注入禁止。共通GND・非絶縁。VBUS端子はPPTC上流の生電圧（分岐ヒューズなし）。PC側外部負荷と基板消費を合算し、契約・Rpで許可された電流を超えないこと。J1 20V/3Aは設計目標であり試験前。PC側固定5V表記禁止。

| Pin | J501 | J502 |
|---:|---|---|
| 1 | GND | GND |
| 2 | 3V3 | 3V3 |
| 3 | PA2 | PB0 |
| 4 | PA3 | PB1 |
| 5 | PA4 | PB2 |
| 6 | PA5 | PB3 |
| 7 | PA6 | PB4 |
| 8 | PA7 | PB5 |
| 9 | PA8 | PB6 |
| 10 | PA9 | PB7 |
| 11 | PA12 | PB8 |
| 12 | PA13 | PB9 |
| 13 | PA14 | PB10 |
| 14 | PA15 | PB11 |
| 15 | PA16 | PB12 |
| 16 | PA17 | PC6 |
| 17 | PA18 | PC7 |
| 18 | PA19 | I2C_SCL |
| 19 | PA20 | I2C_SDA |
| 20 | PA21_RST | ALERT |
| 21 | PA22 | GND |
| 22 | PA23 | GND |

PA0/PA1はADC専用予約でヘッダーなし。PC16/17はUSB、PC14/15はCC、PC18/19はSDIに割当済みでGPIOヘッダーには重複しない。35 GPIO + 3 shared = 38信号。PA21のオプションバイト設定未確定。I2CとALERTは3V3論理、オンボードプルアップあり、ALERTはオープンドレインでMCU側は入力、非給電時は外部から駆動・プルアップ禁止。J403にもALERTあり。

## 2. PCB配置候補

左右1列、長さ方向の端パッド中心間53.34mm。長辺60〜70mm程度、幅25〜35mm程度の初期検討範囲（決定ではない）。USBコネクタ・端子台・ピンヘッダー・取り付け穴・指のアクセス・銅箔幅・クリアランスをPCBで検証し、形状を決定する。ブレッドボード適合は未保証、電力経路には使用しない。J503/J504/J401を信号端子から分離。シルクに端子名と極性、PD/PC、3V3 OUT、可変VBUS、選択向き。TPは既存露出端子でアクセス可能か検討しPB6/7で追加判断。

## 3. 静的検証

既存57物理部品・213物理端子のBOM/接続表を保持。追加4部品/48端子。計61部品、DNP25、実装候補36。261端子=252 named+9 NC（省略許容）。S式解析で全端子照合、ライブラリ一致、既存シンボル/配線/ラベル/NC/接合保持確認。全単独GPIOラベル35件に接続先追加。合成XMLの正常系・異常系、合成ERCの正常系・異常系確認。KiCad実行未実施。目標はraw ERC 0 errors / 0 warnings、exit 0、netlist PASS。除外ルールは追加していない。既存4種類のignored checksはPB6で再評価。BOM全フットプリントの存在確認をWindowsスクリプトに追加。

## 4. 残件と承認

LQFP48正式採用、ヘッダー配置とPC_VBUS端子候補、実装品、端子台定格、基板外形は未承認。PB2のTVS/PPTC/熱・逆流・リセット、PB3 CC終端/短絡・ESD・非給電・USB ISP/SDI、PB4 ADC上側DNP（R411/R413）/INA226入力保護・I2Cロット・校正、PCB電流容量・全フットプリント寸法が残る。生VBUS分岐は保護なし、3A経路は細いジャンパー線を使用しない。製造・通電の許可ではない。正本とGit未変更。

参考: KiCad公式フットプリント一覧 https://gitlab.com/kicad/libraries/kicad-footprints/-/tree/master/Connector_PinHeader_2.54mm.pretty （1x22名称確認。ローカル10.0.8は未確認）。
