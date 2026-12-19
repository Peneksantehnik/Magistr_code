# The executable is a QA pilot. Nothing binary is published by this job.
$ErrorActionPreference = 'Stop'
$env:PYTHONUTF8 = '1'
python -m pip install --disable-pip-version-check --require-hashes --only-binary=:all: -r tests/windows-build.lock
if ($LASTEXITCODE -ne 0) { throw 'Pinned PyInstaller dependencies did not install.' }
$path = 'public-content/lesson-packs/block-04/21/exhibit-planner.py'
$work = Join-Path $env:RUNNER_TEMP 'exhibit-windows-pilot'
New-Item -Path $work -ItemType Directory -Force | Out-Null
python -m PyInstaller --clean --noconfirm --onefile --windowed --noupx --name exhibit-planner --distpath "$work/dist" --workpath "$work/build" --specpath "$work" $path
if ($LASTEXITCODE -ne 0) { throw 'PyInstaller failed.' }
$exe = Join-Path $work 'dist/exhibit-planner.exe'
$bytes = [System.IO.File]::ReadAllBytes($exe)
$pe = [BitConverter]::ToInt32($bytes, 60)
if ([BitConverter]::ToUInt16($bytes, 0) -ne 0x5a4d -or
    [BitConverter]::ToUInt32($bytes, $pe) -ne 0x4550 -or
    [BitConverter]::ToUInt16($bytes, $pe + 4) -ne 0x8664) {
    throw 'The output is not Windows x64 PE.'
}
$root = Start-Process -FilePath $exe -WorkingDirectory $work -PassThru
try {
    $expectedTitle = 'Планировщик стенда'
    $deadline = (Get-Date).AddSeconds(25)
    $window = $null
    while ((Get-Date) -lt $deadline) {
        $window = Get-Process -Name 'exhibit-planner' -ErrorAction SilentlyContinue |
            Where-Object { $_.MainWindowHandle -ne 0 -and $_.MainWindowTitle -eq $expectedTitle -and $_.Responding } |
            Select-Object -First 1
        if ($window) { break }
        if ($root.HasExited) { throw "Windows pilot exited before opening a window: $($root.ExitCode)." }
        Start-Sleep -Milliseconds 250
    }
    if (-not $window) { throw 'Expected Tk window did not appear on Windows.' }
    if (-not $window.CloseMainWindow() -or -not $root.WaitForExit(8000)) {
        throw 'The Windows window did not close normally.'
    }
    if ($root.ExitCode -ne 0) { throw "Windows process exit was $($root.ExitCode)." }
    $srcHash = (Get-FileHash $path -Algorithm SHA256).Hash
    $exeHash = (Get-FileHash $exe -Algorithm SHA256).Hash
    "Opened and closed $expectedTitle on Windows x64. Source SHA256: $srcHash; binary SHA256: $exeHash"
} finally {
    Get-Process -Name 'exhibit-planner' -ErrorAction SilentlyContinue | Where-Object { $_.Path -eq $exe } |
        Stop-Process -ErrorAction SilentlyContinue
}
