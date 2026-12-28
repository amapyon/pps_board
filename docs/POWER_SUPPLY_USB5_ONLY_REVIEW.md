# PB2再レビュー — PC USB 5V専用電源

2026-11-29 JST / pps_board / REVIEW / 製造 HOLD

## 基準と決定状態
- ユーザー決定: CH32X035への給電はPCのUSB 5Vのみ。J2はPD契約を要求しない設計解釈、J1 PD/PPS 3.3〜20V・3A目標とJ1/J2 VBUS分離・共通GND・INA226独立計測を維持。
- `PWR_USB5_ONLY_REQUIREMENT_CHANGE.md`、`POWER_SUPPLY_TPS709_V06_REVIEW.md`、初期 `pps_board_KiCad_HANDOFF(1).md`、PB5 v01 ZIPのBOM/ピン接続表を確認。基準ZIP SHA256 ff81b3600d547e7a0f0173b33a5386ea51a5a3d43b092d8114464dd43aad6444。PB5のユーザー報告ERC 0/0、252 named + 9 NCは旧版に限定。
- 既決定TPS70933DBVR＋入力PPTC方式を維持。以下のPPTC変更、TVS候補、削除対象の実装は提案。既存KiCad、BOM、Git、正本文書は未変更。

## LDO比較
|型番|動作Vin上限|公称Iout|逆電流遮断|EN|出力放電|JLCPCB|
|---|---:|---:|---|---|---|---|
|TPS70933DBVR|30V|150mA|条件付きあり|内部300nAプルアップ|なし|C89347 Extended|
|AP2112K-3.3TRG1 (Diodes)|6V|600mA|なし|内部プルダウン、外部プルアップ必要|あり、典型60Ω|C51118 Extended|
|TLV75533PDBVR|5.5V|500mA|なし（外部保護を要検討）|あり|あり|C404027、分類未確認|
- TPS70933の50mA時dropout max650mV、ENはVINへ直結しない。OUT<1.8VかつVIN<OUTのとき逆電流の可能性がある。EN停止時の放電は外部負荷依存。採用済みTPS70933を維持推奨。5V専用だからといって低耐圧品が必ず安価・安全とは限らない。
- AP2112-3.3のdropout max8mV@10mA、200mV@300mA、400mV@600mA（別電流条件）。50mA時の保証値を補間しない。AP2112はEN外付けプルアップと逆流対策、過渡耐圧の再設計が必要。TLV755Pも逆電流対策必要。
- JLCPCB公開キャッシュのTPS70933 1+ $0.0983、現行PPTC 1+ $0.1124（取得元のキャッシュ日が異なる、現行価格ではない）。AP2112のJLCPCB価格は取得できず、BournsのJLCPCB実装分類・価格は詳細ページ取得不能。異なる仕入先や時点の価格を用いた削減額の確定はしない。正式PCBA見積未確認。

## PPTC比較と低電圧
|型番|Vmax|Ihold@23C|Itrip@23C|Rmin|R1max|パッケージ|JLCPCB|
|---|---:|---:|---:|---:|---:|---|---|
|SMD1206P010TF|60V|100mA|250mA|1.5Ω|10Ω|1206|C492007 Extended|
|MF-FSMF010X-2|15V|100mA|300mA|0.9Ω|6Ω|0603|C210355（検索結果、実装可否要確認）|
- 新仕様の第一候補はBourns MF-FSMF010X-2。XIAO参考設計にも同シリーズ採用例。100mA保持のままR1maxを40%削減、実装面積縮小。Itripは増えるため同等の過電流特性とはみなさない。BournsのIholdは40C 80mA、50C 70mA、60C 60mA、70C 50mA、85C 30mA。50mAは本体＋外部負荷の暫定合算上限。局所温度・突入・復帰・短絡協調を検証。R1maxは規定試験後の値で高温動作中の抵抗上限保証ではない。
|J2端子電圧|現行10Ω|候補6Ω|
|---|---:|---:|
|5.00V|4.50V|4.70V|
|4.75V|4.25V|4.45V|
|4.40V|3.90V|4.10V|
上記は50mA、配線/静止電流無視のREG_IN計算値。3.3+0.65=3.95Vを簡易目安とすると4.4V時の候補の余裕は150mV。出力公差、負荷過渡、抵抗温度特性、ケーブル等を含めた保証ではない。4.4Vは設計スクリーニング条件で規格上の保証下限と断定しない。PPTCは定電力保護でも50mA電流リミッタでもない。15V品は20V誤印加に耐えるとはいえず、故障耐性が必要なら60V品維持/別保護を検討。J1側へ流用しない。

