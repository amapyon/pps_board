# pps_board — PB2 本体電源保護・回路接続案

- 2026-11-28 / v0.1 / 設計候補、未承認、製造不可
- 配置先: `docs/POWER_SUPPLY_PROTECTION_DRAFT.md`
- 基準コミット: `b5eff03`（ユーザー報告。以降のローカル状態は未確認）
- 先行資料: `pps_board_KiCad_HANDOFF.md` v0.2 §2, §5、`POWER_SUPPLY_LDO_DRAFT.md`、`POWER_SUPPLY_EXTERNAL_OPTION.md`。
- PWR-01/02/03、PD-01/02、USB-02、EXT-01に関連。旧Explorerには適用しない。

## 1. 要求と設計候補の区別

J1/J2のVBUSは独立、GND共通、本体通常給電はJ2のみ、J1/J2外部負荷のスイッチは標準非搭載。J1 3.3〜20V/60W公称目標を変更しない。J2高電圧時に利用者が前段レギュレータを外付けする案を検討する。J2 3.3〜20Vは依然設計目標、保証範囲ではない。低電圧側も外部昇降圧等が必要となり得る。

基板内電源は50mA合計（MCU、INA226、外部負荷を含む）を当面の熱計算に使う。前回の本体50mA予算と区別し、外部3V3給電の余力は未確定、保証しない。外部から3V3を注入しない。

## 2. 保護候補の比較

| 方式・品番 | 根拠・調達 | 評価 |
|---|---|---|
| Holtek HT7533-1 C14289 | 30V、100mA典型、SOT89、Basic、$0.1329公開値 | 低価格だが過熱・過電流保護に依存できない。単独の採用は保留 |
| AW32905FCR C401023 | 3〜28V、OVP既定6.66〜6.94V、調整可。Extended、Standard Only、治具・X線必須。公開一覧 $0.2488（別取得ページ $0.2869） | IC単体が安くても実装費で不利。第一候補から外す |
| TPS259474ARPWR C3662807 | 2.7〜23V、28V連続絶対最大（シリーズ）、Extended、Economic/Standard、治具あり | eFuseは比較候補。品番別OVLO機能・耐圧・価格未照合、過剰な電流能力 |
| Holtek HT7333-7 C114068 | 30V、250mA公称、OCP/OTP、SOT89、Extended、Economic/Standard、治具あり。公開価格 $0.2229のキャッシュ | 在庫・治具・最新版の再確認が必要。過熱保護は常用動作保証ではない |
| Diodes AP7383-33W5-7 C3750002 | 3.5〜30V、150mA公称、OCP/OTP、EN、SOT25、Extended、Economic/Standard | **独立OVPをENで実現する回路案の評価候補**。単価・在庫・保護回路総額未確認 |
| Diodes AP7383-33Y-13 C3745913 | SOT89、ENなし、OCP/OTP。θJA 118℃/W（メーカー条件） | 放熱比較候補、外部遮断が別途必要。実装条件未確認 |
| Diodes AP63203WU-7 C780769 | 3.8〜32V、固定3.3V、同期降圧、TSOT26、Extended、Economic/Standard | 低コスト化の比較対象に復帰。高電圧時の外部前段が不要になる可能性。3.3V入力で3.3Vを保証できない。価格・コイル含むBOM未確認 |

高価な昇降圧方式を標準搭載しない案は維持。OVP ICの追加で全体のPCBA方式が変わる場合がある。価格は異なるキャッシュ時点の参考値、正式見積なし。

## 3. 電源経路（KiCad転記用、論理接続）

```text
J1 PD_VBUS -----------------------------------> 外部出力
J2 PC_VBUS ----+------------------------------> 外部出力候補
               +--- R_PWR_LINK 0R ----+--- PWR_PREIN --- LDO ---> 3V3_SYS
               |                     |       |          EN
               +-- JP_PWR.1          +-- JP_PWR.2       |
GND -------------- JP_PWR.3                  +--- 電圧検出/停止回路
```

