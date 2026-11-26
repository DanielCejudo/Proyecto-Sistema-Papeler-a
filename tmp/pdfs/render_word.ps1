$ErrorActionPreference = 'Stop'
$reportPath = [System.IO.Path]::GetFullPath((Join-Path $PSScriptRoot '../../output/word/Reporte_sistema_papeleria.docx'))
$renderPath = Join-Path $PSScriptRoot 'word_render'
New-Item -ItemType Directory -Force -Path $renderPath | Out-Null
$wordApp = $null
$reportDocument = $null
try {
    $wordApp = New-Object -ComObject Word.Application
    $wordApp.Visible = $false
    $wordApp.DisplayAlerts = 0
    $reportDocument = $wordApp.Documents.Open($reportPath)
    $reportDocument.Fields.Update() | Out-Null
    $reportDocument.Repaginate()
    Write-Output ('Pages ' + $reportDocument.ComputeStatistics(2))
    Write-Output 'Exporting PDF'
    $reportDocument.ExportAsFixedFormat((Join-Path $renderPath 'qa.pdf'),17)
} finally {
    if ($null -ne $reportDocument) { $reportDocument.Close(0) }
    if ($null -ne $wordApp) { $wordApp.Quit() }
}
