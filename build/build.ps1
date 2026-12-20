<#
.SYNOPSIS
    Build MusicPet.exe (PyInstaller) and MusicPet-Setup-<version>.exe (Inno Setup 6) in an isolated venv.
.PARAMETER SkipInstaller
    Only build dist\MusicPet\MusicPet.exe and skip Inno Setup compilation.
.PARAMETER Clean
    Remove previous build artifacts before building.
#>
param(
    [switch]$SkipInstaller,
    [switch]$Clean
)

$ErrorActionPreference = "Stop"
$RepoRoot = (Resolve-Path (Join-Path $PSScriptRoot "..")).Path
Set-Location $RepoRoot

# 1. Read APP_VERSION from src/version.py
$Version = (python -c "from src.version import APP_VERSION; print(APP_VERSION)").Trim()
if (-not $Version) {
    throw "Could not read APP_VERSION from src/version.py"
}
Write-Host "=== Building MusicPet v$Version ===" -ForegroundColor Cyan

if ($Clean) {
    foreach ($dir in @("dist", "build\work")) {
        if (Test-Path $dir) { Remove-Item -Recurse -Force $dir }
    }
}

# 2. Prepare clean isolated build virtualenv (prevents global packages from bloating the exe)
$VenvDir = Join-Path $RepoRoot ".venv-build"
$VenvPy = Join-Path $VenvDir "Scripts\python.exe"
if (-not (Test-Path $VenvPy)) {
    Write-Host "[1/5] Creating isolated build venv (.venv-build)..." -ForegroundColor Yellow
    python -m venv $VenvDir
}

Write-Host "[2/5] Installing pinned runtime & PyInstaller dependencies into .venv-build..." -ForegroundColor Yellow
$ReqFile = if (Test-Path "requirements-lock.txt") { "requirements-lock.txt" } else { "requirements.txt" }
& $VenvPy -m pip install --upgrade pip --quiet
& $VenvPy -m pip install -r $ReqFile pyinstaller --quiet

# 3. Generate .ico and Windows version resource
Write-Host "[3/5] Generating icon and Windows version metadata..." -ForegroundColor Yellow
& $VenvPy build\make_icon.py
& $VenvPy build\make_version_info.py

# 4. Build MusicPet.exe with PyInstaller (onedir)
Write-Host "[4/5] Building dist\MusicPet\MusicPet.exe with PyInstaller..." -ForegroundColor Yellow
& $VenvPy -m PyInstaller --noconfirm --clean --workpath build\work --distpath dist build\musicpet.spec

$ExePath = Join-Path $RepoRoot "dist\MusicPet\MusicPet.exe"
if (-not (Test-Path $ExePath)) {
    throw "PyInstaller did not produce $ExePath"
}

Write-Host "Running frozen executable smoke test..." -ForegroundColor Yellow
$SmokeProc = Start-Process -FilePath $ExePath -ArgumentList "--smoke-test" -Wait -PassThru
if ($SmokeProc.ExitCode -ne 0) {
    throw "Smoke test failed with exit code $($SmokeProc.ExitCode)"
}

if ($SkipInstaller) {
    Write-Host "Done! Built executable: $ExePath" -ForegroundColor Green
    exit 0
}

# 5. Compile Inno Setup 6 installer
$IsccCandidates = @(
    (Get-Command iscc -ErrorAction SilentlyContinue | Select-Object -ExpandProperty Source -ErrorAction SilentlyContinue),
    "C:\Program Files (x86)\Inno Setup 6\ISCC.exe",
    "C:\Program Files\Inno Setup 6\ISCC.exe",
    (Join-Path $env:LOCALAPPDATA "Programs\Inno Setup 6\ISCC.exe")
) | Where-Object { $_ -and (Test-Path $_) }

$Iscc = $IsccCandidates | Select-Object -First 1
if (-not $Iscc) {
    Write-Warning "Inno Setup 6 (ISCC.exe) not found. Install it with: winget install JRSoftware.InnoSetup"
    Write-Host "Executable is ready at: $ExePath" -ForegroundColor Green
    exit 0
}

Write-Host "[5/5] Compiling Windows installer with Inno Setup 6 ($Iscc)..." -ForegroundColor Yellow
& $Iscc "/DMyAppVersion=$Version" "build\MusicPet.iss"
if ($LASTEXITCODE -ne 0) {
    throw "ISCC failed with exit code $LASTEXITCODE"
}

$InstallerPath = Join-Path $RepoRoot "dist\installer\MusicPet-Setup-$Version.exe"
if (-not (Test-Path $InstallerPath)) {
    throw "Expected installer not found at $InstallerPath"
}

# Generate SHA256SUMS.txt for auto-updater integrity verification
$Hash = (Get-FileHash -Algorithm SHA256 -Path $InstallerPath).Hash.ToLowerInvariant()
$SumsPath = Join-Path $RepoRoot "dist\installer\SHA256SUMS.txt"
"$Hash  MusicPet-Setup-$Version.exe" | Out-File -FilePath $SumsPath -Encoding ascii -NoNewline

Write-Host ""
Write-Host "Build complete!" -ForegroundColor Green
Write-Host "  Executable : $ExePath"
Write-Host "  Installer  : $InstallerPath"
Write-Host "  SHA-256    : $Hash"
