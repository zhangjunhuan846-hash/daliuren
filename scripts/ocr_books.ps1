Set-StrictMode -Version Latest

$ScriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$RootDir = Split-Path -Parent $ScriptDir

$InputDir = Join-Path $RootDir "resources/books_scan_pdf"
$OcrPdfDir = Join-Path $RootDir "resources/books_ocr_pdf"
$OcrTextDir = Join-Path $RootDir "resources/books_ocr_text"
$LogDir = Join-Path $RootDir "resources/logs"

$extraPaths = @(
    "$env:APPDATA\Python\Python314\Scripts",
    "$env:ProgramFiles\Tesseract-OCR",
    "$env:ProgramFiles\qpdf 12.3.2\bin",
    "$env:LOCALAPPDATA\Programs\Ghostscript\bin"
) | Where-Object { Test-Path $_ }

$env:Path = (($extraPaths + ($env:Path -split ";")) | Where-Object { $_ -and $_.Trim() } | Select-Object -Unique) -join ";"

New-Item -ItemType Directory -Force -Path $OcrPdfDir, $OcrTextDir, $LogDir | Out-Null

$BatchLog = Join-Path $LogDir "ocr_batch.log"
$UseClean = [bool](Get-Command unpaper -ErrorAction SilentlyContinue)

function Write-BatchLog {
    param([string]$Message)

    $Message | Tee-Object -FilePath $BatchLog -Append
}

Write-BatchLog "===== Batch OCR started at $(Get-Date) ====="

if (-not $UseClean) {
    Write-BatchLog "Notice: unpaper was not found; running without --clean."
}

Get-ChildItem -LiteralPath $InputDir -File -Filter "*.pdf" | ForEach-Object {
    $pdf = $_
    $name = [System.IO.Path]::GetFileNameWithoutExtension($pdf.Name)

    $outPdf = Join-Path $OcrPdfDir "${name}_ocr.pdf"
    $outTxt = Join-Path $OcrTextDir "${name}_ocr.txt"
    $logFile = Join-Path $LogDir "${name}_ocr.log"

    Write-Host ""
    Write-BatchLog "----------------------------------------"
    Write-BatchLog "Processing: $($pdf.Name)"
    Write-BatchLog "Output PDF: $outPdf"
    Write-BatchLog "Output TXT: $outTxt"

    if ((Test-Path -LiteralPath $outPdf) -and (Test-Path -LiteralPath $outTxt)) {
        Write-BatchLog "Skipped: OCR output already exists."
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
        "--skip-text",
        "--sidecar", "$outTxt",
        "$($pdf.FullName)",
        "$outPdf"
    )

    & ocrmypdf @ocrArgs *> "$logFile"

    $status = $LASTEXITCODE

    if ($status -eq 0) {
        Write-BatchLog "Success: $($pdf.Name)"
    } else {
        Write-BatchLog "Failed: $($pdf.Name). See log: $logFile"
    }
}

Write-BatchLog "===== Batch OCR finished at $(Get-Date) ====="
