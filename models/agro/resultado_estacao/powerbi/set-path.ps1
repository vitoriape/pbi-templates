<#
.SYNOPSIS
Points the ProjectFolder parameter of Resultado da Estação de Monta at this project folder.

.DESCRIPTION
Run once after cloning or moving the repository. It writes the project folder (the parent of this powerbi
folder) into the ProjectFolder parameter of the semantic model and of connection.pq, so Power BI finds
data\resultado_estacao.sqlite.
#>
$ErrorActionPreference = 'Stop'
$folder = Split-Path -Parent $PSScriptRoot
$files = @(
    (Join-Path $PSScriptRoot 'resultado_estacao.SemanticModel\definition\expressions.tmdl'),
    (Join-Path $PSScriptRoot 'connection.pq')
)
foreach ($file in $files) {
    $text = [IO.File]::ReadAllText($file)
    $updated = [regex]::Replace($text, '(ProjectFolder = ")[^"]*(")', { param($m) $m.Groups[1].Value + $folder + $m.Groups[2].Value })
    [IO.File]::WriteAllText($file, $updated, (New-Object Text.UTF8Encoding($false)))
}
Write-Output "ProjectFolder = $folder"
Write-Output 'Open resultado_estacao.pbip in Power BI Desktop and refresh.'
