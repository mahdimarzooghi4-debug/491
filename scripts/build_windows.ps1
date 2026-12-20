# Build an unsigned, one-file Windows EXE; source code and fictional fixture only.
$ErrorActionPreference = 'Stop'
Set-Location (Resolve-Path (Join-Path $PSScriptRoot '..'))

python -m pip install . 'pyinstaller>=6.10,<7'
if ($LASTEXITCODE -ne 0) { throw 'Dependency installation failed' }

python -m PyInstaller --clean --noconfirm --onefile --name notary-migration-491 --collect-all playwright --add-data 'src/notary_migration/fixtures/synthetic_notary.html;notary_migration/fixtures' scripts/entrypoint.py
if ($LASTEXITCODE -ne 0) { throw 'PyInstaller failed' }
if (-not (Test-Path 'dist/notary-migration-491.exe')) { throw 'Expected executable not found' }

Write-Output 'Built: dist/notary-migration-491.exe (unsigned; simulation/status/export only)'
