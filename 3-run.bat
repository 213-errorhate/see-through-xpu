@echo off
setlocal
cd /d "%~dp0"
set "HF_HUB_OFFLINE=1"
set "IMAGE=%~f1"
if not defined IMAGE set "IMAGE=common/assets/test_image.png"
.venv\Scripts\python.exe -X utf8 inference/scripts/inference_psd.py --device xpu --group_offload --srcp "%IMAGE%" --save_dir output --repo_id_layerdiff models/layerdiff3d --repo_id_depth models/marigold --resolution 768 --resolution_depth 768 --inference_steps 30 --seed 42 --save_to_psd || goto failed
echo See the output folder for the layered PSD.
echo Done.
pause
exit /b 0
:failed
echo Failed. Check the error above.
pause
exit /b 1
