<#
.SYNOPSIS
Points the ProjectFolder parameter of every project at this clone of the repository.

.DESCRIPTION
Projects ship with ProjectFolder = C:\pbi-templates\<core>\<project>. This script replaces that root with the
folder that contains this repository, in each semantic model (expressions.tmdl) and connection.pq.
The change is local to your machine: don't commit it (git restore . brings the defaults back).
#>
param([string]$Root = (Resolve-Path -LiteralPath (Join-Path $PSScriptRoot '..')).Path)

$ErrorActionPreference = 'Stop'
$default = 'C:\pbi-templates'
$Root = $Root.TrimEnd('\')
$files = Get-ChildItem -LiteralPath $Root -Recurse -File -Include 'expressions.tmdl', 'connection.pq' |
    Where-Object { $_.FullName -notmatch '\\tools\\' }
foreach ($file in $files) {
    $text = [IO.File]::ReadAllText($file.FullName)
    $updated = $text.Replace('"' + $default + '\', '"' + $Root + '\')
    if ($updated -ne $text) {
        [IO.File]::WriteAllText($file.FullName, $updated, (New-Object Text.UTF8Encoding($false)))
        Write-Output "updated $($file.FullName.Substring($Root.Length + 1))"
    }
}
Write-Output "ProjectFolder now points to $Root\<core>\<project>."
