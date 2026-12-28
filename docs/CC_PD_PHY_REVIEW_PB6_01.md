# PB6-01 CC終端・PD PHY設計レビュー

- 製品: pps_board（旧 PD/PPS Explorer とは独立）
- 日付: 2026-11-29 JST
- 基準: pb5_external_v01_20261129.zip
- SHA256: ff81b3600d547e7a0f0173b33a5386ea51a5a3d43b092d8114464dd43aad6444
- 判定: 配線設計レビュー済み / CC電気仕様 OPEN / 製造移行 HOLD / electrical performance NOT_TESTED
- 採用済みTPS70933＋PPTCを変更しない。回路図、BOM、Git、製品仕様の正本は未変更。

## 1. 根拠と確認範囲

基準ZIPから実際のピン接続CSVとBOMを読み取った。PB5のERC 0/0、261端子のネットリスト照合はユーザー提供ログ（2026-11-29 03:03:26）に基づく。DNPの物理実装、電気性能、PCBは未検証。

|対象|確認内容|
|---|---|
|J1/J2 A4,A9,B4,B9|PD_VBUS / PC_VBUS は別ネット|
|R301/R302|CC1_PD/CC2_PD → GND、5.1kΩ ±1%候補|
|R303/R304|CC1_PC/CC2_PC → GND、5.1kΩ ±1%候補|
|R305/R306|PD側選択0Ω、FIT候補|
|R307/R308|PC側選択0Ω、DNP|
|JP301|1/2=PD、3/4=MCU、5/6=PC、DNP|
|U101|38=PC14/PD_CC1、39=PC15/PD_CC2|
|D303–D306|各コネクタCCにカソード、GNDにアノード。SOD-323のDNPプレースホルダー|

選択は無通電でのみ行い、ヘッダー使用時は選択用0Ω全4本を除去する。J1/J2を同時にPHYへ接続しない。非選択ポートもSinkとする。

## 2. Rdの不一致

添付CH32X035RM.PDF V1.9 p.255–256、21.2.15/16（p.256の画像も確認）では PORT_CC1/2 bit1=Reserved, RO, reset=1。AFIOのUSBPD_IN_HVT/USBPD_PHY_V33は3.3V PHY向け設定でありRdの確認にはならない。

WCH公式 USBPD_SNK/User/PD_Process.c (blob 3a071811a78a2a989d16fa8be576b03b881b2900) は Sink初期化でPORT_CC1/2=CC_CMP_66|CC_PD。公式ch32x035_usbpd.h (blob 7ca1008305df66d93512126c5cf425d4ce5ef626) は CC_PD=(1<<1) と定義。コメントはRd有効化。実デバイスの内部抵抗値や可制御性の証明ではない。予約ビットを推測で書き換えない。WCHへ型番・ロット・資料版を明示して照会する。

WeAct V1.0回路図にはCC側R4/R5=5.1kΩ、SB2/SB3によるMCU接続の実装例あり。UGE READMEも5.1kΩ外付けを説明。これらは本製品の非給電・短絡保護の保証ではない。

仮に内蔵5.1kΩが同時に有効なら外付けと並列で2.55kΩ。理想5V/Rp抵抗源の計算例（規格判定値ではない）：

|Rp|Rd=5.1kΩ|Rd=2.55kΩ|
|---:|---:|---:|
|56kΩ|0.417V|0.218V|
|22kΩ|0.941V|0.519V|
|10kΩ|1.689V|1.016V|

Rd二重化は接続検出と電流広告の誤判定につながり得る。実効Rdの評価までは4抵抗を実装候補に維持。選択ポートで内蔵Rdが無効化できず常時有効の場合、外付けRdを単純に除去すると非給電時やポート切替時の接続検出を失う可能性がある。

## 3. 保護方式比較（未採用）

A: 現行直結＋外付けRd＋ESD TVS。低原価だが、持続的なCC–VBUS短絡と非給電時の逆給電を解決しない。実験限定とし、製品の60W使用を承認しない。

B: 各ポートに専用2ch CC OVP/ESD IC（TPD2S300など）を置き、保護側のCC線を現行の排他切替へ接続する。推奨の調査候補。TPD2S300は24V DC耐性、非給電時FET OFF、dead-battery Rd、1.4×1.4mm WCSP-9、VPWR/VM=3.3V候補。内蔵dead-battery Rdとの並列を防ぐため現行の4外付けRdをコネクタ側から保護後の各ポート側へ移す案。電源立ち上がり時のRd引継ぎ、保護ICのクランプ/OVP過渡、CCのBMC容量、MCU端子定格を照合する。J2からのコールドスタートとJ1接続中のJ2抜去を確認。非選択ポートもRdを維持。独立したD+/D−、VBUSのESD対策は別工程。実装難度と価格・JLCPCB在庫は未確定。

