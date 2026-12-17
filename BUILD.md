# See-through XPU 1.0.0 · Windows

用 7-Zip 打开下载的 `.nupkg` 文件，解压其中的 `tools/See-through-XPU.zip`。也可以把扩展名改为 `.zip` 再解压。进入源码目录后按顺序操作。

1. 安装带有 `py` 启动器的 Python 3.12 和 Intel 显卡驱动，双击 `1-install.bat` 创建独立推理环境。
2. 双击 `2-download-models.bat` 下载约 13.5 GB 模型。已有模型可按 `README-XPU.md` 指定的目录放置。
3. 双击 `3-run.bat` 测试自带样图，或把一张图片拖到该脚本上。分层 PSD 保存在 `output` 下。

完整源码已应用 Intel XPU 补丁。默认拆层和深度分辨率均为 768，推理 30 步。自定义参数见 `README-XPU.md` 的本地拆层部分。修改参数时在 PowerShell 中先执行 `$py = ".\.venv\Scripts\python.exe"`。A750 8 GB 实测在 2048 分辨率下出现显存不足。

本包提供 See-through 的分层 PSD 推理流程。上游版本为 [fc4440d](https://github.com/shitagaki-lab/see-through/tree/fc4440db7c076518e313f378e28b1504e9886a95)，版权与许可见源码中的 LICENSE。模型权重另行下载。
