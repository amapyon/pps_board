param([string]$Root = 'C:\Dropbox\my\circuit\pps_board')
$ErrorActionPreference = 'Stop'
Set-StrictMode -Version Latest
$root = (Resolve-Path -LiteralPath $Root).Path
$zip = Join-Path $root 'pb4_measurement_v02_20261129.zip'
$expected = '2290af9bd5e69b1aaaab09c84f647b965eaa00fb9ccf902587baf2f24c6d30a2'
$cli = 'C:\Program Files\KiCad\10.0\bin\kicad-cli.exe'
foreach ($p in @($zip, $cli)) {
    if (!(Test-Path -LiteralPath $p -PathType Leaf)) { throw "Missing: $p" }
}
$python = (Get-Command python.exe -ErrorAction Stop).Source
$fp = 'C:\Program Files\KiCad\10.0\share\kicad\footprints\Package_QFP.pretty\LQFP-48_7x7mm_P0.5mm.kicad_mod'
if (Test-Path -LiteralPath $fp -PathType Leaf) { Write-Host 'MCU footprint: FOUND' } else { Write-Warning 'MCU footprint not found at default path; check library configuration.' }
$inaFp = 'C:\Program Files\KiCad\10.0\share\kicad\footprints\Package_SO.pretty\TSSOP-10_3x3mm_P0.5mm.kicad_mod'
if (!(Test-Path -LiteralPath $inaFp -PathType Leaf)) { throw "INA226 footprint not found: $inaFp" }
Write-Host 'INA226 footprint: FOUND'
if ((Get-FileHash -LiteralPath $zip -Algorithm SHA256).Hash -ne $expected) { throw 'ZIP SHA256 mismatch' }
Write-Host 'ZIP SHA256: PASS'
Add-Type -AssemblyName System.IO.Compression.FileSystem
$archive = [IO.Compression.ZipFile]::OpenRead($zip)
$existing = 0
$total = 0
try {
    foreach ($entry in $archive.Entries) {
        if ([string]::IsNullOrEmpty($entry.Name)) { continue }
        $total++
        $target = [IO.Path]::GetFullPath((Join-Path $root $entry.FullName))
        if (!$target.StartsWith($root.TrimEnd('\')+'\',[StringComparison]::OrdinalIgnoreCase)) { throw 'Unsafe ZIP entry' }
        if (Test-Path -LiteralPath $target) {
            $existing++
            if (!(Test-Path -LiteralPath $target -PathType Leaf)) { throw "Not a file: $target" }
            $stream = $entry.Open()
            try { $hash = (Get-FileHash -InputStream $stream -Algorithm SHA256).Hash }
            finally { $stream.Dispose() }
            if ((Get-FileHash -LiteralPath $target -Algorithm SHA256).Hash -ne $hash) { throw "Existing file differs; no overwrite: $target" }
        }
    }
} finally { $archive.Dispose() }
if ($total -ne 13) { throw 'Unexpected ZIP entry count' }
if ($existing -eq 0) { Expand-Archive -LiteralPath $zip -DestinationPath $root }
elseif ($existing -ne $total) { throw 'Partial extraction detected. No files overwritten.' }
else { Write-Host 'Existing extracted files match ZIP; reuse.' }
$dir = Join-Path $root 'hardware\kicad\drafts\pb4_measurement_v02'
$sch = Join-Path $dir 'pb4_measurement_review_v02.kicad_sch'
$stamp = Get-Date -Format 'yyyyMMdd_HHmmss_fff'
$report = Join-Path $dir "erc_review_$stamp.rpt"
$netlist = Join-Path $dir "netlist_review_$stamp.xml"
if ((Test-Path -LiteralPath $report) -or (Test-Path -LiteralPath $netlist)) { throw 'Report path already exists' }
Push-Location -LiteralPath $dir
try {
    Write-Host "`n=== ERC ==="
    & $cli sch erc --exit-code-violations --output $report $sch
    $ercExit = $LASTEXITCODE
    if (!(Test-Path -LiteralPath $report -PathType Leaf)) { throw "ERC report missing (exit $ercExit)" }
    Get-Content -LiteralPath $report -Encoding UTF8
    Write-Host "ERC exit code: $ercExit"
    if ($ercExit -notin @(0,5)) { throw "Unexpected ERC exit code: $ercExit" }
    & $python (Join-Path $dir 'verify_erc.py') $report
    $stageExit = $LASTEXITCODE
    Write-Host "`n=== Netlist ==="
    & $cli sch export netlist --format kicadxml --output $netlist $sch
    if ($LASTEXITCODE -ne 0 -or !(Test-Path -LiteralPath $netlist -PathType Leaf)) { throw 'Netlist export failed' }
    & $python (Join-Path $dir 'verify_netlist.py') $netlist
    $netExit = $LASTEXITCODE
    Write-Host "Netlist verification exit code: $netExit"
} finally { Pop-Location }
if ($stageExit -ne 0 -or $netExit -ne 0) { throw 'Review required: ERC or netlist check failed.' }
Write-Host 'STAGE ACCEPTED / NETLIST PASS (raw ERC expected warnings; electrical performance NOT_TESTED)'
