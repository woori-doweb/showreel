# Dot-source this file to configure the current PowerShell session.
# Optional: $env:SHOWREEL_TOOLS = '<directory containing bin, pylibs and showreel-main>'
$toolRoot = $env:SHOWREEL_TOOLS
if (-not $toolRoot) {
    $anchors = @((Get-Location).Path, $PSScriptRoot)
    foreach ($anchor in $anchors) {
        $dir = Get-Item -LiteralPath $anchor
        while ($dir) {
            $candidate = Join-Path $dir.FullName '.showreel-tools'
            if (Test-Path -LiteralPath $candidate -PathType Container) { $toolRoot = $candidate; break }
            $dir = $dir.Parent
        }
        if ($toolRoot) { break }
    }
}
if ($toolRoot -and -not (Test-Path -LiteralPath $toolRoot -PathType Container)) { throw "SHOWREEL_TOOLS does not exist: $toolRoot" }
if ($toolRoot) {
    $bin = Join-Path $toolRoot 'bin'
    $libs = Join-Path $toolRoot 'pylibs'
    $modules = Join-Path $toolRoot 'showreel-main/scripts/node_modules'
    if (Test-Path -LiteralPath $bin -PathType Container) { $env:PATH = "$bin$([IO.Path]::PathSeparator)$env:PATH" }
    if (Test-Path -LiteralPath $libs -PathType Container) { $env:PYTHONPATH = "$libs$([IO.Path]::PathSeparator)$env:PYTHONPATH" }
    if (Test-Path -LiteralPath $modules -PathType Container) { $env:NODE_PATH = "$modules$([IO.Path]::PathSeparator)$env:NODE_PATH" }
} else { Write-Warning 'No .showreel-tools found; using PATH and existing environment.' }
$env:PYTHONUTF8 = '1'
# Resolve shims to the actual interpreter so Python subprocesses can invoke it.
$python = Get-Command python -ErrorAction SilentlyContinue | Select-Object -First 1
if ($python) {
    $exe = & $python.Source -c 'import sys; print(sys.executable)' 2>$null
    if ($LASTEXITCODE -eq 0 -and $exe -and (Test-Path -LiteralPath $exe -PathType Leaf)) {
        $env:PATH = "$(Split-Path -Parent $exe)$([IO.Path]::PathSeparator)$env:PATH"
    } else { Write-Warning 'Python interpreter could not be resolved.' }
} else { Write-Warning 'Python is missing from PATH.' }
if (-not $env:REEL_CHROME_PATH) {
    $chromePaths = @($env:PROGRAMFILES, ${env:PROGRAMFILES(X86)}, $env:LOCALAPPDATA) | Where-Object { $_ } | ForEach-Object { Join-Path $_ 'Google/Chrome/Application/chrome.exe' }
    $chrome = $chromePaths | Where-Object { Test-Path -LiteralPath $_ -PathType Leaf } | Select-Object -First 1
    if ($chrome) { $env:REEL_CHROME_PATH = $chrome }
}
