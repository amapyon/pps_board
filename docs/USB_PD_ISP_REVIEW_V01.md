# PB3 USB-C / PD / ISP / SDI 統合レビュー v01

- 製品: pps_board（旧 Explorer と別）
- 日付: 2026-11-29 JST
- 基準: PB1 MCU LQFP48 v01（ERC 既知警告46件、ネットリストPASS）と PB2 TPS709 v06（ERC/NETLIST PASS）
- 要求: USB-01/02, CC-01/02, FW-01/02, PD-01。原本 `pps_board_KiCad_HANDOFF(1).md` §4, §7 を参照。
- 状態: REVIEW ONLY / NOT FOR FABRICATION。候補部品・定数は未承認。LQFP48の正式採用は保留。

## 1. 回路構成

J1/J2: GCT USB4105-GF-A（C3020560、Extended、Economic/Standard、実装難易度High）候補。メーカー図面はVBUS合計5A、20V DC。JLCページの48V記載ではなくメーカー20Vを基準とする。3Aの基板経路、実際のコネクタ温度・電圧過渡余裕、接触抵抗・基板厚とシェル脚、実装費は未検証。KiCad公開フットプリントのA1/A4/A5/A6/A7/A8/A9/A12/B1/B4/B5/B6/B7/B8/B9/B12/SHを確認。重複するVBUS/GNDパッドは必ず同ネット。ローカルの同名フットプリントの内容とメーカー図面の寸法・製造適合は未確認。

| 端子 | J1 | J2 |
|---|---|---|
| A1,A12,B1,B12,SH | GND | GND |
| A4,A9,B4,B9 | PD_VBUS | PC_VBUS |
| A5 | CC1_PD | CC1_PC |
| B5 | CC2_PD | CC2_PC |
| A6,B6 | NC（個別） | J2_DP |
| A7,B7 | NC（個別） | J2_DM |
| A8,B8 | NC | NC |

同じコネクタのA/Bデータを近傍で結線。シールドをGNDへ直接接続する候補。J1は本体に給電しない。J2のPC_VBUSを既存R201へつなぐ。J1/J2の外部電力端子とADC分圧はPB4/5。J1とJ2のVBUSは分離し、GNDのみ共通。外部配線でもVBUS同士を結ばない。

## 2. CC排他選択

R301/R302=J1 CC1/CC2のRd 5.1kΩ±1%、R303/R304=J2 CC1/CC2のRd。外付け4本は候補であり、内蔵終端との二重化を評価してから実装確定。

| Ref | 端子1 | 端子2 | 標準候補 |
|---|---|---|---|
| R305 | CC1_PD | PD_CC1 | 0Ω実装 |
| R306 | CC2_PD | PD_CC2 | 0Ω実装 |
| R307 | CC1_PC | PD_CC1 | DNP |
| R308 | CC2_PC | PD_CC2 | DNP |

JP301: 2×3 2.54mm DNP。奇数列CC1、偶数列CC2。行1=PD(1,2)、行2=MCU(3,4)、行3=PC(5,6)。PD選択は1-3+2-4、PC選択は3-5+4-6。ヘッダー使用前は全R305〜308の実装・短絡を取り除く。全給電・USB・外部信号を外して切り替える。混在・両ポート同時接続禁止。DNPは回路図の論理ネットリストには残るため実装BOMと現物の導通も検証する。

CC終端について: CH32X035RM V1.9 §21.2.15/16ではPORT_CCx bit1がReserved/RO/reset 1、bits3:2の電流プルアップはreset 00。WCH USBPD_SNK PD_Process.cはGPIOC14/15をIN_FLOATING、AFIO USBPD_IN_HVT/USBPD_PHY_V33設定、PORT_CCx=CC_CMP_66|CC_PDを使用。一方ch32x035_usbpd.hではCC_PD=(1<<1)をpull-down enableと記載。資料間で意味が一致しないため、内部Rdの存在/無効化は断定しない。WeAct原本はSB2/SB3と5.1kΩ2本を備える。4本の外付けRdを候補とするが、非給電・RESET・ISP・通常Sinkの実効Rd、CC電圧、電源注入を測定し、選択中のRd重複がないことを確認するまで確定しない。非選択側は独立Rdを維持する。Source/DRPは対象外。

