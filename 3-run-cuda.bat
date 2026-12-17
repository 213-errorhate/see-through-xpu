@echo off
setlocal
cd /d "%~dp0"
set "SEE_THROUGH_DEVICE=cuda"
set "LIVE2D_XPU_ROOT=%CD%"
if not defined PORT set "PORT=8771"
.tools\cuda\Scripts\python.exe -B -X utf8 -u ".tools\pipeline\stack\serve.py" --port %PORT% --open
if errorlevel 1 pause
