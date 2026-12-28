[CmdletBinding()]
param(
    [string]$ProjectRoot = 'C:\Dropbox\my\circuit\pps_board',
    [string]$KiCadHome = 'C:\Program Files\KiCad\10.0',
    [string]$KiCadPython = ''
)
$ErrorActionPreference = 'Stop'
Set-StrictMode -Version Latest
$root = (Resolve-Path -LiteralPath $ProjectRoot).Path
$source = Join-Path $root 'pb6_usb5_v09_logfix_20261129.zip'
if (-not (Test-Path -LiteralPath $source -PathType Leaf)) { throw "Source ZIP missing: $source" }
if ((Get-FileHash -LiteralPath $source -Algorithm SHA256).Hash -ne 'bb24a4504e9f0033c644cdbdf9aa9d92bb99898da4b53b1843a32308574f48ac') { throw 'Source v09 hash mismatch' }
if ((Get-FileHash -LiteralPath (Join-Path $root 'pb8_04_signal_v08_20261129.zip') -Algorithm SHA256).Hash -ne '139cb9fa9c1d7f4a02926092c93248e3f07c187172e49c790ecd188db36ce13e') { throw 'Baseline signal v08 ZIP hash mismatch' }
if ((Get-FileHash -LiteralPath (Join-Path $root 'pb8_04_signal_v09_20261130.zip') -Algorithm SHA256).Hash -ne '22219b6f2d43719060de258ddaab98bdc06337dbda50805b0b84594587971b1c') { throw 'Repair parent v09 ZIP hash mismatch' }
$manifest = Get-Content -LiteralPath (Join-Path $PSScriptRoot 'manifest.json') -Raw -Encoding UTF8 | ConvertFrom-Json
foreach ($entry in $manifest.files) {
    if ($entry.path -notmatch '^[A-Za-z0-9_./-]+$' -or $entry.path -match '(^|/)\.\.(/|$)' -or $entry.path.StartsWith('/')) { throw 'Unsafe manifest path' }
    $file = Join-Path $PSScriptRoot $entry.path
    if ((Get-FileHash -LiteralPath $file -Algorithm SHA256).Hash -ne $entry.sha256) { throw "Package hash mismatch: $file" }
}
$bin = Join-Path $KiCadHome 'bin'
$cli = Join-Path $bin 'kicad-cli.exe'
if (-not $KiCadPython) { $KiCadPython = Join-Path $bin 'python.exe' }
foreach ($p in @($cli,$KiCadPython)) { if (-not (Test-Path -LiteralPath $p)) { throw "Missing KiCad dependency: $p" } }
$tag = [DateTime]::Now.ToString('yyyyMMdd_HHmmss_fff') + '_' + [Guid]::NewGuid().ToString('N')
$log = Join-Path $root ('logs\validation\PB8_04_V10_' + $tag)
$out = Join-Path $root ('hardware\kicad\drafts\pb8_04_v10_' + $tag)
foreach ($d in @($log,$out)) { if (Test-Path -LiteralPath $d) { throw "Destination exists: $d" }; New-Item -ItemType Directory -Path $d -Force | Out-Null }
$statusLines = New-Object 'System.Collections.Generic.List[string]'
function Write-Status([string]$Message) {
    $line = [DateTimeOffset]::Now.ToString('yyyy-MM-dd HH:mm:ss.fff zzz') + ' | ' + $Message
    $statusLines.Add($line)
    Write-Host $line
}
function Save-StatusLog {
    # Save a complete snapshot, never append to an existing log.
    $encoding = New-Object System.Text.UTF8Encoding($false)
    $lines = $statusLines.ToArray()
    $lastError = $null
    $savedPath = $null
    for ($attempt = 0; $attempt -lt 8; $attempt++) {
        $fileName = if ($attempt -eq 0) { 'run.log' } else { 'run_retry_' + [Guid]::NewGuid().ToString('N') + '.log' }
        $path = Join-Path $log $fileName
        $stream = $null
        try {
            $stream = [System.IO.File]::Open($path, [System.IO.FileMode]::CreateNew, [System.IO.FileAccess]::Write, [System.IO.FileShare]::Read)
            $bytes = $encoding.GetBytes(($lines -join [Environment]::NewLine) + [Environment]::NewLine)
            $stream.Write($bytes, 0, $bytes.Length)
            $stream.Flush()
            $stream.Dispose()
            $stream = $null
            $savedPath = $path
            break
        } catch {
            $lastError = $_
            Write-Warning ('Log save attempt ' + ($attempt + 1) + ' failed: ' + $_.Exception.Message)
        } finally {
            if ($null -ne $stream) {
                try { $stream.Dispose() } catch { Write-Warning ('Log stream close failed: ' + $_.Exception.Message) }
            }
        }
        if ($attempt -lt 7) { Start-Sleep -Milliseconds (200 * ($attempt + 1)) }
    }
    if ($null -eq $savedPath) { throw ('Status log save failed after 8 attempts: ' + $lastError.Exception.Message) }
    Write-Host "Status log saved: $savedPath"
}
function Invoke-Checked([string]$Exe,[string[]]$Arguments,[string]$Step) {
    $stdout = Join-Path $log ($Step + '.stdout.txt')
    $stderr = Join-Path $log ($Step + '.stderr.txt')
    Write-Status "START $Step"
    $quoted = @($Arguments | ForEach-Object { '"' + $_ + '"' })
    $proc = Start-Process -FilePath $Exe -ArgumentList $quoted -WorkingDirectory $out -RedirectStandardOutput $stdout -RedirectStandardError $stderr -Wait -PassThru -NoNewWindow
    Write-Status "$Step exit=$($proc.ExitCode)"
    if ($proc.ExitCode -ne 0) { throw "$Step failed; see $stdout and $stderr" }
    if ((Get-Item -LiteralPath $stdout).Length -gt 0) { Get-Content -LiteralPath $stdout -Encoding UTF8 | ForEach-Object { Write-Host $_ } }
}
$oldPath = $env:PATH
$runError = $null
try {
    $env:PATH = $bin + ';' + $oldPath
    Write-Status 'Package manifest and source archive SHA-256 PASS'
    Write-Status "Logs: $log"
    Write-Status "Output: $out"
    Invoke-Checked $cli @('version') 'kicad_version'
    $prior = Join-Path $root 'logs\validation\PB8_04_V09_20261130_003049_382_2b3f10b72ed34ebca5e575f5e7c69844\unfilled.kicad_pcb'
    $priorFilled = Join-Path $root 'hardware\kicad\drafts\pb8_04_v09_20261130_003049_382_2b3f10b72ed34ebca5e575f5e7c69844\pb6_usb5_review_v09.kicad_pcb'
    $provenance = Get-Content -LiteralPath (Join-Path $PSScriptRoot 'provenance.json') -Raw -Encoding UTF8 | ConvertFrom-Json
    if ((Get-FileHash -LiteralPath $prior -Algorithm SHA256).Hash -ne $provenance.baseline_pcb_sha256) { throw 'Baseline PCB hash mismatch' }
    if ((Get-FileHash -LiteralPath $priorFilled -Algorithm SHA256).Hash -ne $provenance.baseline_filled_pcb_sha256) { throw 'Baseline filled PCB hash mismatch' }
    Get-ChildItem -LiteralPath (Join-Path $PSScriptRoot 'draft') -Force | ForEach-Object {
        Copy-Item -LiteralPath $_.FullName -Destination $out -Recurse
    }
    foreach ($entry in $manifest.files) {
        if ($entry.path.StartsWith('draft/')) {
            $target = Join-Path $out ($entry.path.Substring(6))
            if ((Get-FileHash -LiteralPath $target -Algorithm SHA256).Hash -ne $entry.sha256) { throw "Draft copy mismatch: $target" }
        }
    }
    foreach ($name in @('provenance.json','board_additions.txt','routing_plan.json','routing_pairs.csv','routing_segments.csv','routing_delta.json')) { Copy-Item -LiteralPath (Join-Path $PSScriptRoot $name) -Destination $log }
    Write-Status 'Repair parent v09 unfilled/filled and candidate draft hashes PASS; 3V3 B.Cu south detour only (v08 approved)'
    $pcb = Join-Path $out 'pb6_usb5_review_v09.kicad_pcb'
    if (-not (Test-Path -LiteralPath $pcb -PathType Leaf)) { throw 'PCB file missing' }
    Invoke-Checked $KiCadPython @((Join-Path $PSScriptRoot 'verify_routing.py'),$prior,$pcb,(Join-Path $PSScriptRoot 'provenance.json'),(Join-Path $PSScriptRoot 'routing_delta.json'),(Join-Path $PSScriptRoot 'board_additions.txt')) 'verify_routing'
    $sch = Join-Path $out 'pb6_usb5_review_v09.kicad_sch'
    $erc = Join-Path $log 'erc.rpt'
    Invoke-Checked $cli @('sch','erc','--exit-code-violations','-o',$erc,$sch) 'erc'
    Invoke-Checked $KiCadPython @((Join-Path $out 'verify_erc.py'),$erc) 'verify_erc'
    $net = Join-Path $log 'netlist.xml'
    Invoke-Checked $cli @('sch','export','netlist','--format','kicadxml','-o',$net,$sch) 'source_netlist'
    Invoke-Checked $KiCadPython @((Join-Path $out 'verify_netlist.py'),$net) 'verify_source_netlist'
    Invoke-Checked $KiCadPython @((Join-Path $PSScriptRoot 'verify_footprint_assignment.py'),$net,(Join-Path $out 'PB1_PB2_PB3_PB4_PB5_BOM_DRAFT.csv')) 'verify_footprint_assignment'
    # No --exit-code-violations: an unrouted board is expected to have violations.
    # Save the unfilled input in the unique log directory; refill only the new draft.
    $unfilled = Join-Path $log 'unfilled.kicad_pcb'
    Copy-Item -LiteralPath $pcb -Destination $unfilled
    Invoke-Checked $cli @('pcb','drc','--refill-zones','--save-board','-o',(Join-Path $log 'drc.rpt'),$pcb) 'drc_report'
    Invoke-Checked $KiCadPython @((Join-Path $PSScriptRoot 'verify_filled.py'),$unfilled,$pcb,(Join-Path $log 'zone_summary.json')) 'verify_filled'
    Invoke-Checked $KiCadPython @((Join-Path $PSScriptRoot 'verify_drc.py'),(Join-Path $log 'drc.rpt'),(Join-Path $log 'drc_summary.json')) 'verify_drc'
    Write-Status 'GND CONTINUITY REPAIR GATE PASS; D302, BOOT, length balance, return path and qualification pending. Fabrication/power-up HOLD.' 
 } catch {
    $runError = $_
    Write-Status ('FAIL: ' + $runError.Exception.Message)
} finally { $env:PATH = $oldPath }
$logError = $null
try { Save-StatusLog } catch {
    $logError = $_
    Write-Warning ('Logging failed: ' + $logError.Exception.Message)
}
if ($null -ne $runError) { throw $runError }
if ($null -ne $logError) { throw ('USB partial routing checks passed; log persistence FAIL. ' + $logError.Exception.Message) }
