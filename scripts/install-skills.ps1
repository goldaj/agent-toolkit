param([string]$Destination = (Join-Path $HOME ".agents/skills"))
$ErrorActionPreference = "Stop"
$source = Join-Path (Split-Path $PSScriptRoot -Parent) "skills"
foreach ($skill in Get-ChildItem -LiteralPath $source -Directory) {
    $target = Join-Path $Destination $skill.Name
    if (Test-Path -LiteralPath $target) {
        Write-Warning "Existing skill preserved: $target"
        continue
    }
    New-Item -ItemType Directory -Path $Destination -Force | Out-Null
    Copy-Item -LiteralPath $skill.FullName -Destination $target -Recurse
    Write-Output "Installed: $($skill.Name)"
}
