# PB8-02 v02 (2026-11-29)
- v09 logfixを唯一の入力に固定。J401/J503撤去、左右25ピン、J2側5V I/Oを照合。
- 幅20.32mm・列間17.78mm、長さ76.2mmから2.54mm刻み。シャントをJ501末尾側、LDOをJ2側へ優先配置。
- 実パッド中心間距離CSV、ヘッダー端子の方向・ピッチ、再ロード時のDNP/参照/座標検査を追加。
- v09 logfixのメモリー蓄積・CreateNew・最大8回再試行方式に変更。元の回路・BOM・Gitは変更しない。
- Python単体試験3件PASS。Windows/KiCad実行NOT_TESTED。製造・通電HOLD。
