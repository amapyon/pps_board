# PB2-08 AP7375＋PPTC 保護設計レビュー v02

2026-11-28 / pps_board / PB0 基準コミット b5eff03（報告時点）。前回 `POWER_SUPPLY_AP7375_DESIGN.md` と `pb2_ap7375_review.kicad_sch` を読み直し、別名のレビュー版を作成した。AP7375＋PPTC の採用決定は維持。追加部品、保護閾値、保証範囲は未承認。正本・製造データではない。**製造・PC直結禁止（保護検証未完了）。**

## 1. 変更点

J2 PC_VBUS → R201 (0Ω) → PREIN → F201 (PPTC) → FUSED_IN → D201 → REG_IN → U201 → 3V3。

- D201: アノード FUSED_IN、カソード REG_IN。入力逆流阻止候補。D202: アノード 3V3、カソード REG_IN。出力容量の放電をLDO外部に迂回する候補。双方 PMEG4030ER (40V, SOD123W) を評価用候補とする。JLCPCB登録/原価未確認。SS14 C2480 は直列側の代替候補（VFを実測）。
- D203: アノード GND、カソード FUSED_IN。単方向TVS DOWO SMAJ22A C283896、SMA、VRWM 22V、VBR min 24.4V、VC 35.5V @11.27A (10/1000µs)。Extended、Economic/Standard対応、治具費記載あり。価格未確認。PPTC後の本体分岐を保護する案であり、J2コネクタ/PC_VBUS外部出力経路のESD・過渡保護はPB3で別途設計。TVSの負方向クランプはICの−0.3V定格を保証しない。PPTCはサージ電流遮断を保証しない。
- R202 pin1 を REG_IN から FUSED_IN へ移動。OVP電源(U202 VDD)・デカップリング(C203)・ENプルアップ(R204)は REG_IN のまま。検出は直列ダイオードの電圧降下に依存しない。F201 pin2 のネット名を FUSED_IN に変更。OVP公称8.04V、抵抗1%・閾値397–403mVで7.83–8.26V（入力リーク等を除外）。PPTC前のVBUS電圧を保証するものではない。TPS3701DDCT (C132027) はJLCPCB登録を確認、DDCRの代替候補（同じICの包装数量違いを発注時確認）。DDCRは前回の図面表記を保持。
- J201 PC_VBUS / PREIN / GND、R201、F201、C201 1µF 50V、C202 10µF 16V、EN回路、J1/J2 VBUS分離は維持。外付け前段はJ2のみから給電、使用前に全電源を外してR201を除去。3V3は外部入力禁止、外部負荷は評価完了まで接続しない。

## 2. 逆電流：未解決の重要条件

AP7375 DS44490 Rev.8-2 p.3 は VOUT−VIN の絶対最大+0.3V、メーカー製品ページは逆電流保護なし。PMEG4030ERは100mA、25℃でVF typ 295mV / max 330mV、低温ではさらに高い可能性あり。D202のみで定格保証不可。D201も逆方向リークがある。COUTの放電エネルギー（10µF, 3.3V nominal: 54.45µJ）が小さいことは定格違反を許す根拠にならない。

評価点: 入力開放、急速0Vへの降下、5V→PPS下限、ハードリセット、OVP停止、負荷最小/最大、温度、部品公差。オシロでREG_INと3V3を同時測定し差分を評価（絶対最大0.3Vを超えない、設計目標0.2V以下、測定誤差込み）。D201漏れやJ1 CC、ADC、USB、SDI、INA226の非給電注入も検証。保証できない場合は、逆流防止用の低損失MOSFET/理想ダイオード回路、入力保持とUVLO/出力放電の組み合わせ、または逆流保護内蔵LDOへの変更を比較しユーザーに諮る。D201/D202を最終確定しない。

## 3. 低電圧余裕と過電力

50mA、PPTC復帰後抵抗10Ω、D201 VF=0.33V（100mA/25℃の規定値を参考にした仮定。温度・電流で変動）、配線降下無視で REG_IN=VBUS−0.50−0.33。5.0V→4.17V、4.75V→3.92V、4.4V→3.57V。AP7375の100mA試験の最大ドロップアウト0.36Vから nominal 3.66Vを目安にすると4.4Vでは余裕なし。出力公差、温度、ENのHigh条件、電源余裕を含めた保証ではない。4.4Vは評価点。標準は当面5Vのみ、実際のUSB動作電圧範囲は要検証。PPTC低抵抗品/理想ダイオードが代替候補。

