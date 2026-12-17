# See-through XPU 1.1.0 · Windows 网页工作流

在 Intel Arc 上从一张插画生成分层 PSD，调整图层后可选 Live2D 或 Spine 3.8 自动绑定。也可以直接导入已有 PSD。实测环境为 Windows x64、Arc A750 8 GB、16 GB 内存和 Python 3.12。

## 安装与启动

在 [主分支](https://github.com/213-errorhate/see-through-xpu) 选择 **Code → Download ZIP** 并完整解压，或从 [GitHub Packages](https://github.com/213-errorhate/see-through-xpu/packages) 下载 SeeThrough.Xpu.Windows 1.1.0，用 7-Zip 解压包内的 `tools/See-through-XPU.zip`。后者已包含打好补丁的 See-through 源码。建议使用较短的新目录，避免在旧版目录上覆盖安装。

1. 安装 [Git for Windows](https://git-scm.com/download/win)、带 py 启动器的 [Python 3.12 x64](https://www.python.org/downloads/windows/) 及支持 XPU 的 Intel 显卡驱动。
2. 双击 `1-install.bat`。脚本联网获取固定版本的上游源码，应用补丁，创建独立环境并安装 XPU 依赖。最后检查显卡并下载 Live2D 预览资源。请先确认接受相关组件的使用条款。
3. 双击 `2-download-models.bat` 下载约 13.5 GB 权重。已有模型可直接将完整的 [LayerDiff](https://huggingface.co/layerdifforg/seethroughv0.0.2_layerdiff3d) 和 [Marigold](https://huggingface.co/24yearsold/seethroughv0.0.1_marigold) 分别放入 `.tools/models/layerdiff3d` 和 `.tools/models/marigold`，各目录下应有 `model_index.json`。仅导入已有 PSD 时可跳过。
4. 需要 Live2D 绑定时，从 [PSD2Live Releases](https://github.com/tsunehimatoi/psd2live/releases) 获取 Windows 便携版（本机使用 3.15.0），将 `PSD2Live.exe`、`app` 和 `runtime` 一起放在 `.tools/portable/` 下。仅拆层或绑定 Spine 时可以跳过。网页可能提示缺少未安装的组件。
5. 双击 `3-run.bat` 打开 [本地网页](http://127.0.0.1:8770/)。等待任务完成后，在启动窗口按 Ctrl+C 停止服务。关闭浏览器不会停止服务。

## 从插画到模型

- 拖入插画，建议从 768 px、30 步开始。网页在大于 768 px 时遇到显存不足会降至 768 px 重试一次。仍失败时尝试 512 px，并关闭占用显存的软件。
- 勾选「绑定前调整图层」。系统按眼部图层名称尝试修正遮挡，也可在预览中拖动顺序，下载调整后的 PSD。排序支持独立像素层，请先处理分组和剪贴蒙版。
- 拆层不满意时点「重新生成 PSD」。使用同一原图和新种子，保留旧文件，新版先进入预览。请先保存手动调整。直接上传 PSD 或 ZIP 时没有原图，无法重新拆层。
- 选择 Live2D 或 Spine 后确认绑定。Spine 导出包含 3.8 骨骼 JSON、散图、图集和待机动画，解压后在 Spine 3.8 中导入 skeleton.json，保留 images 目录。网页使用 4.2 播放器单独预览，首次可能需要联网。自动绑定结果可能需要手工修正。
- 结果保存在 `output/web/<任务编号>/`。重启后网页任务记录失效，文件仍保留。请只在本机处理可信输入，不要将服务暴露到公网。

## 组件与许可

安装脚本按固定提交获取 [See-through](https://github.com/shitagaki-lab/see-through/tree/fc4440db7c076518e313f378e28b1504e9886a95)、[live2d-pipeline](https://github.com/Sheeber-2024/live2d-pipeline/tree/df6583ccd71dce6973e1c6212319b71039eea7ae) 和 [OCS](https://github.com/sleeeppy/OCS/tree/141ae6280bc96351258c471837d5bf0fc519687f)。修改见各补丁，保留上游声明。模型、PSD2Live、[Live2D Cubism](https://www.live2d.com/en/sdk/download/web/) 和 [Spine](https://esotericsoftware.com/spine-runtimes-license) 等单独获取并遵循各自条款。发布包不含用户素材或模型权重。

