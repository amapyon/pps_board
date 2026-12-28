# PB6 USB 5V専用統合回路 v01 — 検証記録

- 対象: pps_board（旧 PD/PPS Explorer とは別製品）
- 検証日時: 2026-11-29 13:50:26 JST（ユーザー提供ログ）
- 基準ZIP: `pb6_usb5_v01_20261129.zip`
- SHA-256: `c25b0e533f91cd0f243b7eb9e34e887b5fc27e43b8ad9d02b1e2b882be520a67`（配布ZIPの実ファイルを再計算）
- 結果: **ERC PASS / NETLIST PASS / electrical performance NOT_TESTED / 製造 HOLD**
- 参照: `PB6_USB5_INTEGRATION_V01.md`、`PWR_USB5_ONLY_REQUIREMENT_CHANGE.md`、`POWER_SUPPLY_USB5_ONLY_REVIEW.md`

## 1. 検証実績

Windows側のユーザー実行ログに基づく。こちらでのKiCad再実行ではない。

| 項目 | 実績 | 判定 |
|---|---|---|
| ZIP SHA256 | PASS | PASS |
| フットプリント存在 | 18/18 | PASS |
| ERC | 0 errors / 0 warnings | PASS |
| ERC終了コード | 0 | PASS |
| 接続済み物理端子 | 237 | PASS |
| NC端子 | 9（ネットリストでの省略許容） | PASS |
| MCU予約ラベル | 0 | PASS |
| ネットリスト終了コード | 0 | PASS |
| ランドパターン寸法・実機電気性能 | 未検証 | NOT_TESTED |

ERCレポート: `hardware/kicad/drafts/pb6_usb5_v01/erc_review_20261129_135024_369.rpt`

ERC除外項目（従来の設定、引き続き妥当性をレビューする）:
- Global label only appears once in the schematic
- Four connection points are joined together
- SPICE model issue
- Assigned footprint doesn't match footprint filters

## 2. 基準版と仕様

PB6 USB5 v01を次のレビューの基準とする。J2 PC USB公称5Vのみで本体給電。J1専用PD/PPS PHY、J1/J2 VBUS分離、共通GND。TPS70933DBVR採用済み、MF-FSMF010X-2はレビュー候補、D203 SMAJ6.0AはDNP。R305/R306は評価リンクとして維持。外付け前段電源とJ2 CC選択回路は削除済み。J504およびJ2 ADC回路は削除未承認のため保持。R411/R413はDNPで両ADC監視は無効。56部品（35 FIT候補、21 DNP）、246端子、18種類のフットプリント。

## 3. 次工程 PB6-02

目的: J2抜去時・EN RESET時など3V3が停止した状態でも、J1 VBUSや外部端子からMCUが寄生給電されない回路を設計し、J1 VBUS監視を有効化する。

- J1 ADCの100kΩ/12kΩ分圧、10nFフィルター、R411 DNPを出発点とする。
- PA0の許容電圧・注入電流・非給電時定格をメーカー資料で確認する。抵抗による電流制限だけで安全を保証できるとはしない。
- パワーオフ保護付きアナログスイッチ、分圧経路の電源連動遮断、独立計測ICの活用を比較する。既存INA226の独立計測要求は維持する。
- J2 ADCはEN停止時にもVBUSが存在する。削除または対策の判断は未承認。J504の外部出力も同様に扱う。
- CC、USB D+/D−、SDI、GPIO/I2C/ALERTについても非給電時注入を横断確認する。
- 対策採用後は新しいレビュー版を作成し、ERC・ネットリスト・フットプリントを再検証する。

## 4. 製造移行ゲート（未完了）

CC終端・短絡・ESD、ADC有効化、USB電流予算と突入、LDOリセット、PPTC定格・ランド、I2C/USB共存、MCU型番の正式承認、BOM調達・全ランド寸法、3A配線、ERC除外設定、要求との照合。実機性能はすべてNOT_TESTED。ERC PASSを電気的安全性や製造許可と同一視しない。

この記録の追加のみ。既存のKiCad、正本文書、Git、製造データは変更していない。