OVPが約8Vで停止しても電流が大きい場合は過熱する。例: REG_IN=7.5V, 100mAなら420mW。PPTC100mA保持は硬い電流上限ではない。独立した過電力/温度保護は未解決。Ta40℃, θJA200℃/W 仮定, TJ目標100℃なら損失300mW、50mAを電流予算とする。通常動作でTSDに依存しない。追加候補: 外部3V3出力専用電流制限、本体全電流制限、LDO近傍の独立温度遮断。電力経路の保護と本体の保護は別。

## 4. VBUS過渡・突入

TVSの35.5Vは規定パルス条件でのクランプ値であり実回路での最大値ではない。TPS3701 VDD動作上限36V、絶対最大40V。AP7375動作45V、絶対最大55V。35.5Vとの差は小さく、配線インダクタンス、温度、クランプの動的特性を含めた確認が必須。J2の20V級（許容差を含む）でTVSが持続導通しないこと、負過渡、ショート故障時の供給側保護も確認する。D201/D202耐圧40Vの余裕も検証する。

USB Type-C/PDの接続時の直接VBUS容量10µF上限を設計制約とする（適用する規格版/条件はPB3で固定）。PB3でコネクタ側に2.2µF/50V候補を別途設置、PB2の1µF + 0.1µFと合わせ公称3.3µF。COUT 10µFは直接VBUS接続ではないが充電電流は突入に寄与。J2外部負荷・外付け前段・ADC等の容量、MLCC実効容量、公差を加味。LDO出力のソフトスタート/突入の保証値は未確認。PPTCで突入を制限できるとはみなさない。必要時は本体分岐のスルーレート制御回路を追加候補とする。

## 5. 検証ゲート

- G1: KiCad 10.0.8で図面読込、ERC/ネットリストと38端子照合。未給電電源ピンなどの警告は根拠を確認し、安易に除外しない。
- G2: 低電圧起動条件、逆電圧、逆給電の設計検証。条件を満たさなければ回路を変更する。
- G3: OVPの上昇/下降閾値、停止時の再起動、電流/温度保護、TVS過渡、突入の設計検証。PCや本番負荷を接続せず、電流制限付き電源と安全な試験治具で段階評価。異常条件は別途レビュー。
- G4: 部品の入手性/実装費・フットプリント確定、設計判断承認、KiCad正本統合、ERC。試作の通電検証後に保証範囲を定める。製造前に保護設計を解決し、試験用回路を製品と混同しない。

## 6. 配布内容と状態

`hardware/kicad/drafts/pb2_ap7375_v02/` に独立したA3レビューシート、ローカルシンボル、sym-lib-table、BOM、全端子接続CSV。前版12部品32端子→15部品38端子。S式の静的解析で各シンボルのピン座標から接続ラベル/NCを抽出し、CSVと38/38一致。KiCadパーサー/表示/ERC/PCB/実機は NOT_TESTED（実行環境なし）。ライブラリ候補の実フットプリント寸法・実装方向未検証。追加保護部品はレビューシート上では接続された状態だが採用未承認。正本ファイルは上書きしない。設計記録は正本 HANDOFF / ROADMAP / DESIGN_DECISIONS に後で統合する。

## 7. 根拠資料

- Diodes AP7375 DS44490 Rev.8-2, March 2025, pp.3–4（画像確認） https://www.diodes.com/datasheet/download/AP7375.pdf ; https://www.diodes.com/part/view/AP7375
- TI TPS3701 SBVS240C p.5（画像確認、p.3取得失敗） https://www.ti.com/lit/ds/symlink/tps3701.pdf
- Nexperia PMEG4030ER 2023-01-23 p.5（抽出表確認、画像取得失敗） https://assets.nexperia.com/documents/data-sheet/PMEG4030ER.pdf
- JLCPCB DOWO SMAJ22A C283896 https://jlcpcb.com/partdetail/DOWO-SMAJ22A/C283896 ; MDD SS14 C2480 https://jlcpcb.com/partdetail/C2480 ; TPS3701DDCT C132027 https://jlcpcb.com/partdetail/TexasInstruments-TPS3701DDCT/C132027
- Microchip USB Type-C VBUS capacitance https://support.microchip.com/s/article/USB-Type-C-USB-C-VBUS-Capacitance-and-Leakage ; TI TPS25751 datasheet（規格条件の参考） https://www.ti.com/lit/ds/symlink/tps25751.pdf
- 前回 POWER_SUPPLY_AP7375_DESIGN.md / PB2_PIN_NETS.csv / PB2_BOM_DRAFT.csv。
