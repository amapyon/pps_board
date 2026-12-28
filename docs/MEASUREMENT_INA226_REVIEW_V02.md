# PB4 INA226 独立計測回路レビュー v02

- 日付: 2026-11-29
- 対象: pps_board（旧Explorerとは独立）。設計案であり製造不可。
- 基準: PB3 v01 ZIP SHA-256 `eade6c5a86aff11d5979be66fa7140133aff40a0e19243a47a403a767f862ddc`。ユーザー実行 2026-11-29 02:47:22: ERC 0 errors / 40 expected isolated_pin_label, exit 5; NETLIST PASS 145 named + 9 NC; STAGE ACCEPTED。
- 要求: MEAS-01, MEAS-02, MEAS-03、初期引継ぎ書 §6, §8。電源/PD経路の分離を維持。
- 状態: 回路案。既存の決定済み仕様は変更しない。追加部品・定格・端子・DNP方針はレビュー候補。

## 1. 回路構成

U401 INA226AIDGSR (C49851), 3V3給電、A1/A0=GND (7bit 0x40)。Pin 1 A1, 2 A0, 3 ALERT, 4 SDA, 5 SCL, 6 VS, 7 GND, 8 VBUS, 9 IN-, 10 IN+。C401 100nF。R408-410 4.7kΩ pull-up to 3V3。PA10/11 I2C、PB13 ALERT は既存予約と一致。ALERTはopen drain、MCUは入力。外部I2C/ALERTからの非給電注入を禁止。HW I2Cのロット/USB共存未検証、SW I2C fallback。

R401 FMF25FPJR010-LH (C105366), 10mΩ 2512 2W ±1% ±70ppm/℃候補。I_IN / I_OUT はJ401の1/2。R401の大電流パッドの抵抗体側から各検出線を個別配線（2端子抵抗でのKelvinレイアウト、ネット名は同一）。大電流は選択回路/ジャンパーを通さない。J401は5.08mm THT端子候補、DNP、パッドの直接配線またはユーザー実装を想定。3A端子/銅箔/温度/絶縁間隔はPCB検証後に確定。

R402/R403=0Ω 内蔵選択（実装候補）、R404/R405=0Ω 外部選択（DNP）。JP401 2x3 DNP: 1 I_IN, 2 I_OUT, 3 SHUNT_SEL_P, 4 SHUNT_SEL_N, 5 EXT_SHUNT_P, 6 EXT_SHUNT_N。ヘッダーを使用する際は4本の選択抵抗をすべて除去し、内蔵は1-3/2-4、外部は3-5/4-6。両側混在・同時接続・活線変更禁止。外部モードでもR401はI_IN/I_OUTに残る。外部シャントの負荷電流は基板を通さない。J402 EXT+/-は検出専用。

R406/R407 10Ω 1% + C402 100nF 50V X7Rの差動フィルタ（公称fc=79.6kHz）。TI Rev.B §6.4.2の推奨範囲。入力抵抗/バイアス電流による誤差、dV/dt、短絡や誘導サージ耐性を実測。フィルタだけで過電圧保護を保証しない。

J403 1 V_SENSE, 2 GND, 3 INA_ALERT。V_SENSEはI_OUT、PD_VBUS、PC_VBUSと接続しない。外部ジャンパーで任意の測定点に接続。電圧と電流が同一負荷に対応しない場合は電力値を無効扱い。非絶縁、共通GND、負電圧・商用電源・異なるGND電位を禁止。常用0〜20V・内蔵±3Aを候補とする（保証ではない）。ICの36V範囲/±81.92mVは基板定格ではない。TI §6.3.1によるアナログ計測入力はVS OFFでも規定内で印加可能だが基板全体の非給電耐性は別。開放時は測定無効、ファームウェアで選択モードとシャント抵抗値を管理。ALERTは物理遮断ではない。

## 2. VBUS ADC（安全上の保留）

R411/R413=100kΩ 1% 上側 DNP、R412/R414=12kΩ 1% 下側実装候補、C403/C404=10nF。J1/J2の独立監視を予約。上側がDNPの場合、ADCは下側抵抗でGNDに保持されるため測定機能は無効。0V測定として扱わない。上側を実装した場合の公称分圧比12/112、20V→2.143V、24V→2.571V、1%抵抗の最悪比（上側99kΩ,下側12.12kΩ）で20V→2.181V。12bit 3.3V基準の入力換算1LSB約7.52mV。Rth=10.714kΩ、時定数107µs、公称9τ約0.96ms。ADCのサンプル時間・基準電圧・入力リーク・過渡・最低VDDを確認。電源OFF時のMCU注入は抵抗だけで安全とみなさない。上側抵抗を実装して監視を有効化する前に遮断/保護方式の設計と試験が必須。これは未完成機能であり、完成仕様からの削除ではない。

