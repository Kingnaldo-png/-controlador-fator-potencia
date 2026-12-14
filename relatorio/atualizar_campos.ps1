# Abre o relatório no Word, atualiza SEQ/TOC/índices e salva .docx final + PDF de conferência
param(
    [string]$Entrada = "$PSScriptRoot\Relatorio_Executivo_CAFP.docx",
    [string]$Pdf = "$PSScriptRoot\_relatorio.pdf"
)

$word = New-Object -ComObject Word.Application
$word.Visible = $false
$word.DisplayAlerts = 0
try {
    $doc = $word.Documents.Open($Entrada)
    $doc.Fields.Update() | Out-Null
    foreach ($s in $doc.StoryRanges) { $s.Fields.Update() | Out-Null }
    foreach ($t in $doc.TablesOfFigures) { $t.Update() | Out-Null }
    foreach ($t in $doc.TablesOfContents) { $t.Update() | Out-Null }
    $doc.Fields.Update() | Out-Null
    foreach ($t in $doc.TablesOfContents) { $t.Update() | Out-Null }
    # estilos de índice herdam o recuo de primeira linha do corpo do texto
    foreach ($id in @(-36, -20, -21, -22, -23)) {
        $st = $doc.Styles.Item($id)
        $st.ParagraphFormat.FirstLineIndent = 0
        $st.ParagraphFormat.Alignment = 0
    }
    foreach ($t in $doc.TablesOfFigures) {
        $t.Range.Font.Italic = $false
        $t.Range.Font.Color = -16777216
    }
    Write-Output ("TOCs: " + $doc.TablesOfContents.Count + "  TabelasDeFiguras: " + $doc.TablesOfFigures.Count)
    Write-Output ("Paginas: " + $doc.ComputeStatistics(2))
    $doc.Save()
    $doc.ExportAsFixedFormat($Pdf, 17)
    try { $doc.Close() } catch { }
}
finally {
    try { $word.Quit() } catch { }
}
