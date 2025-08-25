@echo off
setlocal
title ChartBot Pro - Local One-File Builder

echo ==================================
echo   ChartBot Pro - One-File Builder
echo ==================================

:: Ensure Python
python --version >nul 2>&1
if %errorlevel% neq 0 (
  echo Python not found. Downloading and installing...
  powershell -Command "Invoke-WebRequest https://www.python.org/ftp/python/3.11.7/python-3.11.7-amd64.exe -OutFile python-installer.exe"
  start /wait "" python-installer.exe /quiet InstallAllUsers=1 PrependPath=1
  del python-installer.exe
)

:: Upgrade pip
python -m pip install --upgrade pip

:: Install build deps
python -m pip install -r requirements.txt pyinstaller

:: Prepare local tesseract (English-only) in .\tess
set TESSDIR=%cd%\tess
if exist "%TESSDIR%" rmdir /s /q "%TESSDIR%"
mkdir "%TESSDIR%\tessdata"

echo [1/3] Downloading Tesseract installer (UB Mannheim)...
set TESS_EXE=installer\tesseract-ocr-w64-setup-5.3.0.20221214.exe
if not exist installer mkdir installer
if not exist "%TESS_EXE%" (
  powershell -Command "Invoke-WebRequest -Uri 'https://digi.bib.uni-mannheim.de/tesseract/tesseract-ocr-w64-setup-5.3.0.20221214.exe' -OutFile '%TESS_EXE%'"
  if %errorlevel% neq 0 (
    echo ERROR: Could not download Tesseract installer.
    pause
    exit /b 1
  )
)

echo [2/3] Installing Tesseract into workspace (no admin)...
start /wait "" "%TESS_EXE%" /VERYSILENT /SUPPRESSMSGBOXES /NORESTART /DIR="%TESSDIR%"
if not exist "%TESSDIR%\tesseract.exe" (
  echo ERROR: tesseract.exe not found in %TESSDIR%
  pause
  exit /b 1
)

:: Keep only English to minimize size
if exist "%TESSDIR%\tessdata" (
  for %%f in ("%TESSDIR%\tessdata\*") do (
    if /I not "%%~nxf"=="eng.traineddata" del "%%f" >nul 2>&1
  )
)

echo [3/3] Building one-file EXE with bundled Tesseract...
if exist dist rmdir /s /q dist
if exist build rmdir /s /q build

pyinstaller --onefile --windowed --name "ChartBot" --icon "icon.ico" ^
  --add-binary "tess\tesseract.exe;tess" ^
  --add-data "tess\tessdata;tess\tessdata" ^
  chartbot.py

if %errorlevel% neq 0 (
  echo Build failed.
  pause
  exit /b 1
)

echo.
echo ==================================
echo   Build complete!
echo   EXE: dist\ChartBot.exe
echo ==================================
pause
