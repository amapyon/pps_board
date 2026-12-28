# PB5 外部端子・統合回路 v01 検証記録

- 対象: pps_board（旧 PD/PPS Explorer とは別製品）
- 検証日時: 2026-11-29 03:03:26 JST（ユーザー提供ログ）
- 基準: `pb5_external_v01_20261129.zip`
- SHA-256: `ff81b3600d547e7a0f0173b33a5386ea51a5a3d43b092d8114464dd43aad6444`
- 検証スクリプト: `Test-PB5-EXTERNAL-V01.ps1`
- 判定: **ERC PASS / NETLIST PASS（設定済み静的検証の範囲）**
- 電気的性能: NOT_TESTED / 製造承認: 未実施

## 1. 実行結果

| 検証項目 | 期待 | 実績 | 判定 |
|---|---|---|---|
| ZIP SHA-256 | PASS | PASS | PASS |
| BOMフットプリント存在確認 | 18/18 | 18/18 | PASS |
| ERC errors | 0 | 0 | PASS |
| ERC warnings | 0 | 0 | PASS |
| ERC exit code | 0 | 0 | PASS |
| 名前付き物理端子 | 252 | 252 | PASS |
| MCU予約端子 | 0 | 0 | PASS |
| NC端子 | 9（省略許容） | 9（省略許容） | PASS |
| ネットリスト検証終了コード | 0 | 0 | PASS |

ERCレポート: `hardware/kicad/drafts/pb5_external_v01/erc_review_20261129_030325_161.rpt`。
ログはユーザーがWindows環境で実行した結果であり、この記録の作成時にローカルPCへアクセスして再実行したものではない。実行時のNC検証はネットリスト上の省略を許容する。フットプリントの実在は確認済みだが、全パッド寸法・番号・部品適合性は未検証。

## 2. 基準版と範囲

PB5 v01をPB6のレビュー基準とする。ZIP原本は保存する。既存ファイルへの上書き、Gitコミット、製造発注、通電は行わない。

- PB1～PB5統合: 61物理部品（DNP候補25、実装候補36）、261端子。
- J501/J502: 1x22、2.54mm、GPIO35本＋I2C/ALERT共用3本。J503/J504: 独立VBUS出力候補。
- J1とJ2のVBUSは分離、GND共通。本体給電はJ2のみ。3V3外部注入禁止。
- TPS70933DBVR＋PPTCは採用決定済み。LQFP48、PC_VBUS外部端子、ヘッダー配置、PCB外形、その他保留部品の正式採否は別途決定する。
- 予約ラベル警告の推移: PB1 46 → PB3 40 → PB4 v02 35 → PB5 0。

## 3. ERCの除外チェック

ログに記録された既存除外4項目は維持されたまま。PB6では個別の妥当性を確認し、可能なものは有効化して再検証する。新たな除外による警告解消ではない。

- Global label only appears once in the schematic
- Four connection points are joined together
- SPICE model issue
- Assigned footprint doesn't match footprint filters

## 4. PB6レビュー順序（提案）

| ID | 対象 | 確認・判断内容 |
|---|---|---|
| PB6-01 | CC / PD | 外付けRdと内蔵終端の重複、非給電時CC、20V VBUS短絡対策、選択抵抗・ジャンパー排他 |
| PB6-02 | ADC / 逆給電 | R411/R413 DNPの解除条件、MCU非給電時注入・漏れ電流、VBUS監視の実現方式 |
| PB6-03 | 電源 / ESD | TVS型番と実装判断、USB・CC保護、PPTC低抵抗化、熱・突入・ENリセット、外付け前段電源 |
| PB6-04 | MCU / 計測 | LQFP48の正式採否、I2Cロット制限とUSB共存、INA226入力保護・精度、SDI/ISP |
| PB6-05 | 端子 / 製造 | 全ランドパターンの寸法・パッド番号、端子台・コネクタ定格、BOM・DNP・実装価格、基板寸法と3A電流経路 |
| PB6-06 | 統合検証 | 要求と接続表の照合、除外ERCルールの再評価、残リスクと製造前試験の判定、承認済み事項の正本反映 |

製造移行はPB6レビュー後に判断する。静的検証合格だけではCC終端・保護・PD/PPS実動作・電流容量・非給電安全性を保証しない。

## 5. 引き継ぎ

既存の `EXTERNAL_CONNECTORS_REVIEW_V01.md` と本記録を併用する。次工程はPB6。採用未確定の設計候補はユーザーの承認を経て変更する。正本のREADME/HANDOFF/ROADMAP等は未更新。Gitの状態は未確認。