## 3. USB ISP・SDI

R309/R310は0ΩのUSB FS直列調整用候補。27Ω等への変更は波形・メーカー指示を確認後。J2_DP/DMとMCU USB_DP/DMを個別接続。R311 4.7kΩ + SW301 NOで3V3をPC17(33)側に一時接続。BOOTを押してから電源投入し、USB ISPを確認する。USB信号品質、ブートROMの起動条件、書込みと照合は未試験。SW201（LDO ENリセット）は変更しない。BOOT+RESETによる起動は未保証。PA21はGPIO/RST候補を維持。

J301 DNP 1x4: 1 GND, 2 SDI_DIO(PC18), 3 SDI_DCK(PC19), 4 SDI_VREF_OPT。R312 DNPにより4番は標準非接続。デバッガーからの電力供給は禁止。基準電圧入力専用であることが確認できる機器でのみR312を実装することを再検討。J2給電のままデバッグできる条件、GND、信号レベル、復旧を確認する。ARM SWD互換ではない。

## 4. ESD・非給電保護（製造前のブロッカー）

D301〜306はそれぞれJ2_DM/J2_DP/CC1_PD/CC2_PD/CC1_PC/CC2_PCからGNDへのDNP保護用候補パッド（SOD-323、K=信号 A=GND）。型番未選定。現段階では保護機能なし。特にCCの20V VBUSへの持続短絡は単純な低電圧TVSでは安全に処理できない。TPD2S300等の短絡保護ICを比較対象とし、内蔵dead-battery抵抗と外付けRdの重複も評価する。保護IC追加は未承認。J1/J2とも非給電時注入、寄生給電、CC BMC波形、D+/D- ESDとUSB信号品質、VBUS過渡対策を解決してから実装確定。現レビュー回路はPC・充電器への直接接続や20V試験を許可しない。VBUS TVS D203は従来DNPのまま。

## 5. 検証

旧72端子・11部品のBOMとネット表を保持。新規23部品、82端子。統合34部品（DNP13）、154端子（145 named、NC9）。独立したS式パーサで実際の全ピン位置→ワイヤ→ラベル/NCを154/154照合、DNPフラグ照合。XML検証は合成正例・VBUS誤配線負例で試験済。ERC検証は合成40件正例・誤ラベル負例で試験済。KiCad/PowerShell実行は未実施。

期待ERC: Errors 0、Warnings 40（expected_erc_labels.txt の予約ラベルのみ）、raw exit 5の場合も内容一致なら中間設計継続可。ERCルールは追加で無効化しない。PB4で5件、PB5で35件を解消予定。新規の想定外警告は修正。DNP部品の実装状態、NCの物理パッド、PCB配線、電気性能はネットリスト照合では保証しない。

## 6. 出典

- プロジェクト原本 `pps_board_KiCad_HANDOFF(1).md` §4,7、`CH32X035RM.PDF` V1.9 §21.2.15/16、`WeAct-CH32X035_CoreBoard_V10 SchDoc.pdf`。
- WCH公式 Sink例: https://github.com/openwch/ch32x035/blob/main/EVT/EXAM/USBPD/USBPD_SNK/User/PD_Process.c (blob 3a071811a78a2a989d16fa8be576b03b881b2900)
- WCH header: https://github.com/openwch/ch32x035/blob/main/EVT/EXAM/SRC/Peripheral/inc/ch32x035_usbpd.h
- UGE: https://github.com/UGEelectronics/CH32X035G8U6-USB-PD-DevBoard
- GCT drawing (text verified, page screenshot unavailable): https://prod-parts-data.s3.amazonaws.com/USB4105-GF-A/datasheet/1_USB4105-GF-A-GCT-datasheet-166929323.pdf
- KiCad footprint (public master 10.0): https://gitlab.com/kicad/libraries/kicad-footprints/-/raw/master/Connector_USB.pretty/USB_C_Receptacle_GCT_USB4105-xx-A_16P_TopMnt_Horizontal.kicad_mod
- JLCPCB: https://jlcpcb.com/partdetail/3542626-USB4105_GFA/C3020560
- CC short protector comparison candidate: https://www.ti.com/product/TPD2S300

正本・Git・既存レビュー版の変更なし。設計候補は承認と電気設計レビュー後に確定する。
