<#
.SYNOPSIS
    Syncs skills/ into .agents/skills/ and checks for any drift.

.DESCRIPTION
    Mirrors every skill folder from skills/ to .agents/skills/ so opening this
    repository directly auto-loads all skills in Antigravity and compatible agents.
    Adjusts relative banner paths in mirrored README.md files from
    ../../assets/banners/ to ../../../assets/banners/ so images render cleanly
    on GitHub in both locations.

.PARAMETER CheckOnly
    Reports drift without modifying any files (exits non-zero if out of sync).
#>

param(
    [switch]$CheckOnly
)

$repoRoot = Split-Path -Parent $PSScriptRoot
$srcRoot  = Join-Path $repoRoot "skills"
$dstRoot  = Join-Path $repoRoot ".agents\skills"

if (-not (Test-Path $srcRoot)) {
    Write-Error "Source directory not found: $srcRoot"
    exit 1
}

if (-not $CheckOnly) {
    if (Test-Path $dstRoot) {
        Remove-Item -Recurse -Force $dstRoot
    }
    New-Item -ItemType Directory -Force -Path $dstRoot | Out-Null

    Get-ChildItem -Path $srcRoot -Directory | ForEach-Object {
        $skillName = $_.Name
        $dstSkill  = Join-Path $dstRoot $skillName
        Copy-Item -Recurse -Force -Path $_.FullName -Destination $dstSkill

        $mirroredReadme = Join-Path $dstSkill "README.md"
        if (Test-Path $mirroredReadme) {
            $content = [System.IO.File]::ReadAllText($mirroredReadme, [System.Text.UTF8Encoding]::new($false))
            $updated = $content -replace '\.\./\.\./assets/banners/', '../../../assets/banners/'
            [System.IO.File]::WriteAllText($mirroredReadme, $updated, [System.Text.UTF8Encoding]::new($false))
        }
    }
    Write-Host "[OK] Synced skills/ -> .agents/skills/" -ForegroundColor Green
    exit 0
}

# CheckOnly mode
$drift = 0
$srcFiles = Get-ChildItem -Path $srcRoot -Recurse -File | ForEach-Object { $_.FullName.Substring($srcRoot.Length + 1) } | Sort-Object
$dstFiles = if (Test-Path $dstRoot) { Get-ChildItem -Path $dstRoot -Recurse -File | ForEach-Object { $_.FullName.Substring($dstRoot.Length + 1) } | Sort-Object } else { @() }

$extraOrMissing = Compare-Object $srcFiles $dstFiles
if ($extraOrMissing) {
    foreach ($item in $extraOrMissing) {
        Write-Host "[DRIFT] $($item.SideIndicator) $($item.InputObject)" -ForegroundColor Yellow
        $drift++
    }
}

foreach ($rel in $srcFiles) {
    $p1 = Join-Path $srcRoot $rel
    $p2 = Join-Path $dstRoot $rel
    if (-not (Test-Path $p2)) { continue }

    $c1 = [System.IO.File]::ReadAllText($p1, [System.Text.UTF8Encoding]::new($false)) -replace "`r`n", "`n"
    $c2 = [System.IO.File]::ReadAllText($p2, [System.Text.UTF8Encoding]::new($false)) -replace "`r`n", "`n"
    if ($rel -match '(^|\\|/)README\.md$') {
        $c1 = $c1 -replace '\.\./\.\./assets/banners/', '../../../assets/banners/'
    }
    if ($c1 -ne $c2) {
        Write-Host "[DIFF] $rel" -ForegroundColor Yellow
        $drift++
    }
}

if ($drift -gt 0) {
    Write-Host "[FAIL] $drift file(s) out of sync. Run .\scripts\sync-skills.ps1 to fix." -ForegroundColor Red
    exit 1
}

Write-Host "[OK] .agents/skills/ is completely in sync with skills/." -ForegroundColor Green
