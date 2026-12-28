# PB2 — TPS70933＋PPTC v06 設計記録

日付: 2026-11-28 / 対象: pps_board / REVIEW・NOT_TESTED / 製造不可

## 決定と履歴
- ユーザー最新指示「TPS70933＋PPTC方式を採用して、v06の回路設計を進めてください。」により TPS70933DBVR を採用。直前の HT7533-1 指示は置き換えられたと解釈し、HT版のZIPは配布対象外。v05以前のAP7375案も新規設計の基準ではない。履歴を削除しない。
- 基準は v05 WeAct 方式と UGEelectronics のLDO/EN構成。J2だけが本体電源、J1/J2 VBUS分離、共通GND、J1 3.3–20V・最大60W目標、外付け前段電源、INA226を維持。J1外部負荷経路を変更しない。
- 標準はJ2 5V。9V以上は外付け前段を原則とした既存方針を維持。中間電圧含め5V以外の直接給電は検証・許可まで使用しない。3.3V入力で3.3V生成は保証しない。外付け前段はJ2由来、出力5Vを目標とし、5V起動・交渉・復帰の全状態で必要電圧を供給する。接続前にR201を取り外す。外部独立電源・3V3注入は禁止。
- 省略案: D201/D202、Q201、D204、ゲート抵抗2本とコンデンサ。理由: 逆電流保護内蔵LDO、低電圧余裕、簡素化。省略の成立は未検証。独立OVP・温度監視なし。PPTCは定電力保護ではなく、過熱停止は最終保護。
- SW201 ENリセット追加は設計者提案。D203 TVSは未選定のためDNPとし、SMAパッドも暫定。これらの正式実装と全定数/MPNは要レビュー。PC_VBUS外部出力の正式採用は別課題。

## 回路
```
PC_VBUS (J2) -- R201 0R -- PREIN -- F201 -- REG_IN -- U201 IN
                             |                 |       U201 OUT -- 3V3
                        J201 pin2          C201 1uF      | C202 4.7uF
J201 pin1 = PC_VBUS         |             D203 TVS(DNP) | C204 10uF MCU
J201 pin3 = GND             |                 |          | C205 100nF MCU
U201 GND = GND; U201 NC = no connect; U201 EN -- SW201 (NO) -- GND
```
C201/C202/C204/C205 は各電源ネットから GND。D203 K=REG_IN A=GND。J201はコネクタDNP。PWR_FLAGはREG_IN/GNDのERC宣言で物理部品なし。正確な各端子はCSV・KiCad参照。10物理シンボル（2 DNP）、24端子（NC含む）。

## LDO仕様・根拠
TI SBVS186H pp.3–5,13–15。DBV TPS709のみ: 1 IN、2 GND、3 EN、4 NC、5 OUT。TPS709A/Bのピン配置は異なる。VIN推奨2.7–30V、絶対最大32V、EN推奨最大6.5V/絶対最大7V。EN内部300nA電流源で開放ON、0.9V以上ON、0.4V以下OFF。VIN直結不可。OUTはOFF時高インピーダンスで自動放電なし。スイッチのリーク/汚れ・最小適用負荷・ノイズ・押下中のVDD低下・復帰を確認。BOOT操作時のPC17、USB/CC/ADC/GPIO/SDI注入を評価。逆流はVOUT<1.8VかつVIN<VOUTで起こり得る。USBへの逆給電防止をICだけで保証しない。

C201 1uF 50V X7R（0805候補）、C202 4.7uF 16V X7R（0805候補）。TI標準回路1uF/2.2uF。3.3V品は実効Cout 1.5uF以上、最大47uF、ESR 0–0.2Ω。C204 10uF、C205 100nFをMCU近傍に配置、MCUブロックで二重計上しない。DCバイアス・温度・公差込み容量を部品選定時に確認。USB入力容量はコネクタ側の他ブロックと合算し、出力側の充電電流も含め突入を測定。P-MOS省略で突入低減効果は保証しない。

