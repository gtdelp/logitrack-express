# Abre la memoria en Word, actualiza el índice paginado y exporta a PDF.
# Uso: powershell -NoProfile -File scripts/memoria/exportar_pdf.ps1
$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent (Split-Path -Parent $PSScriptRoot)
$docx = Join-Path $root 'memoria\DI_P1_TorresGuillermo.docx'
$pdf = Join-Path $root 'memoria\DI_P1_TorresGuillermo.pdf'
function Write-Step($m) { "[{0:HH:mm:ss}] {1}" -f (Get-Date), $m }

$word = New-Object -ComObject Word.Application
$word.Visible = $false
$word.DisplayAlerts = 0
$word.Options.CheckSpellingAsYouType = $false
$word.Options.CheckGrammarAsYouType = $false
Write-Step "Word $($word.Version) iniciado (PID desconocido)"
try {
  $doc = $word.Documents.Open($docx, $false, $false, $false)
  $doc.ShowSpellingErrors = $false
  $doc.ShowGrammaticalErrors = $false
  Write-Step 'documento abierto'
  foreach ($toc in $doc.TablesOfContents) { $toc.Update() }
  Write-Step 'índice actualizado'
  $doc.Save()
  Write-Step 'guardado'
  $doc.ExportAsFixedFormat($pdf, 17, $false, 0, 0, 1, 1, 0, $true, $true, 1)
  Write-Step "PDF exportado: $pdf"
  $doc.Close($false)
} finally {
  $word.Quit()
  [System.Runtime.Interopservices.Marshal]::ReleaseComObject($word) | Out-Null
}
