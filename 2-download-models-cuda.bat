@echo off
setlocal
cd /d "%~dp0"
.\.tools\cuda\Scripts\hf.exe download layerdifforg/seethroughv0.0.2_layerdiff3d --local-dir .tools/models/layerdiff3d || goto failed
.\.tools\cuda\Scripts\hf.exe download 24yearsold/seethroughv0.0.1_marigold --local-dir .tools/models/marigold || goto failed
echo Done.
pause
exit /b 0
:failed
echo Failed. Check the error above.
pause
exit /b 1
