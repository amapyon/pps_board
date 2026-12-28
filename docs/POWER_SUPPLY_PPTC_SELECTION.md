# PB2: 本体電源 PPTC 選定・保護成立性レビュー

- 2026-11-28 / 設計案、採用未確定
- 前提: POWER_SUPPLY_FUSE_REVIEW.md、pps_board_KiCad_HANDOFF(1).md（PWR-01/02）。旧PD/PPS Explorerとは独立。
- J1の60W目標、J1/J2 VBUS分離、共通GND、J2のみから本体給電を維持する。J2外部負荷全体の電力制限は今回対象外。PC_VBUS端子は候補。

## 部品候補

| 型番 | JLCPCB | Vmax | Ihold | Itrip | サイズ | 備考 |
|---|---|---:|---:|---:|---|---|
| PTTC SMD1206P010TF | C492007 | 60V | 100mA | 250mA | 1206 | 第一評価候補、Extended、治具記載、Economic/Standard、公開1+ $0.1124 |
| TECHFUSE SMD0805-010-60V | C6851463 | 60V | 100mA | 300mA | 0805 | 小型低抵抗候補、Extended、Economic/Standard。価格・メーカー詳細PDF未確認 |
| TECHFUSE mSMD010-60V | C12068 | 60V | 100mA | 300mA | 1812 | Extended、治具記載、Economic/Standard |
| RUILON SMD1206P005TF | C20797 | 60V | 50mA | 150mA | 1206 | 高温時の保持余裕不足、Extended |
| JDT ASMD1206-010 | C135334 | 60V | 100mA | 250mA | 1206 | 代替候補 |

PTTC Rev.L (2019-07-24) の SMD1206P010TF: 最大故障電流10A、初期抵抗最小1.5Ω、R1max 10Ω（トリップ後1時間の最大抵抗であり初期最大抵抗とは異なる）、0.5Aで最大1.5秒のトリップ時間。23/40/60/70/85℃で推奨保持電流100/83/65/56/42mA。50mA品は同43/34/30/23mA（40/60/70/85℃）。PPTCの保持とトリップの間に不定領域があり、遮断後も残留電流あり。価格は公開スナップショットで、発注時の在庫・実装費ではない。

## 成立性

PTTCの電圧降下を50mAで試算すると、1.5Ωで75mV、R1max 10Ωを仮定した復帰後条件で500mV。低入力3.3Vでは前者でも余裕が小さく、後者ではLDO前が2.8Vとなる。J2の低電圧PPSは標準保証しない。5V起動、最低VBUS、復帰後抵抗、USB/PD動作を実測する。

HT7333-7 C114068: 30V動作上限、絶対最大33V、SOT89-3、1:GND 2:VIN 3:OUT（CEなし）、250mA典型、過熱停止150℃典型、θJA 200℃/W、損失定格0.5W@25℃。推奨入力範囲はVOUT+2V～30V（3.3V品は5.3V～）。5V運用は推奨範囲外であり実測だけで全個体保証としない。低入力で仕様を満たす代替LDO/降圧方式も候補に残す。30mAでドロップアウト最大300mV、50mAでの保証値なし。LDO内蔵電流制限が先に働き、PPTCがトリップしない場合がある。HT73Rxx-7のメーカー新シリーズも調達・仕様を再確認する。

損失予算0.3W、Ta40℃、θJA200℃/W、50mA仮定。20VでPPTCが導通し続ける場合、LDO損失約0.835W（PPTC降下無視）、9Vでは0.285W。PPTCが50mAで確実にトリップすることは保証されない。150℃の内蔵過熱停止は最終保護で、定常運用や独立した安全遮断とみなさない。

## 回路構成案

```
PC_VBUS --+--> PC_VBUS外部出力（候補、保護対象外）
          +--> R_SEL(0Ω標準) --+--> F1(PPTC) --> LDO --> 3V3
          |                    |
          +--> 外付け前段 --> PWR_PREIN
```
GND共通。外付け前段の入力はPC_VBUS、出力はPWR_PREIN、0Ωは全電源を外して除去。F1を選択後に置き両モードで本体分岐を保護する案に修正（外付け前段自体・その入力配線は保護しない）。外付け前段は5V起動・契約解除時に動作する必要。7805を直列に入れるだけでは不可。逆流、突入、未給電CC/ADC/USB注入、外部3V3からの逆給電を別途評価。F1のPCBランドはメーカー推奨寸法を照合。Cin/CoutはLDO最終型番に合わせUSB VBUS容量制約を含めて選定。

## 判断提案と検証ゲート

- F1は100mA/60V級を試作評価する候補。電力ヒューズとしては採用しない。
- 標準はJ2の通常5V。標準モードで9V以上の契約要求は禁止候補。高電圧は物理的な外付け前段接続とモード設定を条件とする。標準上限・下限、外部電流保証値は未決定。
- 独立ハードウェア保護が要求ならPPTCのみでは不成立。入力側駆動のOVPまたは温度スイッチ（ラッチ等）を検討。安価な32V級降圧DC-DCも同一条件で総原価比較し、単純なLDOに固執しない。
- 試験はPCでなく電流制限付き実験電源から開始。5V起動/最小VBUS、温度40℃等で通常電流・ピーク測定、外付け切替、F1電圧降下/復帰抵抗、短絡時の保護協調、異常9～20V入力時の熱・停止（定格超過前に中止）、PD復帰、非給電時注入を確認。安全成立まではPC接続で高電圧異常試験を行わない。
- KiCad、ERC、実機、正式価格、最新メーカー版照合は未実施。PDF画像取得失敗、テキストを参照。TECHFUSE詳細PDF取得失敗。

## 参照（2026-11-28取得、公開情報の時点差あり）
- https://jlcpcb.com/partdetail/pttc_polytronics_tech-SMD1206P010TF/C492007
- https://xonstorage.z8.web.core.windows.net/pdf/polytronics_smd1206p012tf48_xonjuly20_12_link.pdf
- https://jlcpcb.com/partdetail/TECHFUSE-SMD0805_01060V/C6851463
- https://jlcpcb.com/partdetail/TECHFUSE-mSMD01060V/C12068
- https://jlcpcb.com/partdetail/21509-SMD1206P005TF/C20797
- https://jlcpcb.com/partdetail/Shenzhen_JDTFuse-ASMD1206010/C135334
- https://jlcpcb.com/partdetail/HoltekSemicon-HT73337/C114068
- https://xonstorage.z8.web.core.windows.net/pdf/holtek_ht73337_apr22_xonlink.pdf
- https://www.holtek.com/page/contentlist?cMonth=0&cYear=2026
