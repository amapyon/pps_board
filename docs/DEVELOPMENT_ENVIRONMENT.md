# 開発環境（v0.2：2026-11-28 環境確認結果）

| 項目 | 方針 | 状態 |
|---|---|---|
| OS | Windows 11 | 現環境未確認 |
| シェル | Windows PowerShell 5.1 | 5.1.26100.9818 |
| KiCad | 10.0.8を当面の基準版とする案 | CLI 10.0.8確認済み |
| Git | 単一ルート、main、remoteは別途合意 | 2.54.0.windows.1、初期化済み |
| VS Code | Markdown・FW・PCコード | 1.148.0 x64 |
| FW | ch32fun / xPack RISC-V GCC / GNU Make候補 | 採用未決定 |
| USB ISP | WCHISPTool / wchisp等の候補 | 書込み未検証 |
| SDI | WCH-LinkE / 対応ツール | 新基板未検証 |
| PCソフト | Python 3 / pyserial候補 | Python 3.13.14確認済み、pyserial・採用未決定 |
| PCBA | JLCPCB / LCSC部品情報 | 正式見積未実施 |

## 2026-11-28の環境確認証跡
ユーザー提示の Bootstrap: COMPLETE ログに基づく。初期ZIP SHA-256照合成功、21ファイル配置、Gitルートは `C:\Dropbox\my\circuit\pps_board`、main、初回コミットなし（ログ時点）。CLIは `C:\Program Files\KiCad\10.0\bin\kicad-cli.exe`。OSの正確な版、FWツールチェーン、ライブラリ版、実機は未確認。

## 最初の確認（変更なし・再確認用）
Windows PowerShellで以下を実行する。フォルダ・Git状態・ツールの確認だけ。既存フォルダを作成・変更しない。

```powershell
& {
    $ErrorActionPreference = 'Stop'
    $root = 'C:\Dropbox\my\circuit\pps_board'
    Write-Host "Root exists: $(Test-Path -LiteralPath $root -PathType Container)"
    $PSVersionTable.PSVersion
    foreach ($name in @('git.exe','code','python.exe','kicad-cli.exe')) {
        Get-Command $name -All -ErrorAction SilentlyContinue | Select-Object Name,Source
    }
    $kicadRoot = Join-Path $env:ProgramFiles 'KiCad'
    if (Test-Path -LiteralPath $kicadRoot) {
        Get-ChildItem -LiteralPath $kicadRoot -Directory | ForEach-Object {
            $cli = Join-Path $_.FullName 'bin\kicad-cli.exe'
            if (Test-Path -LiteralPath $cli) {
                Write-Host $cli
                & $cli version
                if ($LASTEXITCODE -ne 0) { throw 'KiCad version failed' }
            }
        }
    }
    if (Test-Path -LiteralPath $root -PathType Container) {
        Get-ChildItem -LiteralPath $root -Force | Select-Object Mode,Name
        if (Get-Command git.exe -ErrorAction SilentlyContinue) {
            & git.exe -C $root rev-parse --show-toplevel
            if ($LASTEXITCODE -eq 0) {
                & git.exe -C $root status --short --branch
                if ($LASTEXITCODE -ne 0) { throw 'Git status failed' }
            } else { Write-Host 'Git root not confirmed; do not initialize yet.' }
        }
    }
}
```
PATHに見つからないツールは未導入とは限らない。Program Files以外へのインストールは別途確認。Gitが親リポジトリを検出した場合は入れ子管理を避けるため初期化前に相談する。

## KiCad
`hardware/kicad/pps_board.kicad_pro`、`.kicad_sch`、`.kicad_pcb` はKiCadで作成する初期プロジェクト。3ファイルの存在確認済み（設計内容は未レビュー）。独自ライブラリは `hardware/libraries/`、プロジェクトの sym-lib-table / fp-lib-table から `${KIPRJMOD}/../libraries/...` を参照。標準ライブラリは使用バージョンを記録する。KiCadプロジェクトを開いたまま複数PCでDropbox同期編集しない。

設計正本と承認済み製造リリースはGit管理。個人設定、ロック、バックアップ、作業中の出力、生ログは除外。正式リリースにGerber/ドリル、BOM、CPL、組立構成、設計コミット、KiCad版、レビュー結果を保存する。公式資料は REFERENCES.md。
