# PB6 USB 5V専用化 統合レビュー v01

- 日付: 2026-11-29 JST
- 対象: pps_board（旧 PD/PPS Explorer とは別製品）
- 基準: `pb5_external_v01_20261129.zip`（SHA-256 `ff81b3600d547e7a0f0173b33a5386ea51a5a3d43b092d8114464dd43aad6444`）
- 参照: `PWR_USB5_ONLY_REQUIREMENT_CHANGE.md`、`POWER_SUPPLY_USB5_ONLY_REVIEW.md`、`EXTERNAL_CONNECTORS_V01_VALIDATION.md`
- 判定: REVIEW / 静的照合 PASS / KiCad ERC・実機 NOT_TESTED / 製造 HOLD

## 1. 要求と回路差分

PWR-01: J2のPC USB公称5Vのみから3V3を生成。PD-02はJ2のPPS廃止、J1専用PD PHYとする設計解釈。J1の3.3〜20V・3A・60W設計目標、独立VBUSと共通GND、INA226独立計測、USBデータ・ISP・SDI・GPIOを維持。

| 部品 | 変更 | 状態 |
|---|---|---|
| R201/J201 | 削除、PREINネット廃止 | 要求反映 |
| F201 | Pin 1: PREIN → PC_VBUS、Pin 2: REG_IN維持 | 要求反映 |
| F201 | MF-FSMF010X-2、C210355、0603、15V/100mA保持 | 候補、承認・ランド・調達確認待ち |
| U201 | TPS70933DBVR維持 | 採用済み |
| D203 | SMAJ6.0A C223993候補、REG_IN(K)–GND(A)、DNP | 保護成立未確認 |
| R307/R308/JP301 | 削除 | J2 PD廃止の反映 |
| R305/R306 | J1専用の直列0Ω評価リンクとして保持 | レビュー判断 |
| R301〜R304 | 既存外付けRdを維持 | J1内蔵Rdとの整合未確認 |
| J504 | PC_VBUS出力パッドはDNP保持 | 削除判断待ち、外部注入禁止 |
| R413/R414/C404 | J2 ADC分圧を保持、上側R413 DNP | 削除判断待ち、PA1割当維持 |
| R411 | J1 ADC上側DNP維持 | 非給電対策未確定 |

J2 PC_VBUS → F201 → REG_IN → U201 → 3V3。ENは内部プルアップ、SW201でGNDに短絡し停止。外付け前段入力なし。J1 CC1/CC2 → R305/R306 → PC14/PC15。J2 CC1/CC2は独立RdのみでMCUへ接続しない（ESD候補DNPは保持）。J1とJ2のVBUSを接続しない。J504は外部電源入力ではない。

## 2. 静的確認

- 61部品（36 FIT候補、25 DNP）→56部品（35 FIT候補、21 DNP）。
- 261物理端子→246物理端子（237名前付き、9 NC）。削除5部品15端子。残存246端子中245端子は旧版と同じネット、変更はF201.1のみ。
- 18種類のフットプリントをBOMに記載。存在・寸法はWindowsで確認。F201の標準 `Fuse:Fuse_0603_1608Metric` は候補に過ぎず、メーカー推奨ランドとの照合を製造前に実施。
- 元ZIPのSHA-256一致、BOM/回路図の部品値・フットプリント・DNP一致、ピン座標→配線→ラベル/NCの独立照合、ライブラリ定義の照合、括弧バランス確認済み。
- 合成XML・合成ERCレポートで検証スクリプトの合格/不合格ケースを確認。実際のKiCad CLI、Windows PowerShellは未実行。PB5のERC合格を本版には引き継がない。

## 3. Windows再検証

`pb6_usb5_v01_20261129.zip` と別添 `Test-PB6-USB5-V01.ps1` をプロジェクトルートに保存し、`powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\Test-PB6-USB5-V01.ps1` を実行。ZIP SHA256、ファイル衝突チェック、全18種類のフットプリント存在、ERC 0/0、237端子+9 NCの照合を要求する。既存版の上書きなし。検証報告の実績はユーザーログ取得後に記録。ERC除外4項目は従来どおり再レビュー対象。

## 4. 残課題・製造ゲート

1. J1のCC終端、非給電注入、20V短絡/ESD保護を決定する。J2専用5V化だけではJ1側の問題は解決しない。
2. J1 ADC非給電対策とVBUS監視実現、J2 ADC/PA1とJ504の採否決定。R411/R413の上側DNPは監視機能無効を意味する。
3. USB列挙前/サスペンド電流、最低入力4.4Vの設計スクリーニング、突入、復帰、温度、ENリセット、外部注入を確認。50mAは暫定予算でPPTCによる制限値ではない。15V耐圧PPTCは20V誤印加を保証しない。TVS DNPのため過渡保護未成立。
4. LQFP48正式採否、I2C/USB共存、部品定格/ランドパターン/調達、3A配線、残存ESD、ERC除外妥当性を確認。
5. 正本の要求・設計決定・検証計画・引継ぎ・ロードマップへの反映は未実施。本レビューと要求変更記録を併用し、旧J2 PPS記述を現行要求として扱わない。

KiCad旧版・正本文書・Gitは変更していない。製造・通電は承認しない。

## 参考資料
- Bourns MF-FSMF: https://www.bourns.com/docs/Product-Datasheets/mffsmf.pdf
- TI TPS709: https://www.ti.com/lit/ds/symlink/tps709.pdf
- KiCad公式フットプリント: https://gitlab.com/kicad/libraries/kicad-footprints/-/tree/master/Fuse.pretty
