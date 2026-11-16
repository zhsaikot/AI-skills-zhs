<#
.SYNOPSIS
    Installs AI Skills for Antigravity / Gemini CLI.

.DESCRIPTION
    Copies the skills from this repository to your global Antigravity config
    or to a specific workspace so you can use them immediately.

.PARAMETER Local
    Installs to the current working directory's .agents/skills folder.

.PARAMETER Target
    Installs to a custom target directory.

.EXAMPLE
    .\install.ps1
    Installs all skills globally to $HOME\.gemini\config\skills\

.EXAMPLE
    .\install.ps1 -Local
    Installs all skills to .agents\skills in current folder.

.EXAMPLE
    .\install.ps1 -Target "D:\projects\my-wp-site"
    Installs all skills to D:\projects\my-wp-site\.agents\skills
#>

param(
    [switch]$Local,
    [string]$Target
)

$scriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$sourceDir = Join-Path $scriptDir "skills"

if (-not (Test-Path $sourceDir)) {
    Write-Error "Source skills directory not found at $sourceDir"
    exit 1
}

if ($Target) {
    $destination = Join-Path $Target ".agents\skills"
    $scopeName = "Custom Project ($destination)"
} elseif ($Local) {
    $destination = Join-Path (Get-Location) ".agents\skills"
    $scopeName = "Current Workspace ($destination)"
} else {
    $homeDir = if ($env:USERPROFILE) { $env:USERPROFILE } else { [System.Environment]::GetFolderPath('UserProfile') }
    $destination = Join-Path $homeDir ".gemini\config\skills"
    $scopeName = "Global Config ($destination)"
}

Write-Host ""
Write-Host "========================================================" -ForegroundColor Cyan
Write-Host "    AI Skills Installer for Antigravity / Gemini CLI" -ForegroundColor Cyan
Write-Host "========================================================" -ForegroundColor Cyan
Write-Host "Target Scope : $scopeName" -ForegroundColor Yellow
Write-Host "Source Path  : $sourceDir" -ForegroundColor Gray
Write-Host ""

if (-not (Test-Path $destination)) {
    New-Item -ItemType Directory -Force -Path $destination | Out-Null
    Write-Host "[+] Created target directory: $destination" -ForegroundColor Green
}

$skills = Get-ChildItem -Path $sourceDir -Directory

foreach ($skill in $skills) {
    $destSkillPath = Join-Path $destination $skill.Name
    Write-Host " -> Installing skill: $($skill.Name)..." -NoNewline
    Copy-Item -Recurse -Force -Path $skill.FullName -Destination $destSkillPath
    Write-Host " [OK]" -ForegroundColor Green
}

Write-Host ""
Write-Host "========================================================" -ForegroundColor Cyan
Write-Host " [V] All skills installed successfully!" -ForegroundColor Green
Write-Host "========================================================" -ForegroundColor Cyan
Write-Host "You can now use these skills directly in Antigravity or Gemini CLI." -ForegroundColor White
Write-Host ""
