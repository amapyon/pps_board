# pps_board — PB2 本体電源方式・部品候補レビュー

- ID: PB2-PWR-01 / v0.1
- 日付: 2026-11-28
- 配置先: `docs/POWER_SUPPLY_REVIEW.md`
- 状態: 設計候補、承認前、未実装・未検証
- 基準: 初回コミット `b5eff03`（ユーザー提示ログ）。以降のローカル文書・Git状態は未確認。
- 関連要求: PWR-01/02/03, PD-01/02, USB-01/02, EXT-01, FW-01/02
- 基準資料: `pps_board_KiCad_HANDOFF.md` v0.2 §5、`PIN_ASSIGNMENT_LQFP48_DRAFT.md` v0.1。LQFP48は詳細検討対象で正式採用前。前回のピン案も未承認。今回の「進めて」は調査継続と解釈し、製品要求変更・部品発注・回路確定の承認とはみなさない。

## 1. 要求と暫定設計値

- 確定: J2 VBUSのみ通常給電。J1/J2 VBUS分離、GND共通。J1から給電しない。負荷経路のeFuseやスイッチを標準搭載しない。本体入力保護は別問題。
- 目標: PPS設定3.3～20V。J2は通常5V。J1/J2の60W電力経路は本体用変換器を経由しない。
- 提案: IC入力3.0V以下までの動作、最大推奨動作電圧24V以上（32～40V級優先）。最低電圧はケーブル・Source公差・保護部品・配線降下から再計算する。公称3.3VがIC端3.3Vとは限らない。
- 提案: 3.3V ±3%（3.201～3.399V）、連続200mAの能力。100/300mAも比較。電流予算案はMCU20mA、INA226 1mA、その他5mA、余裕24mAで本体50mA、外部150mA。すべて設計用仮値で実測・保証値ではない。USB/PD有効時のMCU推奨電源範囲はメーカー資料で3.0～5.3V。通常動作の3.3V仕様は維持。

## 2. 回路方式比較

| 方式 | メリット | 制約 | 判断案 |
|---|---|---|---|
| 4スイッチ同期昇降圧 | 1インダクタ、変換効率、非反転 | 広入力品は高価・大電流向けが多い | 第一方式候補 |
| SEPIC | 非反転、広入力、直流入力出力分離に有利 | 2巻線相当、結合C、整流D、外部補償、低負荷・EMIの評価 | 原価比較の対抗案 |
| 広入力buck＋低電圧buck-boost | 高耐圧と低電圧対応を分担 | 2段損失、低入力時の前段動作・起動・電流容量が鍵 | 保留、具体回路成立後に比較 |
| buck単独 | 安価、少部品 | 3.3V以下で3.3Vを安定生成できない | 不採用案（仕様緩和が必要） |
| 高耐圧LDO単独 | 単純 | 昇圧不可、20V/200mAで約3.34W損失 | 不採用案 |

## 3. IC候補（メーカー仕様の一次スクリーニング）

| MPN | 方式 | IC推奨入力 | JLCPCB番号 | 評価 |
|---|---|---|---|---|
| TPS55340RTER | SEPIC | 2.9～32V | C169167 | 価格が確認できた比較基準、広入力、外付け部品多い |
| TPS552872RYQR | 4スイッチ内蔵 | 3.0～36V | C22427496 | 高耐圧比較基準、最小入力余裕が小さい、高価 |
| MP28167GQ-A-Z | 4スイッチ内蔵 | 2.8～22V | C3188179 | 低電圧良好、FB設定、デフォルトVref 1V。入力過渡余裕が小さく保護成立が条件 |
| SC8721AQFER | 4スイッチ内蔵 | 2.7～22V | C669700 | 価格・最新版・起動条件・供給未確認。22V上限に注意 |
| LTC3115-1 | 4スイッチ内蔵 | 2.7～40V | 未確認 | 技術的に有力、高価格、調達未確定 |
| TPS63070 | 4スイッチ内蔵 | 2～16V | C109322 | 単独接続不可（20V非対応） |
| TPS63060 | 4スイッチ内蔵 | 2.5～12V | 未確認 | 単独接続不可 |

