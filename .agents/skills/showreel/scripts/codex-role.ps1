[CmdletBinding()]
param(
    [Parameter(Mandatory)][ValidateSet('research','copy-review','scene','blind-critique')][string]$Role,
    [Parameter(Mandatory)][string]$Project,
    [Parameter(Mandatory)][string]$TaskFile,
    [Parameter(Mandatory)][string]$OutFile,
    [string[]]$Images = @(),
    [string]$Model
)
Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
$ProgressPreference = 'SilentlyContinue'
$utf8 = [System.Text.UTF8Encoding]::new($false, $true)
$runId = [guid]::NewGuid().ToString()
$started = [DateTime]::UtcNow.ToString('o')
$tempDir = $null
$reservedOutput = $false
$reservedSidecar = $false
$exitCode = 1
$wallMs = $null
$usage = $null

# Only these fixed launcher messages may be printed; exception details can contain paths or data.
function Stop-Launcher([string]$Message) {
    [Console]::Error.WriteLine('Launcher failed: ' + $Message)
    throw [System.OperationCanceledException]::new('Role launcher validation failed.')
}

function Resolve-ExistingFile([string]$Path) {
    $item = Get-Item -LiteralPath $Path -Force
    if ($item.PSIsContainer) { Stop-Launcher 'Expected a file.' }
    return $item.FullName
}
function Assert-NoLinks([string]$Path) {
    $current = [System.IO.Path]::GetFullPath($Path)
    while ($current) {
        $item = Get-Item -LiteralPath $current -Force
        if (($item.Attributes -band [System.IO.FileAttributes]::ReparsePoint) -ne 0 -or $item.LinkType) {
            Stop-Launcher 'Symbolic links and reparse points are not permitted in the project or output path.'
        }
        $parent = [System.IO.Directory]::GetParent($current)
        if ($null -eq $parent) { break }
        $current = $parent.FullName
    }
}
function Hash-File([string]$Path) { (Get-FileHash -LiteralPath $Path -Algorithm SHA256).Hash.ToLowerInvariant() }
function Check-Image([string]$Path) {
    $ext = [System.IO.Path]::GetExtension($Path).ToLowerInvariant()
    $stream = [System.IO.File]::OpenRead($Path)
    try { $header = [byte[]]::new(12); $count = $stream.Read($header, 0, 12) } finally { $stream.Dispose() }
    $valid = switch ($ext) {
        '.png' { $count -ge 8 -and ([Convert]::ToHexString($header[0..7]) -eq '89504E470D0A1A0A') }
        { $_ -in '.jpg','.jpeg' } { $count -ge 3 -and $header[0] -eq 255 -and $header[1] -eq 216 -and $header[2] -eq 255 }
        '.webp' { $count -ge 12 -and [Text.Encoding]::ASCII.GetString($header,0,4) -eq 'RIFF' -and [Text.Encoding]::ASCII.GetString($header,8,4) -eq 'WEBP' }
        '.gif' { $count -ge 6 -and [Text.Encoding]::ASCII.GetString($header,0,6) -in 'GIF87a','GIF89a' }
        default { $false }
    }
    if (-not $valid) { Stop-Launcher 'An image has an unsupported extension or invalid file signature.' }
}
try {
    $projectItem = Get-Item -LiteralPath $Project -Force
    if (-not $projectItem.PSIsContainer) { Stop-Launcher 'Project must be an existing directory.' }
    $projectPath = $projectItem.FullName
    Assert-NoLinks $projectPath
    $briefPath = Resolve-ExistingFile $TaskFile
    $brief = [System.IO.File]::ReadAllText($briefPath, $utf8)
    if ([string]::IsNullOrWhiteSpace($brief)) { Stop-Launcher 'TaskFile is empty.' }
    if ($Model -and $Model -notmatch '^[A-Za-z0-9][A-Za-z0-9._/-]*$') { Stop-Launcher 'Invalid model slug.' }
    $outputPath = if ([System.IO.Path]::IsPathRooted($OutFile)) { [System.IO.Path]::GetFullPath($OutFile) } else { [System.IO.Path]::GetFullPath($OutFile, $projectPath) }
    $parentPath = [System.IO.Path]::GetDirectoryName($outputPath)
    if ([System.IO.Path]::GetExtension($outputPath) -ine '.md') { Stop-Launcher 'OutFile must have a .md extension.' }
    $relative = [System.IO.Path]::GetRelativePath($projectPath, $outputPath)
    if ([System.IO.Path]::IsPathRooted($relative) -or $relative -eq '..' -or $relative.StartsWith('..' + [System.IO.Path]::DirectorySeparatorChar)) { Stop-Launcher 'OutFile must be inside Project.' }
    if (-not [System.IO.Directory]::Exists($parentPath)) { Stop-Launcher 'OutFile parent directory must exist.' }
    Assert-NoLinks $parentPath
    $sidecarPath = $outputPath + '.run.json'
    $imageRecords = @()
    foreach ($image in $Images) {
        $imagePath = if ([System.IO.Path]::IsPathRooted($image)) { $image } else { [System.IO.Path]::Combine($projectPath, $image) }
        $imagePath = Resolve-ExistingFile $imagePath
        Check-Image $imagePath
        $imageRecords += [ordered]@{ path = $imagePath; sha256 = (Hash-File $imagePath) }
    }
    if ($Role -eq 'blind-critique' -and (@($imageRecords).Count -lt 2 -or @($imageRecords.sha256 | Select-Object -Unique).Count -lt 2)) {
        Stop-Launcher 'blind-critique requires at least two distinct image files (sheet and strip).'
    }
    $codex = Get-Command codex -CommandType Application,ExternalScript -ErrorAction Stop | Select-Object -First 1
    $sandbox = if ($Role -eq 'scene') { 'workspace-write' } else { 'read-only' }
    $instructions = switch ($Role) {
        'research' { 'Research the brief. Distinguish evidence from inference and state uncertainty. Stay within the requested scope.' }
        'copy-review' { 'Review the supplied copy for clarity, accuracy, tone, and actionable improvements. Preserve the intended meaning.' }
        'scene' { 'Work on the requested scene within the project. Keep changes narrowly scoped and report what changed and how it was checked.' }
        'blind-critique' { 'Judge only the supplied images and neutral brief. Do not use tools, inspect files, search, or seek production context. Address the original eight Showreel questions: (1) distinguishable from a template? (2) sufficient range in medium, palette, typography and movement for this genre? (3) any how-was-that-made moment? (4) Hangul forms used as motion material? (5) weight, anticipation, overshoot, overlap and follow-through in the strip? (6) rhythmic variation and cue alignment; do not infer sound from images? (7) predictable transitions? (8) which segment is weakest, and why? Explain each segment judgment in prose. State uncertainty; do not infer unseen context or claim to have heard sound. End your own review with exactly one fenced block labeled showreel-verdicts containing a JSON array, e.g. [{"id":"s01","verdict":"FIX"}]. Use every neutral timeline segment ID supplied in the brief exactly once, no others; verdict is exactly KEEP, FIX or REBUILD. Do not write a second verdict table, omit weak segments, or soften an unresolved FIX/REBUILD into KEEP. No text after the closing fence.' }
    }
    $prompt = "You are a single Codex session. Do not delegate, spawn subagents, invoke other agents or launch Codex or Claude. Follow the task below within your assigned scope.`n`n$instructions`n`nBrief:`n$brief"
    $promptHash = [Convert]::ToHexString([Security.Cryptography.SHA256]::HashData($utf8.GetBytes($prompt))).ToLowerInvariant()
    if ($Role -eq 'blind-critique') {
        $tempDir = Join-Path ([System.IO.Path]::GetTempPath()) ('codex-review-' + $runId)
        [void][System.IO.Directory]::CreateDirectory($tempDir)
        $cwd = $tempDir
    } else { $cwd = $projectPath }
    $argsList = [System.Collections.Generic.List[string]]::new()
    foreach ($arg in @('exec','--json','-s',$sandbox,'--skip-git-repo-check','--ephemeral','--color','never','-C',$cwd,'-o',$outputPath)) { $argsList.Add($arg) }
    if ($Model) { $argsList.Add('-m'); $argsList.Add($Model) }
    foreach ($record in $imageRecords) { $argsList.Add('-i'); $argsList.Add($record.path) }
    $argsList.Add('-')
    $stream = [System.IO.File]::Open($outputPath, [System.IO.FileMode]::CreateNew, [System.IO.FileAccess]::Write, [System.IO.FileShare]::None)
    $stream.Dispose(); $reservedOutput = $true
    $stream = [System.IO.File]::Open($sidecarPath, [System.IO.FileMode]::CreateNew, [System.IO.FileAccess]::Write, [System.IO.FileShare]::None)
    $stream.Dispose(); $reservedSidecar = $true
    $psi = [System.Diagnostics.ProcessStartInfo]::new()
    $extension = [System.IO.Path]::GetExtension($codex.Source).ToLowerInvariant()
    $nodeEntry=Join-Path (Split-Path -Parent $codex.Source) 'node_modules/@openai/codex/bin/codex.js'
    if ($IsWindows -and (Test-Path -LiteralPath $nodeEntry -PathType Leaf)) {
        # Bypass npm's PowerShell pipeline shim: preserve UTF-8 bytes from stdin.
        $psi.FileName=(Get-Command node.exe -CommandType Application -ErrorAction Stop | Select-Object -First 1).Source
        $psi.ArgumentList.Add($nodeEntry)
        foreach ($arg in $argsList) { $psi.ArgumentList.Add($arg) }
    } elseif ($extension -in '.cmd','.bat') {
        # cmd expands metacharacters even inside some quoted contexts; fail closed.
        $allArgs = @($codex.Source) + @($argsList)
        foreach ($arg in $allArgs) { if ($arg -match '[%!?&|<>^"\r\n]') { Stop-Launcher 'A command path or argument is unsafe for the Windows command shim.' } }
        $psi.FileName = $env:ComSpec
        $psi.ArgumentList.Add('/d'); $psi.ArgumentList.Add('/s'); $psi.ArgumentList.Add('/c')
        $psi.ArgumentList.Add((($allArgs | ForEach-Object { '"' + $_ + '"' }) -join ' '))
    } elseif ($extension -eq '.ps1') {
        $psi.FileName = (Get-Process -Id $PID).Path
        foreach ($arg in @('-NoLogo','-NoProfile','-NonInteractive','-File',$codex.Source)) { $psi.ArgumentList.Add($arg) }
        foreach ($arg in $argsList) { $psi.ArgumentList.Add($arg) }
    } else {
        $psi.FileName = $codex.Source
        foreach ($arg in $argsList) { $psi.ArgumentList.Add($arg) }
    }
    $psi.WorkingDirectory = $cwd
    $psi.UseShellExecute = $false
    $psi.RedirectStandardInput = $true
    $psi.RedirectStandardOutput = $true
    $psi.RedirectStandardError = $true
    $psi.StandardInputEncoding = [System.Text.UTF8Encoding]::new($false)
    if (-not ('Showreel.RoleMeter' -as [type])) { Add-Type -LiteralPath (Join-Path $PSScriptRoot 'role-meter.cs') }
    $result = [Showreel.RoleMeter]::RunAsync($psi, $prompt, 900000).GetAwaiter().GetResult()
    $exitCode = $result.ExitCode
    $wallMs = $result.WallMs
    $usage = $result.Usage
    if ($exitCode -eq 0 -and ((Get-Item -LiteralPath $outputPath).Length -eq 0 -or [string]::IsNullOrWhiteSpace([System.IO.File]::ReadAllText($outputPath, $utf8)))) { $exitCode = 1 }
} catch [System.OperationCanceledException] {
    $exitCode = 1
} catch {
    [Console]::Error.WriteLine('Launcher failed to prepare or run Codex. Check inputs, paths, and CLI availability.')
    $exitCode = 1
} finally {
    if ($reservedSidecar) {
        try {
            $outputHash = if ($reservedOutput -and [System.IO.File]::Exists($outputPath) -and (Get-Item -LiteralPath $outputPath).Length -gt 0) { Hash-File $outputPath } else { $null }
            $record = [ordered]@{ role=$Role; runner='codex exec'; exitCode=[int]$exitCode; startedUtc=$started; finishedUtc=[DateTime]::UtcNow.ToString('o'); runId=$runId; promptSha256=$promptHash; outputSha256=$outputHash; images=@($imageRecords); model=$Model; sandbox=$sandbox; wall_ms=$wallMs; usage=$usage }
            [System.IO.File]::WriteAllText($sidecarPath, ($record | ConvertTo-Json -Depth 5), [System.Text.UTF8Encoding]::new($false))
        } catch { [Console]::Error.WriteLine('Launcher failed to write run metadata.'); $exitCode = 1 }
    } elseif ($reservedOutput) { Remove-Item -LiteralPath $outputPath -Force -ErrorAction SilentlyContinue }
    if ($tempDir -and [System.IO.Directory]::Exists($tempDir)) { Remove-Item -LiteralPath $tempDir -Recurse -Force -ErrorAction SilentlyContinue }
}
exit $exitCode
