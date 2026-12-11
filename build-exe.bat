@echo off
cd /d "%~dp0"
where py >nul 2>nul
if %errorlevel%==0 (set PY=py -3.12) else (set PY=python)
%PY% -m pip install pyinstaller
%PY% -m PyInstaller --onefile --noconsole --icon icon.ico --name ClockWidget clock-widget.pyw
if exist dist\ClockWidget.exe (
  echo.
  echo SUCCESS: dist\ClockWidget.exe
) else (
  echo.
  echo FAILED. Install Python 3.12 from python.org and run again.
)
pause
