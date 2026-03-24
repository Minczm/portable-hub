@echo off
setlocal
chcp 65001 >nul 2>&1

cd /d "%~dp0"

python -m PyInstaller ^
  --noconfirm ^
  --clean ^
  --windowed ^
  --name PortableHub ^
  main.py
if errorlevel 1 exit /b 1

python -c "from pathlib import Path; import shutil; dst=Path('dist/PortableHub/data'); shutil.rmtree(dst, ignore_errors=True); shutil.copytree(Path('data'), dst)"
if errorlevel 1 exit /b 1

echo Build complete: dist\PortableHub\PortableHub.exe
