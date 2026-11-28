# 参照資料

初期仕様 v0.2 の参照資料一覧を保持。各資料の現行版照合は設計時に実施。


新チャットにも可能な限り資料を添付する。別チャットから旧チャットやローカルリポジトリを必ず参照できるとは限らない。

- WCH CH32X035製品ページ：https://www.wch-ic.com/products/CH32X035.html
- WCH CH32X035 Datasheet（QSOP28、端子表、AF表）：https://ch32-riscv-ug.github.io/CH32X035/datasheet_en/CH32X035DS0.PDF （公開ミラー。設計前にWCH公式最新版と版を照合。）
- プロジェクト資料 `CH32X035RM.PDF`（Reference Manual V1.9）：第20章 Flash/BOOT、第21章 USB PD、I²C/AF、USBFS、電源/リセット。
- プロジェクト資料 `USB_PD_R3.2_V1.2_2026_08_19_redline.pdf`：PPS CL §4.1.3.2.2、PPS電圧・電流条件・周期更新。USB Type-C規格と併せて確認する。
- TI INA226データシート：https://www.ti.com/lit/ds/symlink/ina226.pdf
- WCH ISP起動参考実装：https://github.com/maxgerhardt/ch32x035-arduino-usb-serial （PC17起動の例。公式仕様・実機の代用ではない。）
- WCH公式サンプル：https://github.com/openwch/ch32x035
- WeAct参照回路（旧評価機）：`WeAct-CH32X035_CoreBoard_V10 SchDoc.pdf`、https://github.com/WeActStudio/WeActStudio.CH32X035CoreBoard
- USB ISPツール候補：https://github.com/ch32-rs/wchisp 、https://wagiminator.github.io/apps/chprog/
- JLCPCB部品・実装価格：https://jlcpcb.com/parts 、https://jlcpcb.com/pcb-assembly


## 開発環境・製造資料（今回確認）
- KiCad公式CLI（9.0）：https://docs.kicad.org/9.0/ja/cli/cli.html （実使用版に対応する文書へ切替）
- KiCad公式入門（10.0）：https://docs.kicad.org/10.0/en/getting_started_in_kicad/getting_started_in_kicad.html
- JLCPCB実装FAQ：https://jlcpcb.com/help/article/pcb-assembly-faqs
- JLCPCB BOM/CPL：https://jlcpcb.com/jp/help/article/how-to-generate-the-bom-and-centroid-file-from-kicad

## 旧コードの参照・移植台帳
旧実証の概要は PRODUCT_SPEC.md §13。移植は未実施。対象パス、元コミット、ライセンス、取り込みファイル、差分、検証結果を移植時に記録。第三者資料の無条件公開はしない。
