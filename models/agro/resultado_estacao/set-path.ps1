<#
.SYNOPSIS
Points the ProjectFolder parameter of Resultado da Estação de Monta at this folder.

.DESCRIPTION
Run once after cloning or moving the repository. It writes the folder this script is in into the
ProjectFolder parameter of the semantic model and of connection.pq, so Power BI finds data\resultado_estacao.sqlite.
#>
$ErrorActionPreference = 'Stop'
$folder = $PSScriptRoot
$files = @(
    (Join-Path $folder 'resultado_estacao.SemanticModel\definition\expressions.tmdl'),
    (Join-Path $folder 'connection.pq')
)
foreach ($file in $files) {
    $text = [IO.File]::ReadAllText($file)
    $updated = [regex]::Replace($text, '(ProjectFolder = ")[^"]*(")', { param($m) $m.Groups[1].Value + $folder + $m.Groups[2].Value })
    [IO.File]::WriteAllText($file, $updated, (New-Object Text.UTF8Encoding($false)))
}
Write-Output "ProjectFolder = $folder"
Write-Output 'Open resultado_estacao.pbip in Power BI Desktop and refresh.'