ICの電圧範囲はボードの保証範囲ではない。22V品には通常20Vとの差が小さく、単純なTVSの公称スタンドオフ電圧だけで安全性を判断しない。保護のクランプ/遮断電圧、公差、応答・エネルギー、IC絶対最大定格、配線寄生を照合する。SC8721（無印 C429907）はLCSCで新規設計非推奨・在庫なしの表示があり優先しない。MT3608は廉価な昇圧ICだが28V級スイッチ・通常のboostでは降圧不可。SEPIC流用は保証・スイッチ過渡余裕の根拠不足で採用しない。

## 4. コストの一次比較

2026-11-28閲覧の公開情報（検索キャッシュ含む）。JLCPCBカタログ登録は発注可能在庫や正式単価を保証しない。Economic/Standard表示はTPS55340/TPS552872で確認。TPS55340とMP28167-A-Zのページに治具必要の表示あり、現注文での適用は確認する。

| 部品 | 価格の出典 | 参考価格 |
|---|---|---|
| TPS55340RTER | LCSC | 1+ $2.8214 / 10+ $2.4901 / 30+ $2.2568 |
| TPS552872RYQR | LCSCの別品種ページの代替品欄 | $6.9453（少量参考、数量段階不明） |
| MP28167GQ-A-Z | DigiKey Japan | 443円（在庫切れ表示、JLC価格ではない） |
| SC8721AQFER | JLCPCB登録のみ | 未確認 |
| LTC3115EDHD-1#PBF | Mouser Japan | 1個 2,984.8円 / 10個 2,365.3円 |

JLCPCB公式料金表のEconomic Extended feeder loading $3.07/種類/注文を暫定使用。5枚 $0.614/枚、10枚 $0.307/枚、30枚 約$0.102/枚。150円/USDを固定の原価試算レートとすると約92/46/15円。TPS55340のIC代と1種類分の仮フィーダー費のみで、5枚約515円/枚、10枚約420円/枚、30枚約354円/枚。周辺部品・追加フィーダー・実装点数・治具・基板・送料等は含めず、LCSC単価を仮に代用した概算。JLC正式BOM価格は未取得。小ロットではIC価格と追加Extended品数を両方下げることが重要。

## 5. 電流予算とUSB条件

Iin = 3.3V × Iout / (Vin × η)（変換効率仮定80%、静止電流等を簡略化）。

| Vin | 本体50mA | 合計200mA | 合計300mA |
|---|---:|---:|---:|
| 3.0V | 69mA | 275mA | 413mA |
| 3.3V | 63mA | 250mA | 375mA |
| 5V | 41mA | 165mA | 248mA |
| 20V | 10mA | 41mA | 62mA |

変換器能力と外部端子への供給許容電流は別。USB 2.0のデフォルト電流条件（構成前100mAのケース）、サスペンド、Type-C Rp広告、PD契約・電圧遷移を検証。J2外部VBUS負荷を含めた合計入力電流で評価する。外部3V3負荷の常時接続で許容入力電流を超えない方策が必要。外部3V3だけにデフォルトOFFのロードスイッチを追加する案と、用途制限・DNP等を比較（後者だけで規格適合を主張しない）。これはJ1/J2 VBUS負荷スイッチを標準搭載しない要求とは別。外部から3V3を注入しない。復旧用給電は排他的構成を別検討。

## 6. 次回の回路具体化と検証ゲート

