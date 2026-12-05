param(
    [string]$Pptx,
    [string]$OutDir
)
$ErrorActionPreference = "Stop"
if (Test-Path $OutDir) { Remove-Item $OutDir -Recurse -Force }
New-Item -ItemType Directory -Path $OutDir -Force | Out-Null

$ppt = New-Object -ComObject PowerPoint.Application
try {
    $pres = $ppt.Presentations.Open($Pptx, $true, $false, $false)
    $pres.Export($OutDir, "PNG", 1600, 900)
    $pres.Close()
    Write-Output "exported $((Get-ChildItem $OutDir -Filter *.PNG).Count) slides"
} finally {
    $ppt.Quit()
    [System.Runtime.InteropServices.Marshal]::ReleaseComObject($ppt) | Out-Null
}
