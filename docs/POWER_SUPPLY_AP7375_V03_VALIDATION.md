# PB2-09: v03 ERC実績・電気設計レビュー記録

- 記録日: 2026-11-28 (JST)
- 対象: hardware/kicad/drafts/pb2_ap7375_v03/pb2_ap7375_review_v03.kicad_sch
- 基準コミット: b5eff03 (初期セットアップ。v03は未コミット)
- 採用決定: AP7375-33W5-7 + PPTC方式。追加保護部品・定数は承認前。
- 配布ZIP: pb2_ap7375_erc_v03_20261128.zip
- SHA-256: 63dfa8f628a8861fed2262e6b8ad6d330cc5b5386f836c10b0ba895b2fceb3d4
- リリース判定: **HOLD（製造・PC接続不可）**

## 1. 検証実績（ユーザーのローカル実行ログ）

KiCad 10.0.8、ERC実行時刻 2026-11-28T20:34:26（レポート表記）。ZIP照合PASS、ダイオードフットプリントFOUND、プロジェクトファイル・ライブラリファイル存在確認済み。

```
** ERC messages: 0  Errors 0  Warnings 0
Exit code: 0
ERC: PASS
```

v02の2 errors / 17 warningsは解消。除外されているチェック（ログ記載）: Global label only appears once in the schematic; Four connection points are joined together; SPICE model issue; Assigned footprint doesn't match footprint filters. 除外理由の個別レビューは未実施。元ログはユーザー側 erc_review.rpt に保存済み。本書はログの要約であり原本ではない。

## 2. 配布物の静的確認

配布ZIPのSHA-256を再計算し一致。PB2_PIN_NETS.csvは物理15部品・38端子（OUTAのNC 1端子含む）。U201、U202の番号・機能と参照資料の端子表を照合。KiCadから出力した実ネットリストとの比較は未実施。

| 項目 | 結果・残課題 |
|---|---|
| U201 AP7375 | VIN=REG_IN、EN=REG_EN、VOUT=3V3、GNDおよびNCはGND。端子割り当て整合。 |
| U202 TPS3701 | VDD=REG_IN、INB=OV_SENSE、OUTB=REG_EN、INA=GND、OUTA=NC。端子割り当て整合。 |
| OVP | R202 191kΩ/R203 10kΩでFUSED_INを監視。公称立上り8.04V、復帰7.92945V（ICの代表値）。抵抗±1%、基準397〜403mVで約7.83〜8.26V（入力バイアス等は別）。PC_VBUSそのものを監視していない。 |
| EN | R204 10kΩ/R205 4.7kΩ、OUTB開放時の分圧比0.3197。REG_IN=3.66Vなら約1.17V（EN負荷無視）。起動時やUVLOのOUTB高インピーダンス状態は要確認。 |
| D201 | FUSED_INからREG_INへの直列ダイオード。低電圧起動・逆方向漏れの評価未実施。 |
| D202 | 3V3からREG_INへの逆電圧緩和。AP7375のVOUT−VIN上限0.3Vを保証できないため保護成立は未承認。PMEG4030ERは100mA/25℃でVF最大0.33V。 |
| F201 | PPTCは定電力遮断ではない。保持・トリップ・温度・復帰後抵抗を含め検証。 |
| D203 | FUSED_INにTVS。TPS3701の36V動作上限との余裕、故障時電流、配線寄生を検証する。 |
| C201/C202/C203 | 1µF/10µF/100nF。実効容量・突入要確認。コネクタ側2.2µFはv03のBOMにないためPB3で容量総量を評価し、重複搭載しない。 |

## 3. 優先設計課題（いずれも未承認）

1. AP7375の逆電圧対策: D202だけに依存しない。3V3を出力専用とする案、SDI/GPIO/ADC/CC/USB信号からの非給電時注入対策、逆電圧を定格内に保つ回路を検討。単に外部給電禁止とするだけでは抜去時の出力コンデンサ放電問題は解決しない。
2. 5V起動: 50mA、PPTC復帰後10Ω、D201 0.33Vという仮定でJ2 4.4V時のREG_IN=3.57V。100mA時のドロップアウト最大0.36Vを目安にする場合、必要な3.66Vに達しない。値は全温度保証ではない。低抵抗の逆流阻止・PPTCを比較し、J2端子での最低電圧と負荷条件を確定する。
3. 過電力: REG_IN=7.5V、出力100mAでLDO損失420mW。100mA級PPTCや約8VのOVPだけでは遮断を保証できない。独立温度保護／電流制限と外部給電仕様を比較する。50mAは設計予算であってハードウェア制限ではない。
4. OVP: FUSED_IN監視ではPPTCの電圧降下分だけPC_VBUS側の遮断電圧が変動する。標準7.5V上限と9V以上外付けという案は未確定。過電圧時はMCUも停止しPD契約の安全な解除が保証されない。起動・復帰・外付け前段電源の5V起動を検証。
5. 実ネットリストの照合（KiCad XML export）、ピン・ランド・DNP確認、突入・過渡・熱試験、正式PCBA原価。試作の通電はPCではなく電流制限付き電源を使用し、異常試験は条件を別途レビュー。

## 4. 開発管理

- PB0: 完了（b5eff03）。PB1: LQFP48検討・割当案、正式採用未確定。
- PB2-06: AP7375＋PPTC方式採用済み。PB2-07: v03レビュー回路作成済み。PB2-09: 現行ERC設定でPASS。PB2電気設計は継続中。
- 次は実ネットリスト照合と上記1〜3の回路比較。正本の回路図、製品仕様、開発ルール、HANDOFF、ROADMAPはこの記録作成時点では変更していない。正本への統合は設計承認後。旧版を消さず、レビュー履歴を保持。
- Gitログ上は設計記録・drafts・配布ZIPが未追跡。配布ZIP、生成キャッシュ、ロックファイルはコミット対象から外す。元ログの保存方針とレビュー版の管理範囲を確認してから選択的にステージする。
- 運用改善案: 独立レビュー回路図は同名.kicad_pro、sym-lib-table、必要なライブラリとセットで配布。ERC・ネットリスト・電気設計レビューの判定を分ける。

## 5. 参照資料

- TI TPS3701, SBVS240C, Rev.C (2019-02), §5, §6.3, §6.5（§6.5画像確認）: https://www.ti.com/lit/ds/symlink/tps3701.pdf
- Diodes AP7375, DS44490 Rev.5-2 (2024-01), pp.2–4（テキスト確認、ページ画像取得失敗。前回参照したRev.8-2と最終照合が必要）: https://www.mouser.com/datasheet/2/115/AP7375-2940932.pdf
- Nexperia PMEG4030ER, 2023-01-23, Table 7: https://assets.nexperia.com/documents/data-sheet/PMEG4030ER.pdf
- KiCad 10.0 CLI: https://docs.kicad.org/10.0/en/cli/cli.html
