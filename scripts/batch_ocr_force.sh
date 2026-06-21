#!/usr/bin/env bash
set -u

INPUT_DIR="resources/books_scan_pdf"
OCR_PDF_DIR="resources/books_ocr_pdf"
OCR_TEXT_DIR="resources/books_ocr_text"
LOG_DIR="resources/logs"

JOBS="${JOBS:-4}"

mkdir -p "$OCR_PDF_DIR" "$OCR_TEXT_DIR" "$LOG_DIR"

echo "===== Batch force OCR started at $(date) =====" | tee -a "$LOG_DIR/batch_ocr_force.log"
echo "JOBS=$JOBS" | tee -a "$LOG_DIR/batch_ocr_force.log"

find "$INPUT_DIR" -maxdepth 1 -type f -iname "*.pdf" -print0 | while IFS= read -r -d '' pdf; do
  filename="$(basename "$pdf")"
  name="${filename%.*}"

  out_pdf="$OCR_PDF_DIR/${name}_ocr.pdf"
  out_txt="$OCR_TEXT_DIR/${name}_ocr_raw.txt"
  log_file="$LOG_DIR/${name}_ocr.log"

  echo ""
  echo "----------------------------------------" | tee -a "$LOG_DIR/batch_ocr_force.log"
  echo "Processing: $filename" | tee -a "$LOG_DIR/batch_ocr_force.log"
  echo "Output PDF: $out_pdf" | tee -a "$LOG_DIR/batch_ocr_force.log"
  echo "Output TXT: $out_txt" | tee -a "$LOG_DIR/batch_ocr_force.log"

  if [[ -f "$out_pdf" && -f "$out_txt" ]]; then
    echo "Skipped: outputs already exist. Delete them if you want to rerun." | tee -a "$LOG_DIR/batch_ocr_force.log"
    continue
  fi

  ocrmypdf \
    -l chi_sim+chi_tra \
    --rotate-pages \
    --deskew \
    --clean \
    --force-ocr \
    --jobs "$JOBS" \
    --sidecar "$out_txt" \
    "$pdf" \
    "$out_pdf" \
    > "$log_file" 2>&1

  status=$?

  if [[ $status -eq 0 ]]; then
    echo "Success: $filename" | tee -a "$LOG_DIR/batch_ocr_force.log"
  else
    echo "Failed: $filename. See log: $log_file" | tee -a "$LOG_DIR/batch_ocr_force.log"
  fi
done

echo "===== Batch force OCR finished at $(date) =====" | tee -a "$LOG_DIR/batch_ocr_force.log"
