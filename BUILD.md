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
