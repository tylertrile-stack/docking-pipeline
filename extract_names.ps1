# Pull compound names out of a ChemDraw XML export.
#
# In ChemDraw: select all structures, Structure > Convert Structure to Name,
# then Save As CDXML. A CDXML file is already XML, so it can be read directly.
# A binary .cdx file cannot -- renaming it will not work.
#
# Usage:
#   .\extract_names.ps1 drawing.cdxml compound_text.txt

param(
    [Parameter(Mandatory = $true)][string]$InputFile,
    [string]$OutputFile = "compound_text.txt",
    [int]$MinLength = 20
)

[xml]$doc = Get-Content $InputFile

# ChemDraw stores a text block as <t> holding several <s> runs. Joining the
# runs reassembles one name; the runs exist because of styling, not meaning.
$doc.SelectNodes("//t") | ForEach-Object {
    ($_.SelectNodes(".//s") | ForEach-Object { $_.'#text' }) -join ""
} | Where-Object {
    # crude filter: anything shorter than MinLength is usually a label or a
    # figure caption rather than a systematic name. Check the output; short
    # names are dropped and long annotations are kept.
    $_ -and $_.Trim().Length -gt $MinLength
} | Set-Content $OutputFile

Write-Host "written: $OutputFile"
