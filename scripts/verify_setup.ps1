$ErrorActionPreference = 'Stop'

$venvPython = '.\.venv\Scripts\python.exe'
if (-not (Test-Path $venvPython)) {
    throw 'Virtual environment not found. Run scripts\setup.ps1 first.'
}

& $venvPython -c "import fastapi, pydantic, langgraph, langchain, redis, sqlalchemy; print('Core imports OK')"
Write-Host 'Foundation verification passed.'
