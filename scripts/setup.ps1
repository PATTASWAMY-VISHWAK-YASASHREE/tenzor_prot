param(
    [switch]$IncludeDev,
    [switch]$IncludeAI
)

$ErrorActionPreference = 'Stop'
Set-StrictMode -Version Latest

function Resolve-PythonExecutable {
    if (Get-Command py -ErrorAction SilentlyContinue) {
        foreach ($version in @('3.12', '3.13', '3.14', '3')) {
            try {
                $resolved = (& py "-$version" -c "import sys; print(sys.executable)" 2>$null | Select-Object -First 1)
                if ($resolved) {
                    $resolved = $resolved.Trim()
                    if ($resolved -and (Test-Path $resolved)) {
                        return $resolved
                    }
                }
            }
            catch {
                # Try next available launcher version.
            }
        }
    }

    if (Get-Command python -ErrorAction SilentlyContinue) {
        $pythonPath = (Get-Command python).Source
        if ($pythonPath -and (Test-Path $pythonPath)) {
            return $pythonPath
        }
    }

    throw 'Python 3.12+ is required. Install Python and rerun scripts\setup.ps1.'
}

$pythonExe = Resolve-PythonExecutable
Write-Host "Using Python executable: $pythonExe"

if (-not (Test-Path '.venv')) {
    Write-Host 'Creating virtual environment at .venv ...'
    & $pythonExe -m venv .venv
}

$venvPython = Join-Path (Get-Location) '.venv\Scripts\python.exe'
if (-not (Test-Path $venvPython)) {
    throw 'Virtual environment python executable was not found at .venv\Scripts\python.exe'
}

Write-Host 'Upgrading pip/setuptools/wheel ...'
& $venvPython -m pip install --upgrade pip setuptools wheel

Write-Host 'Installing core dependencies ...'
& $venvPython -m pip install -r requirements.txt

if ($IncludeDev) {
    Write-Host 'Installing dev dependencies ...'
    & $venvPython -m pip install -r requirements-dev.txt
}

if ($IncludeAI) {
    Write-Host 'Installing optional AI dependencies ...'
    & $venvPython -m pip install -r requirements-ai.txt
}

Write-Host ''
Write-Host 'Setup complete.'
Write-Host 'Activate venv with: .\.venv\Scripts\Activate.ps1'
Write-Host 'Run quick verification with: .\scripts\verify_setup.ps1'
