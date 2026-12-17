@echo off
setlocal
cd /d "%~dp0"
py -3.12 -X utf8 prepare.py || goto failed
if not exist ".tools\xpu\Scripts\python.exe" py -3.12 -m venv .tools\xpu || goto failed
.tools\xpu\Scripts\python.exe -m pip install --upgrade pip || goto failed
.tools\xpu\Scripts\python.exe -m pip install torch==2.8.0 torchvision==0.23.0 --index-url https://download.pytorch.org/whl/xpu || goto failed
.tools\xpu\Scripts\python.exe -m pip install -e ./see-through-main/common transformers==5.0.0 diffusers==0.37.0 accelerate==1.13.0 huggingface-hub==1.7.2 safetensors==0.7.0 pycocotools==2.0.11 "psd-tools[composite]==1.14.2" einops==0.8.2 scipy==1.15.3 matplotlib==3.9.4 requests tqdm==4.67.3 kornia==0.8.2 omegaconf==2.3.0 || goto failed
.tools\xpu\Scripts\python.exe -c "import torch; print(torch.__version__); assert torch.xpu.is_available(), 'XPU unavailable'; print(torch.xpu.get_device_name(0))" || goto failed
.tools\xpu\Scripts\python.exe -X utf8 .tools\pipeline\stack\setup_vendor.py || echo Live2D preview unavailable.
echo Done.
pause
exit /b 0
:failed
echo Failed. Check the error above.
pause
exit /b 1