JP_PWR 1=PC_VBUS、2=PWR_PREIN、3=GND。標準0R実装・ヘッダDNP。外付け時は無給電で0Rを除去し前段INを1、OUTを2、GNDを3。電圧検出はPWR_PREINを監視するため外付け時も機能する。外部前段はJ2から給電。外部独立電源・3V3直接注入は未承認。外部前段の出力4.5〜5V候補、5V起動時・5V復帰時・電圧変動時にも本体電流を供給できること。7805単体は5V入力で5V出力を保証できず不適。J2 3.3Vまで利用するには別の昇降圧前段等が必要。

標準FWは原則J2=5V、PPS拡張評価はまず入力端で4.5〜7Vの範囲（設定電圧とは別、ケーブル降下/公差/過渡を評価）。8V上限の先行案を保証仕様にはしない。外付けモードはユーザーが明示設定し、再起動時は5V側から始める候補。物理モード検出ストラップは要否未決定。J1 PPS要求にはJ2上限を適用しない。ファームウェア制限は固定PDO・PPS APDO・自動復帰経路すべてに適用する。

## 4. EN制御型LDO候補の回路定数案

AP7383-33W5-7（W5限定）メーカー DS40699 Rev.8-2 pp.2–4: pin1 VIN=PWR_PREIN、pin2 GND、pin3 EN=PWR_EN、pin4 NC（メーカーのGND接続推奨に従う候補）、pin5 VOUT=3V3_SYS。別パッケージWR/WW/YはENなし・ピン配置も異なるため代用禁止。

メーカー基本回路はCIN/COUT各1uF。暫定CIN 1uF/50V、COUT 1uF/10V以上を起点とし、実効容量、安定性、MCU近傍4.7uF等を含む全体負荷過渡を確認。入力にはテストパッド、LDO入力・出力・ENにも測定点候補。前回HT7533-1の10uFずつをそのまま流用しない。

独立過電圧停止回路（論理案、部品確定前）:

- コンパレータ候補 TL331系（電源2〜36V、open collector）。電源=PWR_PREIN、GND=GND。
- 1.24V基準候補 TLV431A。カソードとREFを結合、アノードGND、PWR_PREINから10kΩでバイアス。基準電流最小/最大、温度誤差、容量安定域を確認。
- 分圧 R_TOP=56kΩ、R_BOTTOM=10kΩ（各1%候補）。分圧ノードをコンパレータ−入力、1.24V基準を＋入力。公称閾値1.24×(1+56/10)=8.184V。
- コンパレータ出力=PWR_EN、47kΩでPWR_PREINにプルアップ。過電圧でENをLowにして停止。AP7383 ENのLow最大0.4V、High最小2.0V、絶対最大33V。コンパレータ出力VOL、最大耐圧、起動時状態、遅延、入力範囲、オフセット、温度、ヒステリシス、抵抗誤差を検証。抵抗定数は確定しない。
- 分圧公称1.24V、基準±1%、抵抗±1%だけの計算では約7.94〜8.45V（コンパレータ誤差・温度等を含まない）。8V設定を保証できないので標準範囲に余裕を持たせる。
- ヒステリシス/チャタリング対策、電源投入時の初期誤動作、逆流、負荷短絡/異常発熱、単一故障時の安全性は未解決。EN停止は入力電圧を物理遮断しない。VINとENの定格を守るため別途過渡保護が必要。外部独立電源がない限り高電圧異常でMCUが停止し、PD要求を送れなくなる。回復は電源側のHard Reset等の挙動に依存し、電源再接続が必要な場合がある。

