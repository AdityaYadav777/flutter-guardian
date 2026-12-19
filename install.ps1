# Flutter Guardian installer for Windows.
# One-liner:
#   irm https://raw.githubusercontent.com/AdityaYadav777/flutter-guardian/main/install.ps1 | iex

$ErrorActionPreference = "Stop"
$Repo = "AdityaYadav777/flutter-guardian"
$ZipUrl = "https://github.com/$Repo/archive/refs/heads/main.zip"

function Get-Python {
    foreach ($name in @("python", "py", "python3")) {
        $cmd = Get-Command $name -ErrorAction SilentlyContinue
        if ($cmd) { return $name }
    }
    return $null
}

$python = Get-Python
$localInstaller = Join-Path $PSScriptRoot "install.py"
if ($python -and $PSScriptRoot -and (Test-Path $localInstaller)) {
    & $python $localInstaller @args
    exit $LASTEXITCODE
}

$temp = Join-Path $env:TEMP "flutter-guardian-install"
if (Test-Path $temp) { Remove-Item -Recurse -Force $temp }
New-Item -ItemType Directory -Path $temp | Out-Null
$zip = Join-Path $temp "skill.zip"
Write-Host "Downloading $ZipUrl"
Invoke-WebRequest -Uri $ZipUrl -OutFile $zip
Expand-Archive -Path $zip -DestinationPath $temp -Force
$extracted = Get-ChildItem $temp -Directory | Where-Object { $_.Name -like "flutter-guardian-*" } | Select-Object -First 1
if (-not $extracted) { throw "Downloaded archive did not contain flutter-guardian." }

$installer = Join-Path $extracted.FullName "install.py"
if ($python -and (Test-Path $installer)) {
    & $python $installer --source (Join-Path $extracted.FullName "skills\flutter-guardian") @args
    exit $LASTEXITCODE
}

$skillSource = Join-Path $extracted.FullName "skills\flutter-guardian"
$destinations = @(
    "$env:USERPROFILE\.agents\skills",
    "$env:USERPROFILE\.cursor\skills",
    "$env:USERPROFILE\.claude\skills",
    "$env:USERPROFILE\.codex\skills",
    "$env:USERPROFILE\.copilot\skills",
    "$env:USERPROFILE\.gemini\skills",
    "$env:USERPROFILE\.continue\skills",
    "$env:USERPROFILE\.windsurf\skills",
    "$env:USERPROFILE\.codeium\windsurf\skills",
    "$env:USERPROFILE\.trae\skills",
    "$env:USERPROFILE\.opencode\skills"
)

Write-Host "Python was not found. Copying the skill with PowerShell."
foreach ($root in $destinations) {
    New-Item -ItemType Directory -Force -Path $root | Out-Null
    $dest = Join-Path $root "flutter-guardian"
    if (Test-Path $dest) { Remove-Item -Recurse -Force $dest }
    Copy-Item -Recurse -Force $skillSource $dest
    Write-Host "Installed $dest"
}

Write-Host "Restart the IDE, then ask it to audit a Flutter project or run /audit-all."
