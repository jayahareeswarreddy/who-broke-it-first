# Install the who-broke-it-first skill for every coding agent found in your home folder.
#
#   .\install.ps1                  # Claude Code, Codex, Cursor, OpenClaw (whichever exist)
#   .\install.ps1 -DryRun          # show what would happen
#   .\install.ps1 -Target C:\dir   # install into C:\dir\who-broke-it-first instead
#
# Skill folders: Claude Code ~/.claude/skills, Codex ~/.agents/skills,
# OpenClaw ~/.openclaw/skills (https://docs.openclaw.ai/tools/skills; it also reads ~/.agents/skills)
param(
    [switch]$DryRun,
    [string[]]$Target = @(),
    [string]$HomeDir = $HOME
)
$ErrorActionPreference = 'Stop'
$Name = 'who-broke-it-first'
$Src = Join-Path (Join-Path $PSScriptRoot 'skills') $Name

if (-not (Test-Path (Join-Path $Src 'SKILL.md'))) {
    Write-Error "cannot find $Src\SKILL.md - run this from a clone of the repo"
    exit 1
}

$targets = @($Target)
if ($targets.Count -eq 0) {
    if (Test-Path (Join-Path $HomeDir '.claude')) { $targets += (Join-Path $HomeDir '.claude\skills') }
    if ((Test-Path (Join-Path $HomeDir '.codex')) -or (Test-Path (Join-Path $HomeDir '.agents'))) {
        $targets += (Join-Path $HomeDir '.agents\skills')
    }
    if (Test-Path (Join-Path $HomeDir '.cursor')) { $targets += (Join-Path $HomeDir '.cursor\skills') }
    if (Test-Path (Join-Path $HomeDir '.openclaw')) { $targets += (Join-Path $HomeDir '.openclaw\skills') }
    if ($targets.Count -eq 0) { $targets += (Join-Path $HomeDir '.agents\skills') }
}

foreach ($t in $targets) {
    $dest = Join-Path $t $Name
    if ($DryRun) { Write-Output "would install: $dest"; continue }
    foreach ($file in 'SKILL.md','agents/openai.yaml','scripts/trace.py') {
        $path = Join-Path $dest $file
        New-Item -ItemType Directory -Force -Path (Split-Path $path) | Out-Null
        Copy-Item -LiteralPath (Join-Path $Src $file) -Destination $path -Force
    }
    Write-Output "installed: $dest"
}
if (-not $DryRun) { Write-Output 'Done. Start a new agent session to pick up the skill.' }
exit 0
