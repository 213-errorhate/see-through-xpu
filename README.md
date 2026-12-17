# See-through 1.3.0 · Windows 本地拆层与绑定

从插画生成分层 PSD，或直接导入已有 PSD 绑定 Live2D 或 Spine 3.8 模型。导出 Spine 前可拖动关节调整骨骼位置。Intel XPU 与 NVIDIA CUDA 共用网页和模型，Python 环境相互独立。

## 选择显卡版本

| 显卡 | 下载 | 安装 | 下载模型 | 启动 |
| --- | --- | --- | --- | --- |
| NVIDIA CUDA · 实验版 | [SeeThrough.Cuda.Windows](https://github.com/213-errorhate/see-through-xpu/pkgs/nuget/SeeThrough.Cuda.Windows) | `1-install-cuda.bat` | `2-download-models-cuda.bat` | [8771](http://127.0.0.1:8771/) · `3-run-cuda.bat` |
| Intel Arc XPU | [SeeThrough.Xpu.Windows](https://github.com/213-errorhate/see-through-xpu/pkgs/nuget/SeeThrough.Xpu.Windows) | `1-install.bat` | `2-download-models.bat` | [8770](http://127.0.0.1:8770/) · `3-run.bat` |

- **NVIDIA** 使用 [PyTorch 2.8.0 cu128](https://pytorch.org/get-started/previous-versions/#v280) 和上游 BF16 推理路径，需要支持 CUDA 12.8 的驱动和原生 BF16 显卡。安装时检查设备并执行一次 CUDA 运算。本机没有 NVIDIA 显卡，尚未完成真实 CUDA 拆层测试。启用了分组卸载，仍可能在模型加载时耗尽显存。此版本未集成 NF4。
- **Intel** 原流程实测环境为 Windows x64、Arc A750 8 GB、16 GB 内存和 Python 3.12。请沿用无 cuda 后缀的脚本。

## 安装与启动

1. 安装 [Git for Windows](https://git-scm.com/download/win)、带 py 启动器的 [Python 3.12 x64](https://www.python.org/downloads/windows/) 及对应显卡驱动。
2. 在 [主分支](https://github.com/213-errorhate/see-through-xpu) 选择 **Code → Download ZIP** 并完整解压，可获得两组脚本。也可下载上表对应的 1.3.0 软件包，用 7-Zip 解压包内 tools 目录中的 ZIP，内含已经应用补丁的 See-through 源码。请使用较短的新目录，旧版用户可复制模型文件夹，避免覆盖旧环境。
3. 按表格双击对应的安装脚本。安装时联网获取固定版本的上游源码，应用并核对补丁，创建独立环境并下载 Live2D 预览资源。请先确认接受相关组件的使用条款。
4. 双击表格中对应的模型下载脚本，下载约 13.5 GB 权重。已有模型可直接将完整的 [LayerDiff](https://huggingface.co/layerdifforg/seethroughv0.0.2_layerdiff3d) 和 [Marigold](https://huggingface.co/24yearsold/seethroughv0.0.1_marigold) 分别放入 `.tools/models/layerdiff3d` 和 `.tools/models/marigold`，各目录下应有 `model_index.json`。仅导入已有 PSD 时可跳过。
5. 需要 Live2D 绑定时，从 [PSD2Live Releases](https://github.com/tsunehimatoi/psd2live/releases) 获取 Windows 便携版（本机使用 3.15.0），将 `PSD2Live.exe`、`app` 和 `runtime` 一起放在 `.tools/portable/` 下。仅拆层或绑定 Spine 时可以跳过。网页可能提示缺少未安装的组件。
6. 双击对应的启动脚本打开本地网页，检查页面顶部的显卡类型。等待任务完成后，在启动窗口按 Ctrl+C 停止服务。关闭浏览器不会停止服务。

## 使用已有 PSD 直接绑定

选择「PSD 直接绑定」或直接拖入分层 PSD。选择 Live2D 后点「直接绑定模型」，或选择 Spine 3.8 后点「布置骨骼」。不运行 AI 拆层，也不需要下载拆层权重。要先检查遮挡，可勾选「绑定前调整图层」。PSD / PSB 上传上限为 512 MB，ZIP 为 64 MB。Spine 需要名称唯一的独立像素层。

## Spine 骨骼布置

1. 直接导入 PSD 或确认图层顺序后，检查角色图上的关节。左右以角色自身为准。
2. 拖动圆点，或从列表选择关节并输入 X、Y 坐标。选中关节后，按方向键移动 1 像素，按住 Shift 再按方向键移动 10 像素。可以缩放、撤销或恢复自动布置。
3. 点击「确认骨骼并绑定」。程序按确认的位置划分肢体、计算网格权重并导出模型。如果自动布置已经合适，可以直接确认。

刷新页面会丢失未确认的调整。当前支持移动已有骨骼，暂不支持新增或删除骨骼。

## 从插画到模型

- 拖入插画，建议从 768 px、30 步开始。网页在大于 768 px 时遇到显存不足会降至 768 px 重试一次。仍失败时尝试 512 px，并关闭占用显存的软件。
- 勾选「绑定前调整图层」。系统按眼部图层名称尝试修正遮挡，也可在预览中拖动顺序，下载调整后的 PSD。排序支持独立像素层，请先处理分组和剪贴蒙版。
- 拆层不满意时点「重新生成 PSD」。使用同一原图和新种子，保留旧文件，新版先进入预览。请先保存手动调整。直接上传 PSD 或 ZIP 时没有原图，无法重新拆层。
- 选择 Live2D 或 Spine 后确认绑定。Spine 导出包含 3.8 骨骼 JSON、散图、图集和待机动画，解压后在 Spine 3.8 中导入 skeleton.json，保留 images 目录。网页使用 4.2 播放器单独预览，首次可能需要联网。自动绑定结果可能需要手工修正。
- 结果保存在 `output/web/<任务编号>/`。重启后网页任务记录失效，文件仍保留。请只在本机处理可信输入，不要将服务暴露到公网。

## 组件与许可

安装脚本按固定提交获取 [See-through](https://github.com/shitagaki-lab/see-through/tree/fc4440db7c076518e313f378e28b1504e9886a95)、[live2d-pipeline](https://github.com/Sheeber-2024/live2d-pipeline/tree/df6583ccd71dce6973e1c6212319b71039eea7ae) 和 [OCS](https://github.com/sleeeppy/OCS/tree/141ae6280bc96351258c471837d5bf0fc519687f)。修改见各补丁，保留上游声明。模型、PSD2Live、[Live2D Cubism](https://www.live2d.com/en/sdk/download/web/) 和 [Spine](https://esotericsoftware.com/spine-runtimes-license) 等单独获取并遵循各自条款。发布包不含用户素材或模型权重。

---

## 可选：仅安装原始 XPU 推理补丁

以下为独立命令行方案，仅应用 intel-xpu.patch，不含网页、眼部排序或绑定。已按上文安装的用户无需重复操作。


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
