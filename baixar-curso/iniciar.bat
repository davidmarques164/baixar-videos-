@echo off
cd /d "%~dp0"
set "PATH=%~dp0;%PATH%"
python baixar_curso.py
pause
