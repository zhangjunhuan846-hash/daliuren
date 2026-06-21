Set-StrictMode -Version Latest

$ScriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$RootDir = Split-Path -Parent $ScriptDir

$InputDir = Join-Path $RootDir "resources/books_scan_pdf"
$OcrPdfDir = Join-Path $RootDir "resources/books_ocr_pdf"
$OcrTextDir = Join-Path $RootDir "resources/books_ocr_text"
$LogDir = Join-Path $RootDir "resources/logs"
$Jobs = if ($env:JOBS) { $env:JOBS } else { "4" }

$extraPaths = @(
    "$env:APPDATA\Python\Python314\Scripts",
    "$env:LOCALAPPDATA\Python\bin",
    "$env:ProgramFiles\Tesseract-OCR",
    "$env:ProgramFiles\qpdf 12.3.2\bin",
    "$env:LOCALAPPDATA\Programs\Ghostscript\bin"
) | Where-Object { Test-Path $_ }

$env:Path = (($extraPaths + ($env:Path -split ";")) | Where-Object { $_ -and $_.Trim() } | Select-Object -Unique) -join ";"

New-Item -ItemType Directory -Force -Path $OcrPdfDir, $OcrTextDir, $LogDir | Out-Null

$BatchLog = Join-Path $LogDir "batch_ocr_force.log"
$UseClean = [bool](Get-Command unpaper -ErrorAction SilentlyContinue)

function Write-BatchLog {
    param([string]$Message)

    $Message | Tee-Object -FilePath $BatchLog -Append
}

function Invoke-Ocr {
    param(
        [string[]]$Arguments,
        [string]$LogFile
    )

    $ocr = (Get-Command ocrmypdf).Source
    $psi = New-Object System.Diagnostics.ProcessStartInfo
    $psi.FileName = $ocr
    $psi.Arguments = ($Arguments -join " ")
    $psi.WorkingDirectory = $RootDir
    $psi.UseShellExecute = $false
    $psi.RedirectStandardOutput = $true
    $psi.RedirectStandardError = $true
    $psi.CreateNoWindow = $true

    $process = [System.Diagnostics.Process]::Start($psi)
    $stdoutTask = $process.StandardOutput.ReadToEndAsync()
    $stderrTask = $process.StandardError.ReadToEndAsync()
    $process.WaitForExit()

    $combined = @($stdoutTask.Result, $stderrTask.Result) -join ""
    [System.IO.File]::WriteAllText($LogFile, $combined, [System.Text.Encoding]::UTF8)

    return $process.ExitCode
}

Write-BatchLog "===== Batch force OCR started at $(Get-Date) ====="
Write-BatchLog "JOBS=$Jobs"
if (-not $UseClean) {
    Write-BatchLog "Notice: unpaper was not found; running without --clean."
}

Get-ChildItem -LiteralPath $InputDir -File -Filter "*.pdf" | ForEach-Object {
    $pdf = $_
    $name = [System.IO.Path]::GetFileNameWithoutExtension($pdf.Name)

    $outPdf = Join-Path $OcrPdfDir "${name}_ocr.pdf"
    $outTxt = Join-Path $OcrTextDir "${name}_ocr_raw.txt"
    $logFile = Join-Path $LogDir "${name}_ocr.log"

    Write-Host ""
    Write-BatchLog "----------------------------------------"
    Write-BatchLog "Processing: $($pdf.Name)"
    Write-BatchLog "Output PDF: $outPdf"
    Write-BatchLog "Output TXT: $outTxt"

    if ((Test-Path -LiteralPath $outPdf) -and (Test-Path -LiteralPath $outTxt)) {
        Write-BatchLog "Skipped: outputs already exist. Delete them if you want to rerun."
        return
    }

    $ocrArgs = @(
        "-l", "chi_sim+chi_tra",
        "--rotate-pages",
        "--deskew"
    )

    if ($UseClean) {
        $ocrArgs += "--clean"
    }

    $ocrArgs += @(
        "--force-ocr",
        "--jobs", $Jobs,
        "--sidecar", "`"$outTxt`"",
        "`"$($pdf.FullName)`"",
        "`"$outPdf`""
    )

    $status = Invoke-Ocr -Arguments $ocrArgs -LogFile $logFile

    if ($status -eq 0) {
        Write-BatchLog "Success: $($pdf.Name)"
    } else {
        Write-BatchLog "Failed: $($pdf.Name). See log: $logFile"
    }
}

Write-BatchLog "===== Batch force OCR finished at $(Get-Date) ====="