熱計算例: W5 θJA=193℃/W（メーカー基板条件）、Ta=40℃、I=50mA、Vout=3.3V。7Vで0.185W・約76℃、8.45Vで0.2575W・約90℃、20Vで0.835W・約201℃の外挿（動作保証ではない）。OTP典型160℃は設計目標100℃の代替ではない。電流制限150mA最小仕様は50mAの安全上限を保証しない。3V3端子の外部負荷制限・故障時保護を別途決める。

## 5. USB保護・検証ゲート

- J2コネクタ側VBUS総容量（保護IC前、LDO入力、外部前段を含む直結分）、起動突入、出力Cの反映を確認。USB Type-C R2.0の接続前VBUS容量最大10uFを設計チェックに用いるが、採用版のType-C/PD規定、試験条件を別途照合。部品の公称値だけで合否判断しない。
- TVSは20V連続を短絡させないスタンドオフ電圧と、最大クランプ電圧・サージ電流・配線インダクタンスを検証して選ぶ。30V動作/33V絶対最大LDOとの整合が未解決。TVSは持続過電圧対策にしない。
- 非給電時のCC、D+/D−、ADC分圧、SDI、INA226、3V3からの逆給電を検証する。外部電源の出力とPC_VBUSを直結しない。保護回路の前後の電圧と入力電流を測る。
- 検証は電流制限付き電源、5V、低負荷から。定常/起動/負荷変動、UV/OVP閾値・温度・公差、過電圧停止・再起動、USB列挙/ISP、PD/PPS、USB電流予算、外付け前段の5V起動から高電圧契約と復帰、外部給電異常を順に実施。危険な故障注入は別途合意。未試験条件を保証しない。

## 6. 根拠資料

- Holtek HT75xx-1 Rev.2.81 (2025-12-03) pp.7,13（画像確認）: https://www.holtek.com/webapi/116711/HT75xx-1v281.pdf
- AWINIC AW329xx V1.0 pp.2等（テキスト、画像取得失敗）: https://datasheet.lcsc.com/lcsc/1912111437_AWINIC-Shanghai-Awinic-Tech-AW32901FCR_C407920.pdf
- JLCPCB AW32905FCR C401023（Standard Only、治具、X-ray）: https://jlcpcb.com/partdetail/385737-AW32905FCR/C401023
- JLCPCB HT7533-1 C14289: https://jlcpcb.com/partdetail/C14289
- JLCPCB HT7333-7 C114068: https://jlcpcb.com/partdetail/HoltekSemicon-HT73337/C114068
- Diodes AP7383 DS40699 Rev.8-2 pp.2–4（テキスト確認、画像取得失敗）: https://www.diodes.com/datasheet/download/AP7383.pdf
- JLCPCB AP7383-33W5-7: https://jlcpcb.com/partdetail/DiodesIncorporated-AP7383_33W57/C3750002
- TI TL331: https://www.ti.com/lit/ds/symlink/tl331.pdf ; TLV431A: https://www.ti.com/product/TLV431A
- Diodes AP63203: https://www.diodes.com/part/view/AP63203 ; JLCPCB: https://jlcpcb.com/partdetail/AP63203WU-7/C780769
- JLCPCB TPS259474ARPWR: https://jlcpcb.com/partdetail/TexasInstruments-TPS259474ARPWR/C3662807
- USB Type-C R2.0: https://www.usb.org/sites/default/files/USB%20Type-C%20Spec%20R2.0%20-%20August%202019.pdf

## 7. 引き継ぎと判断ゲート

PB0完了、PB1 LQFP48検討中、PB2保護回路候補・論理接続案まで。標準J2 5V主体、外付け前段高電圧対応、EN制御LDOを第一評価案とすること、AP63203降圧との総原価比較は提案。正式採用は未決定。回路図/PCBの実データ、正本文書、ローカルGitは変更していない。実行環境にKiCad CLIおよびユーザーの現在の回路図がないためERC/DRC未実施。次に部品採用/保護方針を合意し、回路定数・パッケージ・調達・総原価を確定、KiCad回路図に反映する。新旧の仕様・判断履歴を区別する。
