param(
    [ValidateSet("Debug", "Release")]
    [string] $Configuration = "Release"
)

$ErrorActionPreference = "Stop"

$projectRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
$targetRoot = "C:\AviUtl2\data\Plugin\BatchPostProcess_Su"
$targetPath = Join-Path $targetRoot "batch_postprocess_Su.aux2"
$profile = $Configuration.ToLowerInvariant()
$sourcePath = Join-Path $projectRoot "target\$profile\batch_postprocess_su.dll"

$running = Get-Process -Name "aviutl2" -ErrorAction SilentlyContinue
if ($null -ne $running) {
    throw "AviUtl2 is running. Close it before deploying the plugin."
}

$manifestPath = Join-Path $projectRoot "Cargo.toml"
if ($Configuration -eq "Release") {
    cargo build --manifest-path $manifestPath --release
} else {
    cargo build --manifest-path $manifestPath
}

if (-not (Test-Path -LiteralPath $sourcePath -PathType Leaf)) {
    throw "Build output was not found: $sourcePath"
}

if (-not (Test-Path -LiteralPath $targetRoot -PathType Container)) {
    New-Item -ItemType Directory -Path $targetRoot | Out-Null
}

Copy-Item -LiteralPath $sourcePath -Destination $targetPath -Force
Write-Output "Deployed: $targetPath"