## 3. 測定スケーリング候補

3A×10mΩ=30mV、90mW。差動ADC 2.5µV/LSB、10mΩで0.25mA/LSB。±81.92mVから理論約±8.192A（正側8.19175A）。これは許容通電電流ではない。Vbus 1.25mV/LSB。Current_LSB=0.00025A、CAL=0.00512/(0.00025×0.01)=2048 (0x0800)、Power_LSB=6.25mW。外部シャント時は設定/校正変更。0.1Ωで25µA/LSB、約±0.8192A。±1%の抵抗誤差、±10µVのICオフセット（10mΩで±1mA相当）、ゲイン、温度、配線の誤差を別途評価。ゼロ点と既知電流による校正を検討。

## 4. 検証・残件

- PB3 ZIPと展開原本全12ファイルのバイト一致を確認。既存154端子の設計接続表を保持。
- 物理部品57（うちDNP21）、新規23、総物理端子213、追加59。NC9、名前付き204。
- S式を解析し、全213端子をシンボル座標→ワイヤ→ラベル/NCと接続表で照合: 一致。埋込・外部ライブラリの定義一致。検証スクリプトを合成XMLと合成ERC報告で正常/異常系確認。
- 中間検証目標: ERC 0 errors, 35 expected GPIO reservation warnings, 0 unexpected; NETLIST PASS 204 named + 9 NC. KiCad実行/PowerShell実行はNOT_TESTED。
- A1→A0に用紙拡張、PB3までの配置・配線は維持、右側へPB4ブロック追加。GUI表示の実確認は未実施。
- J401フットプリント寸法・定格、INA226フットプリント実パッド、JLCPCB最新実装見積未検証。ADC非給電対策、ESD/CC短絡保護、計測入力の過渡保護、校正、電流容量、端子の最終配置は製造前の必須残件。
- PB5で35個のGPIO予約を外部端子に接続。I2C/ALERTは共用端子として検討。PD_VBUS/PC_VBUS外部端子の電流容量も検討。PB6で全体レビュー、ERC除外の妥当性確認。
- 既存の正本ドキュメント、回路、Gitは変更しない。本記録を保存し、承認後に正本へ反映する。

## 5. 参照

- 初期引継ぎ `pps_board_KiCad_HANDOFF(1).md` §6/§8
- TI INA226 SBOS547B Rev.B (2024-09), pp.3,10,14,15: https://www.ti.com/lit/ds/symlink/ina226.pdf （p.3,10画像確認）。Rev.C (2026-08) §6.3.1 抽出テキストも照合、ページ画像は取得失敗。
- https://jlcpcb.com/partdetail/TexasInstruments-INA226AIDGSR/C49851
- https://jlcpcb.com/partdetail/106581-FMF25FPJR010LH/C105366
- https://kicad.github.io/footprints/TerminalBlock_Phoenix.html

## 6. v01実績とv02修正 (2026-11-29)

- v01ユーザー実行 02:54:56: ZIP PASS、ERC 0 errors / 36 warnings (35 expected isolated_pin_label + U401 footprint_link_issues 1)、exit 5。NETLIST PASS 204 named + 9 NC。STAGE FAIL。
- KiCad公式の変更履歴ではTI DGS0010A由来のVSSOP-10とTSSOP-10を統合: https://gitlab.com/kicad/libraries/kicad-symbols/-/merge_requests/5371 (2026-01-16)。U401のフットプリントを `Package_SO:TSSOP-10_3x3mm_P0.5mm` に変更。IC型番、電気接続、部品数、DNP、ERCルール、許容ラベルは維持。プロジェクト名のみv02に変更。
- v02目標: ERC 0 errors / 35 expected warnings / 0 unexpected、NETLIST PASS 204 named + 9 NC。KiCad/PowerShell実行はNOT_TESTED。ローカル標準フットプリントの存在は実行時に確認。製造前のランドパターン・実装寸法照合と既存の電気的残件は維持。