C: WCH CH211D (LCSC C46527406) は28V側CCスイッチ、5.1kΩ制御Rd、CCPDG1/2によるRd設定、I²C制御、電源関連機能を持つ。WCH公式USBPD_CH211例あり。今回のJ2のみ給電要件との整合、低電圧PPS時、非給電時の状態、短絡時の保護動作、2ポートの構成、I²Cアドレスを要検討。単純な無制御OVP ICとはみなさない。CH211のLDO出力は本体電源へ接続しない方針。採用未決定。

D: ST TCPP01-M12等も比較候補。詳細回路・実装費未比較。

通常の低電圧TVSは短いESDパルス対策であり持続的な20V短絡の遮断ではない。5.1kΩに20Vがかかれば78.4mW、21Vで86.5mW。0603抵抗の連続定格と温度ディレーティングにも注意。未保護の直接短絡試験は行わない。

## 4. 検証計画（全項目NOT_TESTED）

|ID|試験|合格条件|
|---|---|---|
|CC01|無通電、J1/J2選択別の導通|選択2線のみ導通、非選択・CC相互・VBUS間は分離（回路経由の抵抗と直接短絡を区別）|
|CC02|電流制限されたRp模擬源でCC電圧/電流評価|外付けRd有無、MCU給電OFF/RESET/ISP/PD稼働状態で実効Rdと漏れを確認。対応Type-C規格範囲内|
|CC03|J1のみ接続、J2のみ、J1→J2、J2→J1、J2抜去|J2だけが本体給電元。非給電時の3V3上昇/注入が許容範囲内、意図しない起動なし|
|CC04|両コネクタの表裏・両選択状態|非選択ポートは通常Sink、選択ポートのみPD通信。USB ISP/CDC維持|
|CC05|保護部品を実装した専用評価治具でCC–VBUS故障評価|電流制限付き専用試験器で段階的に評価。MCUの端子定格超過・破損・逆給電なし。実PCでは試験しない|
|CC06|保護IC経由でBMC・PDO・PPS|通信波形と再送率、5V開始、PPS遷移、Hard Reset、切断・復帰を確認|
|CC07|部品定格・実装・原価|メーカー資料、フットプリント、JLCPCB実装可否と見積を照合|

CC02は電圧/電流から特性を求める。電源ON中に抵抗計を接続しない。CC05は設計・保護部品確定後の専用治具でのみ実施。GPIO/ADC等の逆給電はPB6-02の別課題。

## 5. 次の判断

現行のCC選択回路は保持する。Bのポート別保護を第一調査候補とし、より安価で実装容易な代替部品を比較する。Rdの有効状態と部品調達が確定するまでKiCad/BOMは変更しない。PB6-01はOPEN、PB6-02の調査は並行可能。製造移行・PC実接続・高電圧試験は承認しない。

## 6. 参照資料

- 添付 `pps_board_KiCad_HANDOFF(1).md` §4 (CC-01, CC-02, CC終端と保護)
- 添付 `CH32X035RM.PDF` V1.9 pp.255–256, AFIO章
- 添付 `WeAct-CH32X035_CoreBoard_V10 SchDoc.pdf` V1.0
- WCH https://github.com/openwch/ch32x035/blob/main/EVT/EXAM/USBPD/USBPD_SNK/User/PD_Process.c
- WCH https://github.com/openwch/ch32x035/blob/main/EVT/EXAM/SRC/Peripheral/inc/ch32x035_usbpd.h
- UGE https://github.com/UGEelectronics/CH32X035G8U6-USB-PD-DevBoard
- TI https://www.ti.com/lit/ds/symlink/tpd2s300.pdf (SLVSDL1, 2017)
- WCH CH211DS1 v1.2, https://datasheet.lcsc.com/datasheet/pdf/d1fdd98cab92c7351957ebc5607a6316.pdf?productCode=C46527406 （参照した公開資料の別配布URL。版を発注時に再確認）
- ST https://www.st.com/en/protections-and-emi-filters/tcpp01-m12.html

制約: TI/CH211の公開PDFページ画像取得は失敗し、抽出テキストを参照。JLCPCB実装価格の確定、Type-C規格の全条項適合、電気試験は未実施。今回の候補比較は採用承認ではない。