1. 暫定容量200mA、最小IC入力3.0V目標、24V以上推奨をユーザーと確認。厳密な最低入力はSource公差・配線・保護の降下を積み上げる。
2. TPS55340 SEPICの基準回路（2巻線相当、結合C、整流D、補償、FB、SS等）と4スイッチ方式を設計比較。IC単価のみで採用せず、SC8721A/MP28167-Aなどは保護込みで評価。FB/EN・自律起動、低負荷安定、スイッチ耐圧、容量/DCバイアス、熱、EMI、BOM価格を確認。SEPICのスイッチ/ダイオード理想ストレスはVin+Vout程度、実際はVF・リンギングも含む。
3. USB投入時の容量・突入、J2外部負荷の電流予算、J1のみ・J2抜去時のCC/ADC/USB等からの寄生給電、入力保護と逆流、SDIを検討。GND共通で絶縁ではない。
4. 電流制限電源で、無負荷→50→100→200mA、5V起動→3.3/3.0/9/15/20V、両方向スイープとステップ、低電圧再起動、Hard Reset・切断時の安全復帰、入力・出力過渡、USB列挙/PD通信/INA226精度、温度とリップルを確認。3.0VはIC入力端での仮条件。高電圧・高電流負荷試験を先行しない。PPS電流制限で供給不足ならBOR・再起動・再契約を許容し無条件の動作継続を保証しない。目標値・判定条件は回路確定時に詳細化。

## 7. 判断記録・次チャット

- PB2-D01 提案: 本体容量200mA基準（本体50mA＋外部150mAの設計上の差分）。外部150mAを無条件保証しない。
- PB2-D02 提案: 4スイッチ同期昇降圧を方式第一候補、TPS55340 SEPICを価格比較の基準にする。22V級は入力保護含め成立するまで保留。部品採用未決定。
- PB2-D03 提案: 3.0V以下のIC動作と24V以上の推奨上限を目標とする。既存公称PPS範囲は変更しない。
- PB2-D04 未決定: USB電流予算に対応した外部3V3給電方法。負荷経路の保護非搭載は維持。
- PB1残件: LQFP48正式採用、ピン表と公式原本版、I2Cロット・PC16条件、ライブラリ、MCU基本回路。
- PB2現在地: 初期要求・方式/IC候補・価格参考調査。正式BOM・回路図・実機・発注未実施。ローカルの正本文書・Git・旧Explorerに変更なし。次は電源容量の合意と低コスト候補の詳細BOM・保護比較。

## 8. 参照先

- WCH: https://www.wch-ic.com/products/CH32X035.html ; データシート公開ミラー https://ch32-riscv-ug.github.io/CH32X035/datasheet_en/CH32X035DS0.PDF （版確認はPB1残件）
- TI TPS55340: https://www.ti.com/product/TPS55340 ; https://jlcpcb.com/partdetail/TexasInstruments-TPS55340RTER/C169167 ; https://www.lcsc.com/product-detail/C169167.html
- TI TPS552872: https://www.ti.com/product/TPS552872 ; https://jlcpcb.com/partdetail/TexasInstruments-TPS552872RYQR/C22427496 ; https://www.lcsc.com/product-detail/DC-DC-Converters_Texas-Instruments-TPS552872QWRYQRQ1_C22397842.html （代替品欄の価格）
- MPS: https://www.monolithicpower.com/en/products/power-management/switching-converters-controllers/buck-boost/mp28167-a.html ; https://jlcpcb.com/partdetail/3750121-MP28167GQ_AZ/C3188179 ; https://www.digikey.jp/ja/products/detail/monolithic-power-systems-inc/MP28167GQ-A-Z/15839031
- SC8721A: https://jlcpcb.com/partdetail/SouthchipSemicon-SC8721AQFER/C669700 （品番・入力範囲確認、メーカー正式版入手待ち）; SC8721無印 https://www.lcsc.com/brand/1029-11653.html
- ADI: https://www.analog.com/en/products/LTC3115-1.html ; https://www.mouser.jp/ja/c/semiconductors/power-management-ics/voltage-regulators-voltage-controllers/?series=LTC3115-1
- 除外品: https://www.ti.com/product/TPS63070 ; https://www.ti.com/product/TPS63060 ; https://jlcpcb.com/partdetail/MT3608/C84817
- JLCPCB価格表: https://jlcpcb.com/help/article/pcb-assembly-price
