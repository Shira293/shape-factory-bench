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
echo 1 Belt   2 Cut   3 Rotate   4 Paint   5 Fuse   6 Stack   7 Split Crown
choice /c 1234567 /n /m "Choose a level [1-7]: "
set "level=%errorlevel%"
if "%level%"=="7" (
  "%game_python%" play.py
) else (
  "%game_python%" basics.py play B0%level%
)
if errorlevel 1 goto failed
exit /b 0

:failed
echo Could not start the game. See the error above.
pause
exit /b 1
