@echo off
setlocal
title Dunn File Renamer
set "PYTHON312=%LocalAppData%\Programs\Python\Python312\python.exe"
if exist "%PYTHON312%" goto run
set "PYTHON312=%ProgramFiles%\Python312\python.exe"
if exist "%PYTHON312%" goto run
set "PYTHON312=%LocalAppData%\Microsoft\WindowsApps\python3.12.exe"
if exist "%PYTHON312%" goto run
echo Install Python 3.12 x64 from the Python Software Foundation, then open Launch Dunn again.
echo See START-HERE.txt for help.
pause
exit /b 1
:run
echo Keep this window open while using Dunn. You can minimize it.
"%PYTHON312%" -I -S "%~dp0launch.py"
if not errorlevel 1 exit /b 0
echo Dunn could not start. See START-HERE.txt. If Windows blocked it, stop and keep protection on.
pause
exit /b 1