## TVS候補
- D203 はREG_IN–GND（K/A）。TPS709 IN abs max32V。5V専用ではSMAJ6.0A Littelfuse C223993 (Extended)を候補にする。VRWM 6V、VC 10.3V@38.8A/10/1000µs（JLCPCB公開仕様）、SMA既存パッドを利用可能な候補。メーカー仕様、パッド・リーク・実装価格未確定。5.0V VRWM品を安易に採用しない（通常USB電圧変動を含む）。
- PPTC後段のTVSはコネクタ直近のESD対策と同一ではない。配線寄生、TVSの負方向クランプ、PPTC過渡耐量、漏れ電流、PC供給の電流制限との協調を検証。持続過電圧時の発熱/遮断は保証しない。DNPは保護成立を意味しない。製造前に搭載有無を確定。
- 低耐圧LDOには10.3Vクランプをそのまま使用できない。誤接続時の20V耐性は新仕様の通常動作要求とは別の故障要件。J1保護は本レビューの対象外、未解決。

## 次版の回路差分案
```
J2 PC_VBUS -- F201 -- REG_IN -- U201 TPS70933 -- 3V3
                          |                    |
                     C201 1uF              C202 4.7uF
                          |                    |
                         GND                  GND
REG_IN -- D203 (K/A, TVS候補) -- GND
U201.EN -- SW201 (NO) -- GND   [内部プルアップ、VIN接続なし]
3V3 -- C204 10uF / C205 100nF -- GND (MCU近傍、各並列)
```
- R201, J201を削除し、F201.1をPREINからPC_VBUSへ変更。PREINネット廃止。F201候補を変更するなら0603専用ランドパターンの寸法・パッドをメーカー資料と照合（通常の0603抵抗フットプリントを無検証で流用しない）。C201 1uF/50Vは現行維持、16V等はTVS条件確定後の代替候補。C202/C204/C205、SW201、U201ピン配置維持。D203は採用未確定のためDNPを維持するレビュー案。電源ブロック10部品→8部品（DNP1、実装候補7）。PB5全体61→59部品（他の変更は含まない）。
- J2側CC選択回路 R307/R308/JP301 の削除は別の統合変更で扱う。R305/R306はJ1専用評価抵抗候補。J2のR303/R304 Rdを維持。J504 PC_VBUS出力削除、J2 ADC R413/R414/C404削除とPA1再割当は承認待ち。J2 VBUS presence/USB detach検出が必要かをファームウェア・自己給電/寄生給電の検討と合わせて判断。J1 ADC非給電対策、J1 CC保護は引き続きOPEN。

## 電気的な確認事項
- Ta40C、thetaJA212.1C/W、REG_IN=5.5V、Iout=50mAでLDO損失110mW、Tj概算63.3C（IC静止電流と実PCB熱条件無視）。5V専用で熱設計は容易になるが外部負荷上限は実測まで未確定。
- J2 USB列挙前・通常・サスペンド・復帰の電流予算。Type-A/C、VBUS 5.0/4.75/4.4VでREG_IN、3V3、USB/PD/INA226動作確認。突入電流（直接容量とLDO充電負荷）を測定。USBの許容値は適用仕様から確定する。
- J1だけ接続、J2抜去、EN RESET、外部GPIO/I2C/ALERT/SDI接続時のVDD・VBUS逆流を確認。3V3外部給電禁止。J1が残留高電圧になる場合があり、CC/ADC/USB等の寄生給電対策は必要。J2側PD廃止でJ1の60W目標は変更しない。
- 回路確定後、新版を別フォルダで作成。全BOMのフットプリント存在・寸法照合、ERC 0/0、ネットリスト全端子照合、DNP組立状態も別途確認。実機試験と製造ゲートはNOT_TESTED/HOLD。

## 参照資料
- TI TPS709 SBVS186H: https://www.ti.com/lit/ds/symlink/tps709.pdf (仕様・7.3.4/7.4 テキスト取得、今回の画像取得失敗)
- Diodes AP2112 DS39724 Rev2-2: https://www.diodes.com/datasheet/download/AP2112.pdf (p.8画像確認); https://www.diodes.com/part/view/AP2112
- TI TLV755P: https://www.ti.com/product/TLV755P ; https://www.ti.com/lit/ds/symlink/tlv755p.pdf
- Bourns MF-FSMF: https://www.bourns.com/docs/Product-Datasheets/mffsmf.pdf (電気特性・温度表テキスト取得、画像取得失敗)
- JLCPCB: https://jlcpcb.com/partdetail/TPS70933DBVR/C89347 ; https://jlcpcb.com/partdetail/AP2112K-3.3TRG1/C51118 ; https://jlcpcb.com/partdetail/TexasInstruments-TLV75533PDBVR/C404027 ; https://jlcpcb.com/partdetail/pttc_polytronics_tech-SMD1206P010TF/C492007 ; https://jlcpcb.com/partdetail/MF-FSMF010X-2/C210355 ; https://jlcpcb.com/partdetail/Littelfuse-SMAJ60A/C223993
- 参考XIAO: https://github.com/suzan-works/XIAO_CH32X035 （既存参考設計レビュー）

## 判定
TPS70933維持を推奨。MF-FSMF010X-2とSMAJ6.0Aの正式採用は未承認。今回の成果物は設計レビュー記録と差分案のみ。価格・実装・電気的性能・KiCad ERC未検証。PB5基準回路および正本文書は変更しない。
