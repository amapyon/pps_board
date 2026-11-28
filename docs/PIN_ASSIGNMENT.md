# CH32X035G8R6 ピン割当（暫定、NOT_TESTED）

初期仕様v0.2 §7から転記。メーカー最新データシートとの照合は未実施。回路図・フットプリント作成用の確定表ではない。


WCH CH32X035G8R6のQSOP28の物理番号（F8U6とは異なる）。以下は設計開始時の割当候補。最新メーカー資料のパッケージ図・端子表・AF表を必ず照合してからシンボルとフットプリントを確定する。

| Pin | GPIO / 電源 | 用途・予約案 |
|---:|---|---|
| 1 | PC19 | DCK（SDI） |
| 2 | PC16 / PC11 | USB DM。兼用GPIOを別出力として駆動しない。 |
| 3 | PC17 / PC10 | USB DP、BOOT起動候補。兼用GPIOを別出力として駆動しない。 |
| 4 | PC14 / PA12 | CC1。PA12との内部結線に注意。 |
| 5 | PC15 / PA13 | CC2。PA13との内部結線に注意。 |
| 6 | VDD | 3V3 |
| 7 | GND | GND |
| 8 | PC3 | RESET候補、設定依存 |
| 9 | PA0 | 汎用 / ADC A0候補 |
| 10 | PA1 | 汎用 / ADC A1候補 |
| 11 | PA2 | UART2 TX / ADC / OPA等 |
| 12 | PA3 | UART2 RX / ADC / OPA等 |
| 13 | PA6 | SPI MISO / ADC / OPA等 |
| 14 | PB0 | ADC A8 / OPA等 |
| 15 | PA4 | SPI CS / ADC / OPA等 |
| 16 | PA5 | SPI SCK / ADC / OPA等 |
| 17 | PA7 | SPI MOSI / ADC / OPA等 |
| 18 | PB3 | UART3 / PWM / OPA等 |
| 19 | PB4 | PWM / UART3等 |
| 20 | PB5 / PB1 | 内部結線。ADC A9等の兼用に注意。 |
| 21 | PB6 | GPIO / PWM / OPA等 |
| 22 | PB7 | GPIO / PWM / OPA等 |
| 23 | PB8 | GPIO / PWM / OPA等 |
| 24 | PB9 | GPIO / PWM等 |
| 25 | PB10 | UART1 TX / PWM等 |
| 26 | PB11 | UART1 RX / PWM等 |
| 27 | PB12 | GPIO / PWM等 |
| 28 | PC18 | DIO（SDI） |

ハードウェアI²Cのリマップ候補がUSB/SDIに競合する。PA10/PA11など大きなパッケージにある端子をQSOP28に割り当てない。**ソフトウェアI²Cを第一候補とする**（例：PB6/PB7、INA_ALERT＝PB8、VBUS監視＝PA0/PA1は比較のための暫定候補で未承認）。OPA/CMP・ADC・PWMの引き出しとのトレードオフを確認して実際のピンを決める。ソフトI²Cはオープンドレイン相当の駆動とタイムアウト、PD ISRを阻害しない実装を検討。MCU変更はユーザー承認を得る。


次の作業：WCH公式QSOP28端子表、内部共有ピン、AF、USB/CC/SDI、RESET、I²Cを照合し、物理番号・シンボル・フットプリント・使用用途を確定する。
