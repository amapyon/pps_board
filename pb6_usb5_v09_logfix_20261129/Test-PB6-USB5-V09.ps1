[CmdletBinding()]
param([string]$KiCadCli = 'C:\Program Files\KiCad\10.0\bin\kicad-cli.exe', [string]$Python = 'python.exe', [string]$ProjectRoot = 'C:\Dropbox\my\circuit\pps_board')
$ErrorActionPreference = 'Stop'
Set-StrictMode -Version Latest
$root = $PSScriptRoot
$draft = Join-Path $root 'hardware\kicad\drafts\pb6_usb5_v09'
$sch = Join-Path $draft 'pb6_usb5_review_v09.kicad_sch'
if (-not (Test-Path -LiteralPath $ProjectRoot -PathType Container)) { throw "Project root not found: $ProjectRoot" }
$logBase = Join-Path $ProjectRoot 'logs\validation'
$logDir = Join-Path $logBase ('PB6_V09_' + [DateTime]::Now.ToString('yyyyMMdd_HHmmss_fff') + '_' + [Guid]::NewGuid().ToString('N'))
if (Test-Path -LiteralPath $logDir) { throw 'Log directory already exists' }
New-Item -ItemType Directory -Path $logDir -Force | Out-Null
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
        $path = Join-Path $logDir $fileName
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
function Invoke-Checked([string]$Exe, [string[]]$Arguments, [string]$Step) {
    $stdout = Join-Path $logDir ($Step + '.stdout.txt')
    $stderr = Join-Path $logDir ($Step + '.stderr.txt')
    Write-Status "START $Step"
    $quoted = @($Arguments | ForEach-Object { '"' + $_ + '"' })
    $proc = Start-Process -FilePath $Exe -ArgumentList $quoted -WorkingDirectory $draft -RedirectStandardOutput $stdout -RedirectStandardError $stderr -Wait -PassThru -NoNewWindow
    Write-Status "$Step exit=$($proc.ExitCode)"
    if ($proc.ExitCode -ne 0) { throw "$Step failed; see $stdout and $stderr" }
}
$validationError = $null
try {
    $manifest = Get-Content -LiteralPath (Join-Path $root 'manifest.json') -Raw -Encoding UTF8 | ConvertFrom-Json
    foreach ($entry in $manifest.files) {
        if ($entry.path -notmatch '^[A-Za-z0-9_./-]+$' -or $entry.path -match '(^|/)\.\.(/|$)' -or $entry.path.StartsWith('/')) { throw 'Unsafe manifest path' }
        $path = Join-Path $root $entry.path
        if (-not (Test-Path -LiteralPath $path -PathType Leaf)) { throw "Missing $path" }
        if ((Get-FileHash -LiteralPath $path -Algorithm SHA256).Hash.ToLowerInvariant() -ne $entry.sha256) { throw "Hash mismatch: $path" }
    }
    Write-Status 'Manifest PASS'
    Write-Status "Logs: $logDir"
    if (-not (Test-Path -LiteralPath $KiCadCli -PathType Leaf)) { $KiCadCli = (Get-Command kicad-cli.exe -ErrorAction Stop).Source }
    $pythonExe = (Get-Command $Python -ErrorAction Stop).Source
    $footRoot = Join-Path (Split-Path (Split-Path $KiCadCli -Parent) -Parent) 'share\kicad\footprints'
    $bom = @(Import-Csv -LiteralPath (Join-Path $draft 'PB1_PB2_PB3_PB4_PB5_BOM_DRAFT.csv'))
    if ($bom.Count -ne 53 -or @($bom | Where-Object Mount -eq 'FIT candidate').Count -ne 37 -or @($bom | Where-Object Mount -eq 'DNP').Count -ne 16) { throw 'BOM count mismatch' }
    $fps = @($bom.Footprint_candidate | Sort-Object -Unique)
    if ($fps.Count -ne 17) { throw 'Footprint count mismatch' }
    foreach ($fp in $fps) {
        $parts = $fp.Split(':')
        if ($parts.Count -ne 2) { throw "Invalid footprint: $fp" }
        if ($parts[0] -eq 'PPSBoard') {
            $path = Join-Path $draft ('PPSBoard.pretty\' + $parts[1] + '.kicad_mod')
        } else {
            $path = Join-Path $footRoot ($parts[0] + '.pretty\' + $parts[1] + '.kicad_mod')
        }
        if (-not (Test-Path -LiteralPath $path -PathType Leaf)) { throw "Missing footprint: $path" }
    }
    Write-Status 'BOM and 17 footprint files PASS (existence only)'
    Invoke-Checked $KiCadCli @('version') 'kicad_version'
    $erc = Join-Path $logDir 'erc.rpt'
    Invoke-Checked $KiCadCli @('sch','erc','--exit-code-violations','-o',$erc,$sch) 'erc'
    Invoke-Checked $pythonExe @((Join-Path $draft 'verify_erc.py'),$erc) 'verify_erc'
    $net = Join-Path $logDir 'netlist.xml'
    Invoke-Checked $KiCadCli @('sch','export','netlist','--format','kicadxml','-o',$net,$sch) 'netlist'
    Invoke-Checked $pythonExe @((Join-Path $draft 'verify_netlist.py'),$net) 'verify_netlist'
    Write-Status 'PASS: manifest, footprint existence, raw ERC and netlist only. Fabrication/power-up HOLD.'
} catch {
    $validationError = $_
    Write-Status ('FAIL: ' + $validationError.Exception.Message)
}
$logError = $null
try { Save-StatusLog } catch {
    $logError = $_
    Write-Warning ('Logging failed: ' + $logError.Exception.Message)
}
if ($null -ne $validationError) { throw $validationError }
if ($null -ne $logError) { throw ('Schematic validation checks PASS; status log persistence FAIL. ' + $logError.Exception.Message) }

