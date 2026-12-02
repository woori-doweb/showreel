<#
.SYNOPSIS
Runs a Showreel task with Codex and independently checks its delivery.
.DESCRIPTION
Requires PowerShell 7, Codex CLI, Python, and the Showreel skill installed at
<Workspace>/.agents/skills/showreel. Start interactively with $showreel in the
Codex TUI, or use this noninteractive launcher. Project must be a new or empty
directory inside the workspace. No permissions are escalated.
.EXAMPLE
./scripts/start-showreel.ps1 -Brief '제품 소개 영상을 만들어 주세요' -Project ./output/demo -Workspace .
#>
[CmdletBinding()]
param(
    [Parameter(Mandatory)][ValidateNotNullOrEmpty()][string]$Brief,
    [Parameter(Mandatory)][ValidateNotNullOrEmpty()][string]$Project,
    [string]$Workspace = (Get-Location).Path,
    [string]$Model,
    [string]$AnswersFile
)

$ErrorActionPreference = 'Stop'
try {
    if ($PSVersionTable.PSVersion.Major -lt 7) { throw 'PowerShell 7 or later is required.' }
    $comparison = if ($IsWindows) { [StringComparison]::OrdinalIgnoreCase } else { [StringComparison]::Ordinal }
    function FullPath([string]$Path, [string]$Base) {
        return [IO.Path]::TrimEndingDirectorySeparator([IO.Path]::GetFullPath($Path, $Base))
    }
    function Within([string]$Path, [string]$Parent) {
        $prefix = $Parent.TrimEnd([IO.Path]::DirectorySeparatorChar, [IO.Path]::AltDirectorySeparatorChar) + [IO.Path]::DirectorySeparatorChar
        return $Path.Equals($Parent, $comparison) -or $Path.StartsWith($prefix, $comparison)
    }
    function RejectLinks([string]$Path) {
        $current = $Path
        while ($current) {
            if (Test-Path -LiteralPath $current) {
                $item = Get-Item -LiteralPath $current -Force
                if (($item.Attributes -band [IO.FileAttributes]::ReparsePoint) -ne 0) {
                    throw "Symbolic links and junctions are not supported in paths: $current"
                }
            }
            $parent = [IO.Directory]::GetParent($current)
            if ($null -eq $parent) { break }
            $current = $parent.FullName
        }
    }
    $cwd = (Get-Location).Path
    $workspacePath = FullPath $Workspace $cwd
    $projectPath = FullPath $Project $cwd
    $skillPath = FullPath '.agents/skills/showreel' $workspacePath
    $sourcePath = FullPath '..' $PSScriptRoot
    foreach ($path in @($workspacePath, $projectPath, $skillPath, $sourcePath)) { RejectLinks $path }
    if (-not (Test-Path -LiteralPath $workspacePath -PathType Container)) { throw "Workspace not found: $workspacePath" }
    if (-not (Test-Path -LiteralPath (Join-Path $skillPath 'SKILL.md') -PathType Leaf)) { throw "Showreel skill is not installed at: $skillPath" }
    if (-not (Within $projectPath $workspacePath) -or $projectPath.Equals($workspacePath, $comparison)) {
        throw 'Project must be a directory inside the workspace, distinct from the workspace itself.'
    }
    foreach ($protected in @($skillPath, $sourcePath, (Join-Path $workspacePath '.agents'))) {
        if ((Within $projectPath $protected) -or (Within $protected $projectPath)) {
            throw "Project overlaps a protected source or skill directory: $protected"
        }
    }
    if (Test-Path -LiteralPath $projectPath) {
        if (-not (Test-Path -LiteralPath $projectPath -PathType Container)) { throw "Project is not a directory: $projectPath" }
        $existing = @(Get-ChildItem -LiteralPath $projectPath -Force)
        if ($existing.Count -gt 1 -or ($existing.Count -eq 1 -and ($existing[0].Name -cne 'brief-answers.json' -or $existing[0].PSIsContainer))) {
            throw "Project directory contains files other than the pending brief: $projectPath"
        }
        if ($existing.Count -eq 1) { RejectLinks $existing[0].FullName }
    }
    $python = Get-Command python -CommandType Application, ExternalScript -ErrorAction Stop | Select-Object -First 1
    $briefGate = Join-Path $PSScriptRoot 'brief_gate.py'
    if (-not (Test-Path -LiteralPath $briefGate -PathType Leaf)) { throw "Brief gate not found: $briefGate" }
    $answerPath = Join-Path $projectPath 'brief-answers.json'
    if (-not [string]::IsNullOrWhiteSpace($AnswersFile)) {
        $inputAnswers = FullPath $AnswersFile $cwd
        RejectLinks $inputAnswers
        if (-not (Test-Path -LiteralPath $inputAnswers -PathType Leaf)) { throw "Answers file not found: $inputAnswers" }
        New-Item -ItemType Directory -Path $projectPath -Force | Out-Null
        if (-not $inputAnswers.Equals($answerPath, $comparison)) { Copy-Item -LiteralPath $inputAnswers -Destination $answerPath -Force }
    }
    Write-Host "요청 내용 (길이가 포함된 경우 3번에서 함께 확인): $Brief"
    & $python.Source $briefGate $answerPath
    $briefCode = $LASTEXITCODE
    if ($briefCode -ne 0) { exit $briefCode }
    $gate = Join-Path $skillPath 'scripts/delivery_gate.py'
    if (-not (Test-Path -LiteralPath $gate -PathType Leaf)) { throw "Delivery gate not found: $gate" }
    $codex = Get-Command codex -CommandType Application, ExternalScript -ErrorAction Stop | Select-Object -First 1
    $runtime = Join-Path $skillPath 'scripts/enter-runtime.ps1'
    if (Test-Path -LiteralPath $runtime -PathType Leaf) { . $runtime }
    $prompt = @'
$showreel
Use the installed skill at the full path below. Follow its instructions to complete the user's brief in the declared output directory. Work from the workspace. Do not use Claude. Before production, run the skill's scripts/delivery_gate.py with the project and --init, then populate delivery.json with honest evidence from actual work and checks. Never invent evidence or claim success when blocked. Keep generated files to the minimum needed for delivery. Do not modify the skill or source directories. The user explicitly approved the five decisions recorded in the project brief-answers.json; follow those decisions. Do not substitute assumptions for them.
'@
    $prompt += "`nSkill: $skillPath`nOutput directory: $projectPath`nBrief:`n$Brief"
    $codexArgs = @('exec', '-s', 'workspace-write', '--skip-git-repo-check', '-C', $workspacePath)
    if (-not [string]::IsNullOrWhiteSpace($Model)) { $codexArgs += @('-m', $Model) }
    $codexArgs += '-'
    $previousEncoding = [Console]::OutputEncoding
    $previousInputEncoding = $OutputEncoding
    try {
        $OutputEncoding = [Console]::OutputEncoding = [Text.UTF8Encoding]::new($false)
        $prompt | & $codex.Source @codexArgs
        $code = $LASTEXITCODE
    } finally {
        $OutputEncoding = $previousInputEncoding
        [Console]::OutputEncoding = $previousEncoding
    }
    if ($code -ne 0) { Write-Error "Codex exited with code $code." -ErrorAction Continue; exit $code }
    $manifest = Join-Path $projectPath 'delivery.json'
    if (-not (Test-Path -LiteralPath $manifest -PathType Leaf)) { throw "Delivery manifest missing: $manifest" }
    & $python.Source $gate $projectPath --manifest $manifest
    $code = $LASTEXITCODE
    if ($code -ne 0) { Write-Error "Delivery gate failed with code $code." -ErrorAction Continue; exit $code }
    Write-Host 'Delivery gate passed.'
    exit 0
} catch {
    Write-Error $_ -ErrorAction Continue
    exit 1
}
