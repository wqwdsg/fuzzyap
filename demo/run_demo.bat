@echo off
rem Double-click me to run the FuzzyAP demo with a normal Python interpreter.
setlocal
cd /d "%~dp0"

set "PY=python"
where python >nul 2>nul
if errorlevel 1 set "PY=%LOCALAPPDATA%\Programs\Python\Python312\python.exe"

"%PY%" "%~dp0FuzzyAP_Demo.py" %*
set "RC=%ERRORLEVEL%"

echo.
if not "%RC%"=="0" (
    echo The demo failed with exit code %RC%.
    echo Make sure numpy and matplotlib are installed:
    echo     "%PY%" -m pip install numpy matplotlib
)

rem keep the window open when the user double-clicked the file
if "%~1"=="" pause
endlocal