## 電圧・熱スクリーニング
暫定負荷50mA（基板全体、外部負荷供給保証なし）。F201候補SMD1206P010TF: 60V、保持100mA、トリップ250mA、復帰後抵抗最大10Ω（条件付き）。50mAで0.5V降下。J2=5.0/4.75/4.4VでREG_IN=4.50/4.25/3.90V（その他降下無視）。TIの50mA最大dropout 0.65Vを用いた3.95V目安に対し4.4V時は不足。定電圧動作保証ではなく、低抵抗PPTC・電流実測を次工程で確認。F201は電源経路を保護するがLDO電流制限との協調未検証。

Ta40℃、θJA212.1℃/W、I=50mA、VIN=5/7.5/9/20Vの場合P=85/210/285/835mW、Tj=58/85/100/217℃概算（最後は定格超過外挿）。目標Tj100℃、Pmax約283mW。基板熱抵抗・内部電流に依存。高電圧直接給電は許可しない。ハードウェアの過電力遮断を保証しない。

## TVS / PPTC / 調達の残件
- SMAJ22Aの規定クランプ35.5VはVIN絶対最大32Vを超える。SMAJ20Aも32.4Vで余裕なし。D203はDNP、TVS保護なしの試験用ドラフト。TVS2200等の低クランプ品は別パッケージ・原価・供給の確認が必要。標準5V専用品は誤った高電圧連続入力時に発熱する可能性があるため故障協調を確認。選定後にフットプリントを更新。製造ゲート未通過。
- U201 C89347、F201 C492007登録確認、SW201 TL3342F160QG/TR C2918453候補。スイッチは最小適用負荷・接点抵抗・実装サイズの詳細未確認。その他受動品MPN・最新在庫・原価未確定。

## 検証と引継ぎ
- v03 ERC 0件は過去版の実績。v06 ERC/実KiCad出力ネットリスト/GUI/実機/PCBAはNOT_TESTED。静的にS式の括弧、埋込/外部定義一致、24端子の座標・ラベル、NCマーカー、電源フラグ、DNP、BOMを照合。検証Pythonは人工XMLで正常系とEN誤接続の異常系を試験。人工XMLを実KiCad結果と扱わない。
- 次: KiCad 10.0.8でERCとXML照合。除外チェックの妥当性、NC・DNP出力、フットプリントを確認。電流制限付き試験電源でのみ5Vから評価。起動、消費電流、低電圧、熱、過渡・突入、抜去、逆流、外部信号注入、リセット/BOOT、前段切替、PPTC協調を検証。TVS未選定のため製造不可。
- 正本 DESIGN_DECISIONS / PRODUCT_SPEC / VALIDATION_PLAN / HANDOFF / ROADMAP の更新案: PB2採用方式TPS70933＋入力PPTCに置換、旧版は履歴保持、標準5V・その他未保証、v06レビュー完成/ERC待ち、上記製造ゲートを追記。PB1・PB3以降は変更なし。ローカルの正本は未取得なので上書きしない。Git commit/pushなし。

## 原典
- TI TPS709 SBVS186H https://www.ti.com/lit/ds/symlink/tps709.pdf （pp.3,4,13,14ページ画像確認、p.5数値確認）
- JLCPCB https://jlcpcb.com/partdetail/TPS70933DBVR/C89347 ; https://jlcpcb.com/partdetail/pttc_polytronics_tech-SMD1206P010TF/C492007 ; https://jlcpcb.com/partdetail/E_SWITCHINC-TL3342F160QGTR/C2918453
- UGE https://github.com/UGEelectronics/CH32X035G8U6-USB-PD-DevBoard ; WeAct添付回路図 V1.0
- TI TVS2200 https://www.ti.com/product/TVS2200 （候補のみ、詳細未選定）
- KiCad footprint https://kicad.github.io/footprints/Button_Switch_SMD.html
- 先行記録 POWER_SUPPLY_LDO_RESELECTION.md / POWER_SUPPLY_WEACT_V05.md / POWER_SUPPLY_PPTC_SELECTION.md
