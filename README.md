# See-through XPU

让 [See-through](https://github.com/shitagaki-lab/see-through) 的标准 PSD 推理脚本在 Windows 上使用 Intel Arc 显卡。补丁为 LayerDiff 和 Marigold 增加了 `--device xpu`，可用 `--group_offload` 在 CPU 和显卡之间分块加载 UNet。默认设备仍为 CUDA。

这是社区实验补丁。实测环境为 Windows x64、Intel Arc A750 8 GB、16 GB 系统内存、Python 3.12 和 PyTorch 2.8.0+xpu。适配范围是单图拆层和分层 PSD 导出。训练、NF4、BlockSwap 独立脚本以及其他显卡尚未验证。

## 1. 应用补丁

在空目录打开 PowerShell，安装好 Git、Python 3.12 和支持 PyTorch XPU 的 Intel 显卡驱动。以下命令将上游源码固定到[实测提交](https://github.com/shitagaki-lab/see-through/commit/fc4440db7c076518e313f378e28b1504e9886a95)。

```powershell
git clone https://github.com/213-errorhate/see-through-xpu.git
git -c core.autocrlf=false clone https://github.com/shitagaki-lab/see-through.git
cd see-through
git -c core.autocrlf=false switch --detach fc4440db7c076518e313f378e28b1504e9886a95
git apply --check ../see-through-xpu/intel-xpu.patch
git apply ../see-through-xpu/intel-xpu.patch
```

如果检查失败，请先核对上游提交和文件换行符。后续命令均在上游 `see-through` 目录执行。

## 2. 安装推理环境

```powershell
py -3.12 -m venv .venv
$py = ".\.venv\Scripts\python.exe"
& $py -m pip install --upgrade pip
& $py -m pip install torch==2.8.0 torchvision==0.23.0 --index-url https://download.pytorch.org/whl/xpu
& $py -m pip install -e ./common transformers==5.0.0 diffusers==0.37.0 accelerate==1.13.0 huggingface-hub==1.7.2 safetensors==0.7.0 pycocotools==2.0.11 "psd-tools[composite]==1.14.2" einops==0.8.2 scipy==1.15.3 matplotlib==3.9.4 requests tqdm==4.67.3 kornia==0.8.2 omegaconf==2.3.0
& $py -c "import torch; print(torch.__version__); assert torch.xpu.is_available(), 'XPU unavailable'; print(torch.xpu.get_device_name(0))"
```

确认版本包含 `+xpu`，并显示 Intel 显卡名称。遇到设备检测问题可参考 [PyTorch Intel GPU 指南](https://docs.pytorch.org/docs/stable/notes/get_start_xpu.html)。

## 3. 下载模型

下载 [LayerDiff 3D](https://huggingface.co/layerdifforg/seethroughv0.0.2_layerdiff3d) 和 [Marigold](https://huggingface.co/24yearsold/seethroughv0.0.1_marigold) 的完整目录，合计约 13.5 GB。已下载的模型可直接复用。两个目录下应各自有 `model_index.json`。

```powershell
& .\.venv\Scripts\hf.exe download layerdifforg/seethroughv0.0.2_layerdiff3d --local-dir models/layerdiff3d
& .\.venv\Scripts\hf.exe download 24yearsold/seethroughv0.0.1_marigold --local-dir models/marigold
```

## 4. 本地拆层

```powershell
$env:HF_HUB_OFFLINE = "1"
& $py -X utf8 inference/scripts/inference_psd.py --device xpu --group_offload --srcp common/assets/test_image.png --save_dir output --repo_id_layerdiff models/layerdiff3d --repo_id_depth models/marigold --resolution 768 --resolution_depth 768 --inference_steps 30 --seed 42 --save_to_psd
```

打开 `output/test_image.psd` 检查图层。将 `--srcp` 换成自己的图片路径即可处理其他图片。需要拆分左右眼、眉毛等部件时追加 `--tblr_split`。

## A750 实测与限制

| 拆层 / 深度分辨率 | 步数 | 耗时 | 结果 |
| --- | ---: | ---: | --- |
| 768 / 768 | 30 | 约 4 分 50 秒 | 上游样图导出 16 层 PSD，眼镜边缘有缺损 |
| 1024 / 768 | 30 | 约 7 分 14 秒 | 另一张插画开启左右拆分，导出 18 层 PSD |
| 2048 / 2048 | 30 | 首步失败 | 显存不足 |

耗时和图层数量随素材与系统负载变化。建议先使用 768 / 768。若出现 `UR_RESULT_ERROR_OUT_OF_DEVICE_MEMORY`，请确认启用了分块加载，关闭其他占用显存的程序并降低分辨率。此补丁通过命令行显式指定分辨率，遇到显存不足需手动重新运行。

## 来源与许可

补丁修改了上游的五个 Python 文件，每个文件都带有修改声明。上游原有版权及许可声明继续适用，补丁新增代码按 [Apache License 2.0](https://github.com/shitagaki-lab/see-through/blob/fc4440db7c076518e313f378e28b1504e9886a95/LICENSE) 提供。模型权重的使用条件请查看各自的模型页面。
