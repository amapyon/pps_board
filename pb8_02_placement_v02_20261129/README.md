# PPS_BOARD PB8-02 placement v02

対象: PB6 USB5 v09 logfix (2026-11-29 19:41:33 JST Windows validation PASS)。この配布物は配置候補生成のみ。製造・通電 HOLD。

## 固定条件と探索条件
- J501/J502: 各25ピン、2.54mmピッチ、列間17.78mm。J501.24 I_IN、J501.25 I_OUT、J502.2 PC_VBUS、J502.23 3V3、J502.24 GND、J502.25 PD_VBUS。端子台J401/J503なし。
- 幅20.32mm、長さ76.2～127.0mmを2.54mm刻みで探索。上側J2、下側J1。pin1中心は上端から7.62mm。これらの外形/座標は候補。最初に見つかる矩形非干渉候補を採用し、数学的な最小長は保証しない。
- 2層、全フットプリント表面。53部品、37 FIT candidate、16 DNP、17種類、246論理端子。DNPも配置しランドを保つ。基板厚・銅箔厚は最終未決定。
- 実ライブラリのF.CrtYdとパッド包絡矩形を使用し、矩形間0.25mm、パッド包絡と外形の距離0.25mmを要求。USBはライブラリのPCB Edgeマーカーを利用。ヘッダー/USBのcourtyardの外形外への突出を条件付きで許す。コネクターの挿抜空間、実体干渉、電気的クリアランス、DRC合格は別レビュー。
- U201と電源部品をJ2側、R401とU401をJ501の末尾側へ優先配置。幾何配置のみ、配線長やインピーダンスの最適化は未実施。

## 実行（Windows PowerShell 5.1）
ZIPを `C:\Dropbox\my\circuit\pps_board` に保存。検証済み `pb6_usb5_v09_logfix_20261129.zip` が同じ場所に必要。配布メッセージのSHA256と照合後に実行する。展開済みの場合は同じファイルを上書きしない。

```powershell
& {
    $ErrorActionPreference = 'Stop'
    $root = 'C:\Dropbox\my\circuit\pps_board'
    $name = 'pb8_02_placement_v02_20261129'
    $zip = Join-Path $root ($name + '.zip')
    $dest = Join-Path $root $name
    if (Test-Path -LiteralPath $dest) { throw "Destination exists: $dest" }
    Expand-Archive -LiteralPath $zip -DestinationPath $dest
    powershell.exe -NoProfile -ExecutionPolicy Bypass -File (Join-Path $dest 'Build-PB8-02.ps1') -ProjectRoot $root
    if ($LASTEXITCODE -ne 0) { throw 'Placement generation failed' }
}
```

KiCad 10.0既定パスのbin/python.exe と pcbnew API を使用。必要時は `-KiCadHome` / `-KiCadPython` で指定する。インストールやPATHの永続変更はしない。元の回路図・BOM・ZIP・Git・既存ログは変更しない。元ZIPのSHA256とmanifestを照合し、新規固有draftへ回路図一式を複製。PCB生成後に再ロードし参照・DNP・ネット・座標を検査する。回路図XMLネットリストを既存検証器で再確認。未配線DRCは報告のみ（exit-code-violationsは付けない）。

## 生成物
`hardware\kicad\drafts\pb8_02_v02_<timestamp_GUID>\pb6_usb5_review_v09.kicad_pcb` とv09回路図一式。
`logs\validation\PB8_02_V02_<timestamp_GUID>\` に run.log（失敗時はrun_retry_*.log）、各コマンドのstdout/stderr、placement.csv、placement.svg、placement_trials.csv、footprint_sources.csv、physical_pad_nets.csv、critical_pad_distances.csv、netlist.xml、drc.rpt。距離CSVはパッド中心間直線距離、実配線長ではない。SVGは矩形配置図で3Dレンダリングではない。ログは検証完了時にメモリから新規FileStreamへ保存、最大8回別名で再試行。強制終了時のステータスログ消失リスクあり。

## 判定
PLACEMENT CANDIDATE GENERATED = 配置候補生成と報告の完了のみ。DRC PASS、製造許可、通電許可ではない。エラー時は停止し、既存/途中生成ファイルを保存したままとする。結果はコンソール全文、placement.svg、critical_pad_distances.csv、drc.rpt を共有する。エラー時は該当stdout/stderrも共有する。

## 配布前検証
v09 logfix ZIP/manifest・BOM・ピン表照合 PASS、Python構文 PASS、標準ライブラリ単体試験3件 PASS（仮矩形で76.2mmの配置候補成立、実寸ではない）。Windows PowerShell 5.1・pcbnew API実行 NOT_TESTED。実PCB配置・DRC・配線 NOT_TESTED。PPTC等ランド最終確認、ヘッダー3A通電、USB固定脚・基板厚、熱/電気特性、シルクは未解決。5V外部給電時J2を物理的に外す。ブレッドボードで大電流を流さない。
