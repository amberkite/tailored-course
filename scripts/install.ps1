# install.ps1 - install the skills of this repository into an agent's skills folder (Windows).
#
# Same targets as install.sh (docs/agents.md). Copies by default: a symbolic link on Windows
# needs Developer Mode or an elevated shell; pass -Link to try one anyway.
# No network. Not tested by the maintainers on Windows yet: report problems in an issue.
#
# Usage:
#   powershell -ExecutionPolicy Bypass -File scripts\install.ps1 -Agent codex [-Scope user|project]
#       [-ProjectDir DIR] [-Skill name1,name2] [-Link] [-Force] [-AgentsMd] [-DryRun]

param(
    [Parameter(Mandatory = $true)]
    [ValidateSet('claude', 'opencode', 'codex', 'gemini', 'cursor', 'copilot', 'generic')]
    [string]$Agent,
    [ValidateSet('user', 'project')]
    [string]$Scope = 'user',
    [string]$ProjectDir = (Get-Location).Path,
    [string[]]$Skill = @(),
    [switch]$Link,
    [switch]$Force,
    [switch]$AgentsMd,
    [switch]$DryRun
)

$ErrorActionPreference = 'Stop'
$UserHome = [Environment]::GetFolderPath('UserProfile')

$Targets = @{
    'claude:user'      = Join-Path $UserHome '.claude\skills'
    'claude:project'   = Join-Path $ProjectDir '.claude\skills'
    'opencode:user'    = Join-Path $UserHome '.config\opencode\skills'
    'opencode:project' = Join-Path $ProjectDir '.opencode\skills'
    'codex:user'       = Join-Path $UserHome '.agents\skills'
    'codex:project'    = Join-Path $ProjectDir '.agents\skills'
    'gemini:user'      = Join-Path $UserHome '.gemini\skills'
    'gemini:project'   = Join-Path $ProjectDir '.gemini\skills'
    'cursor:user'      = Join-Path $UserHome '.cursor\skills'
    'cursor:project'   = Join-Path $ProjectDir '.cursor\skills'
    'copilot:user'     = Join-Path $UserHome '.copilot\skills'
    'copilot:project'  = Join-Path $ProjectDir '.github\skills'
    'generic:user'     = Join-Path $UserHome '.agents\skills'
    'generic:project'  = Join-Path $ProjectDir '.agents\skills'
}

$Root = (Resolve-Path (Join-Path $PSScriptRoot '..')).Path
$Target = $Targets["${Agent}:${Scope}"]

if ($Skill.Count -eq 0) {
    $Skill = Get-ChildItem -Directory (Join-Path $Root 'skills') |
        Where-Object { Test-Path (Join-Path $_.FullName 'SKILL.md') } |
        ForEach-Object { $_.Name }
}

$Mode = if ($Link) { 'link' } else { 'copy' }
Write-Output "agent: $Agent, scope: $Scope, mode: $Mode"
Write-Output "target: $Target"

if ($DryRun) { Write-Output "would create: $Target" }
else { New-Item -ItemType Directory -Force -Path $Target | Out-Null }

foreach ($s in $Skill) {
    $src = Join-Path $Root "skills\$s"
    if (-not (Test-Path (Join-Path $src 'SKILL.md'))) { throw "no such skill: $s" }
    $dest = Join-Path $Target $s
    if (Test-Path $dest) {
        if (-not $Force) { Write-Output "skipped (exists, use -Force to replace): $dest"; continue }
        $item = Get-Item $dest -Force
        if ($item.LinkType) {
            if ($DryRun) { Write-Output "would remove link: $dest" } else { $item.Delete() }
        } else {
            # A real folder is never deleted: it is moved aside.
            $bak = "$dest.bak.$(Get-Date -Format yyyyMMddHHmmss)"
            if ($DryRun) { Write-Output "would move: $dest -> $bak" } else { Move-Item $dest $bak }
        }
    }
    if ($DryRun) { Write-Output "would $Mode`: $src -> $dest"; continue }
    if ($Link) { New-Item -ItemType SymbolicLink -Path $dest -Target $src | Out-Null }
    else { Copy-Item -Recurse $src $dest }
    Write-Output "installed ($Mode): $dest"
}

if ($AgentsMd) {
    if ($Scope -ne 'project') {
        Write-Output 'note: -AgentsMd applies to -Scope project only; skipped.'
    } else {
        $file = Join-Path $ProjectDir 'AGENTS.md'
        $rel = $Target.Substring($ProjectDir.Length).TrimStart('\', '/') -replace '\\', '/'
        $begin = '<!-- tailored-course skills: begin -->'
        if ((Test-Path $file) -and (Select-String -Path $file -SimpleMatch $begin -Quiet)) {
            Write-Output "AGENTS.md already points to the skills: $file"
        } else {
            $lines = @('', $begin, '## Skills', '',
                "This project has agent skills in ``$rel/``, one folder per skill.",
                "Before a task that matches a skill description, read ``$rel/<skill>/SKILL.md`` and follow it.")
            foreach ($s in $Skill) { $lines += "- ``$rel/$s/SKILL.md``" }
            $lines += '<!-- tailored-course skills: end -->'
            if ($DryRun) { Write-Output "would append to ${file}:"; $lines | Write-Output }
            else { Add-Content -Path $file -Value $lines -Encoding utf8; Write-Output "appended a skills pointer to $file" }
        }
    }
}

Write-Output 'next: install the Python dependencies of each skill (Python 3.10+):'
foreach ($s in $Skill) { Write-Output "  py -m pip install -r `"$Root\skills\$s\requirements.txt`"" }
if ($Skill -contains 'flow-tailored-course') { Write-Output '  py -m playwright install chromium' }
Write-Output 'then restart the agent so it discovers the skills.'
