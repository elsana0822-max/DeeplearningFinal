param(
  [Parameter(Mandatory=$true)][string]$Docx,
  [string]$Pdf
)
$ErrorActionPreference = 'Stop'
$word = $null
$doc = $null
try {
  $path = (Resolve-Path -LiteralPath $Docx).Path
  $pdfPath = $null
  if (-not [string]::IsNullOrWhiteSpace($Pdf)) {
    $pdfPath = [System.IO.Path]::GetFullPath($Pdf)
    if (Test-Path -LiteralPath $pdfPath) { throw 'PDF output already exists.' }
  }
  $before = (Get-FileHash -LiteralPath $path -Algorithm SHA256).Hash.ToLowerInvariant()
  $word = New-Object -ComObject Word.Application
  $word.Visible = $false
  $word.DisplayAlerts = 0
  $word.AutomationSecurity = 3
  $doc = $word.Documents.Open($path, $false, $true)
  $doc.Repaginate()
  $pages = [int]$doc.ComputeStatistics(2)
  $version = [string]$word.Version
  $pdfError = $null
  if ($pdfPath) {
    try { $doc.ExportAsFixedFormat($pdfPath, 17) }
    catch { $pdfError = $_.Exception.GetType().Name + ': ' + $_.Exception.Message }
  }
  $after = (Get-FileHash -LiteralPath $path -Algorithm SHA256).Hash.ToLowerInvariant()
  if ($before -ne $after -or $pages -lt 1) { throw 'DOCX changed or Word page count invalid.' }
  [ordered]@{
    renderer='Microsoft Word'; version=$version; pages=$pages
    docx_sha256=$after; pdf_exported=($pdfPath -and -not $pdfError -and (Test-Path -LiteralPath $pdfPath))
    pdf_error=$pdfError
  } | ConvertTo-Json -Compress
} catch {
  [Console]::Error.WriteLine("Word page gate error: $($_.Exception.GetType().Name): $($_.Exception.Message)")
  exit 2
} finally {
  if ($null -ne $doc) { try { $doc.Close(0) } catch {} }
  if ($null -ne $word) { try { $word.Quit(0) } catch {} }
  if ($null -ne $doc) { [void][System.Runtime.InteropServices.Marshal]::FinalReleaseComObject($doc) }
  if ($null -ne $word) { [void][System.Runtime.InteropServices.Marshal]::FinalReleaseComObject($word) }
}
