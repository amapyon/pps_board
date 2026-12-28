# pps_board

電源制御と電圧・電流計測が得意な汎用マイコンボード。旧PD/PPS Explorerとは独立。
- ローカルルート：`C:\Dropbox\my\circuit\pps_board`
- MCU：CH32X035C8T6（LQFP48）を設計候補として使用中。製品仕様書の記載はCH32X035G8R6（QSOP28）のままで、正式変更は未承認。
- 回路・PCB：KiCad 10.0.8 / 製造・実装：JLCPCB
- 状態（2026-12-29整理）：**回路図はレビュー版v09まで作成済み、PCBは配線途中（PB8-04 v10）。製造データ未作成、未発注、実機未検証。製造・通電はHOLD。**

## 現在の状況

最終の検証実行は2026-11-30 08:43 JST（PB8-04 v10）。

| 工程 | 状態 | 根拠・残り |
|---|---|---|
| 回路図 | v09作成済み、ERC 0エラー / 0警告 | 53部品（実装候補37、DNP 16）。定数・保護部品に未確定あり |
| 部品配置 | 配置済み（暫定） | 基板外形 20.32 × 81.28 mm、4層 |
| 電源配線 | 未接続なし | 3A通電時の温度・電圧降下は未評価 |
| 信号配線 | **途中：未接続61件** | GPIOの大半、I²C、INA_ALERT、LDO_EN、BOOT、SDI、V_SENSE、外部シャント検出、USB D+の一部（D302・BOOT側） |
| DRC | 未接続以外はシルク警告137件のみ | 重なり65、マスク上64、基板端8 |
| 製造データ | 未作成 | Gerber / ドリル / 発注用BOM / CPL / 見積 |
| ファームウェア・PCソフト | 未着手 | 各フォルダーは説明用READMEのみ |
| 実機検証 | 未実施 | [検証計画](docs/VALIDATION_PLAN.md)は全項目NOT_TESTED |

検証スクリプトの「PASS」は、その版で決めた条件（v10は未接続61件以下など）を満たしたという意味で、基板の完成や製造可を示すものではない。

### 最新の設計データ
- 回路図・PCB：[`hardware/kicad/drafts/pb8_04_v10_20261130_084345_795_…/`](hardware/kicad/drafts/pb8_04_v10_20261130_084345_795_179d25742b6748419d3c53a63dbb1c75/) の `pb6_usb5_review_v09.kicad_pro`（ファイル名はv09だが、PCBはv10）
- 検証ログ：[`logs/validation/PB8_04_V10_20261130_084345_795_…/`](logs/validation/PB8_04_V10_20261130_084345_795_179d25742b6748419d3c53a63dbb1c75/)
- 版の説明：[回路図v09](pb6_usb5_v09_logfix_20261129/docs/PB6_USB5_INTEGRATION_V09.md)、[PCB v10](pb8_04_signal_v10_20261130/README.md)

`hardware/kicad/pps_board.kicad_*` は設計正本の置き場所だが、現在は空の初期プロジェクトで、最新設計は未反映。

### 初期仕様からの主な変更
| 項目 | 初期仕様 v0.2 | 現在の設計 |
|---|---|---|
| MCU | CH32X035G8R6（QSOP28） | CH32X035C8T6（LQFP48、候補） |
| 本体給電 | J2 VBUS 3.3〜20V | J2の5V、またはJ502の5V端子から外部5V（J2ケーブルを必ず抜く） |
| 3.3V電源 | 非反転昇降圧が第一候補 | LDO XC6227C331MR-G（候補） |
| PD/PPS制御 | J1 / J2を切替 | J1専用。J2は5V固定とUSBデータ |
| 外部端子 | 未決定 | 25ピン×2列（J501 / J502）。電源・計測端子も集約 |
| 基板 | 2層を最初の比較条件 | 4層 |

経緯：[5V専用給電への変更](docs/PWR_USB5_ONLY_REQUIREMENT_CHANGE.md)、[5V入出力端子の追加](pb6_usb5_v09_logfix_20261129/docs/PB6_USB5_INTEGRATION_V05.md)、[ADC逆給電保護を不採用](docs/ADC_BACKFEED_DECISION_PB6_02.md)、[LQFP48の検討](docs/MCU_LQFP48_STUDY.md)。

### 発注までの残作業
1. 残り61件の配線を完了し、シルク警告を整理する。
2. 未確定事項を決める：MCU型番の正式承認、ESD部品（D301〜D306）、USBコネクタのランド寸法（GND側を暫定的に短縮）、5V出力の電流上限、J1のCC保護。
3. 3A経路、USB配線、層構成をレビューする。
4. 承認した設計を `hardware/kicad/` の正本へ反映し、Gitにコミットする。
5. Gerber / ドリル / BOM / CPLを出力して照合し、JLCPCBの見積を確認してから発注する。

## 文書
次の文書は主に2026-11-28時点の内容で、上記の変更は未反映。食い違う場合は、上記の「最新の設計データ」と変更記録を確認する。
- [製品仕様](docs/PRODUCT_SPEC.md)：初期仕様v0.2の全文。
- [設計判断](docs/DESIGN_DECISIONS.md)：初期の判断と理由、保留事項。
- [ピン表](docs/PIN_ASSIGNMENT.md)：QSOP28の旧案。LQFP48は[設計案](docs/PIN_ASSIGNMENT_LQFP48_DRAFT.md)を参照。最終的な接続は最新の回路図で確認する。
- [回路ブロック](docs/HARDWARE_ARCHITECTURE.md)：初期の論理構成。
- [ロードマップ](ROADMAP.md)：PB1以降が「未着手」のまま。フォルダー名のPB8-02〜04は配置・電源配線・信号配線を指し、ロードマップのPB8（製造準備）とは異なる。
- [引き継ぎ](HANDOFF.md)：初期時点の引き継ぎ。

そのほか：[開発環境](docs/DEVELOPMENT_ENVIRONMENT.md)、[検証計画](docs/VALIDATION_PLAN.md)、[資料](docs/REFERENCES.md)、[開発ルール](DEVELOPMENT_RULES.md)。電源・USB/CC・計測の個別レビューは `docs/` にある。

## ディレクトリ
| 場所 | 内容 |
|---|---|
| `hardware/kicad/` | 設計正本の置き場所（現在は空の初期プロジェクト） |
| `hardware/kicad/drafts/` | 版ごとのレビュー用設計データ |
| `hardware/libraries/` | 独自ライブラリ（未作成） |
| `hardware/manufacturing/` | 承認済み製造リリース（未作成） |
| `logs/validation/` | ERC / DRC / ネットリストの検証ログ |
| `docs/` | 仕様、設計判断、レビュー、検証記録 |
| `firmware/`、`pc/`、`examples/`、`scripts/` | 説明用READMEのみ |
| ルート直下の `pb*`、`PB*` | 版ごとの配布ZIPと展開物、レビュー用ZIP。後続版の検証が旧版を参照するため、確認せずに削除しない |

Gitのコミットは2026-11-28の初回コミットのみ。それ以降の設計データ、文書、ログは未コミット。

## 注意
- PD_VBUSとPC_VBUSは接続しない。GNDは共通で非絶縁。
- J502の5V端子はPC_VBUSに直結し、逆給電保護はない。外部5Vを入れるときはJ2のケーブルを必ず抜き、同時に給電しない。
- 負荷遮断は標準搭載しないため、MCU停止時もVBUSが残り得る。
- J1の3.3〜20V・3A・60Wは設計目標で、未検証。ブレッドボードに負荷電流を流さない。
- 製造・通電はHOLD。この状態で発注や実機への通電をしない。
