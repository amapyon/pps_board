# pps_board — PC USB 5V専用給電への仕様変更

- 日付: 2026-11-29 JST（会話上の日付）
- 基準: PPS-BOARD-SPEC-001 v0.2 (`pps_board_KiCad_HANDOFF(1).md`)、PB5 v01（ERC 0/0、NETLIST PASS）、PB6-01レビュー
- ユーザー決定: 「CH32X035への給電は、PCからのUSB 5V給電のみに変更します。」
- 状態: 給電要求の変更は決定済み。派生する回路変更はレビュー候補。実機 NOT_TESTED、製造 HOLD。

## 要求変更

|ID|新方針|
|---|---|
|PWR-01|J2のPC USB公称5Vのみから3.3Vを生成。J1、外部前段電源、デバッガー、外部3V3入力からの給電は禁止。USB 5Vの許容変動・配線降下は別途検証。|
|PD-02|J2側PPS要求を廃止する設計解釈。J2を固定5VのSink/UFPとしPD PHYをJ1に固定する。|
|PWR-02|J1/J2 VBUS分離、共通GNDを維持。|
|PD-01|J1のPD/PPS Sink、3.3〜20V・3A・60Wの設計目標を維持。|
|USB-01/02, PC-01, FW-01|USB-C 2ポート、J2 USB CDC・ISP、PCからのJ1制御を維持。|
|計測|INA226の独立計測、内外シャント選択、独立V_SENSE、ALERTを維持。|

J2はPD契約を要求せず、CC1/CC2に独立したRdを設ける。規格準拠Sourceでは通常5Vとなるが、故障・非準拠電源の過電圧を排除するものではない。J2を抜去した際、J1のVBUSが残る場合がある。J1の物理的な負荷遮断は保証しない。

## PB5 v01 BOMとの差分候補

- R307/R308（J2 CC選択、DNP）およびJP301（CC選択ヘッダー、DNP）を削除。R305/R306はJ1専用の直列評価用0Ωとして残すか、直接接続にするかをCC保護設計で決定する。J1側の終端・CC短絡・非給電時保護は引き続き必要。J2 Rd R303/R304は維持。
- J201（外付け前段入力、DNP）を削除。R201（0Ω）は外部電源選択用途を廃止し、削除または電源測定用として残す候補。外部給電経路を設けない。
- U201 TPS70933DBVR＋F201 SMD1206P010TFを採用済み基準として維持。5V専用の低抵抗PPTC/低価格LDOを追加比較できるが、変更は未承認。SW201 EN RESET、USB ISP、デカップリング維持。D203のTVSは5V専用条件で再選定。
- J504 PC_VBUS出力（DNP）はPPS負荷用の目的が消失したため削除を推奨するが、ユーザー承認前。残すならUSB電流予算・逆給電・誤配線対策が必要。J503 PD_VBUSは維持。
- J2 ADC監視（R413/R414/C404）は削除候補。J1 ADC監視（R411/R412/C403）は非給電対策を解決するまで上側抵抗DNPを維持。J2 ADCを廃止する場合はPA1をGPIOとして再割当候補とし、ネットリストと端子表を更新する。J2のEN RESET時もVBUSは残る。
- D301〜D306は従来のESD候補。J1のCC保護ICは最大1ポート分で検討できる。J2のESD・VBUS保護は別途評価。内蔵Rd不明、J1のみ給電時の寄生給電、20V短絡保護の未解決事項は残る。

## 次工程と検証

1. J2固定5V仕様の電源回路見直し。USB電流予算（列挙前/サスペンドを含む）、最低入力、突入、逆流、EN RESET、過渡電圧。LDO・PPTCの変更は候補比較後に承認を得る。
2. J1専用PD PHYのCC回路レビュー。外付けRdと内蔵Rd、無給電時、短絡、BMC通信、ESD、保護ICの採用を確認する。
3. PC_VBUS出力とJ2 ADCの扱いを決定。USB CDC/ISP/SDI、J1制御・INA226の要求は維持する。
4. PB5 v01を保存したまま新規統合版を作成し、BOM・接続表・ピン割当・ERC/ネットリストを再検証する。PD-02/PWR-01に関連する旧記述を新製品の正本文書（PRODUCT_SPEC、DESIGN_DECISIONS、HARDWARE_ARCHITECTURE、PIN_ASSIGNMENT、VALIDATION_PLAN、HANDOFF、ROADMAP）に反映する。
5. J2単独、両ポート接続、J1単独、J2抜去/EN RESET、USB-A–C/C–C、J1 PPSの上下限、USB ISP、I²C、逆給電、外部計測、過渡、温度を試験する。旧J2 PPS試験は対象外にする。

## 作業実績と制約

PB5 v01 ZIPのBOM、初期引継ぎ仕様の関連要求を確認し、この変更記録のみ作成。現行回路図・BOM・Git・正本文書は未変更。従来のERC/NETLIST PASSはPB5 v01に限る。旧PD/PPS Explorerの文書・リポジトリは対象外。J2側PPS廃止は5V専用給電から導いた設計解釈であり、J504/J2 ADC削除は提案。実装・実機試験・製造承認は未実施。
