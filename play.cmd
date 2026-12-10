@echo off
setlocal
cd /d "%~dp0"
where python >nul 2>&1
if errorlevel 1 (
  echo Install Python 3.10 or newer and enable "Add python.exe to PATH".
  pause
  exit /b 1
)
if not exist ".venv\Scripts\python.exe" (
  python -m venv .venv
  if errorlevel 1 goto failed
)
set "game_python=.venv\Scripts\python.exe"
"%game_python%" -c "import PIL,sys; sys.exit(PIL.__version__!='12.2.0')" >nul 2>&1
if errorlevel 1 (
  "%game_python%" -m pip install -r requirements.txt
  if errorlevel 1 goto failed
)
echo [1] SF-001 Belt    [2] SF-002 Cut      [3] SF-003 Rotate
echo [4] SF-004 Paint   [5] SF-005 Fuse     [6] SF-006 Stack
echo [7] SF-007 Split Crown   [8] SF-008 Shapez 23   [9] SF-009 Shapez 24
echo [R] SF-010 Shift Change (repair)
echo [Q] SF-013 Quality Retrofit
choice /c 123456789RQ /n /m "Choose a level [1-9/R/Q]: "
set "level=%errorlevel%"
if "%level%"=="11" set "level=13"
set "number=00%level%"
"%game_python%" play.py --level SF-%number:~-3%
if errorlevel 1 goto failed
exit /b 0

:failed
echo Could not start the game. See the error above.
pause
exit /b 1
