# Wonder Lantern Z fc for Linux

非官方 Linux 桌面适配，面向 [WuYan-JH 的 Wonder Lantern Z fc v2.8](https://github.com/WuYan-JH/Wonder-Lantern-Z-fc/releases/tag/v2.8)。在 Ubuntu 上预览照片风格、制作 YF4 色表和快门音效。工具不刷写固件，首次试用无需连接相机或插卡。

## Ubuntu 安装

建议使用 Chrome 或 Chromium。安装脚本会在当前目录生成界面，并添加当前用户的应用菜单入口。请保留这个目录。

```bash
sudo apt install git python3 zenity xdg-utils util-linux ffmpeg
git clone https://github.com/lukangyu/Wonder-Lantern-Zfc-Linux.git
cd Wonder-Lantern-Zfc-Linux
./install.sh
./app.py
```

再次打开时，在应用菜单搜索 **Wonder Lantern Z fc**。若浏览器未自动打开，请在终端运行 `./app.py`，访问终端显示的本机地址。服务仅监听 127.0.0.1。

**离线安装**可先下载[作者的 macOS v2.8 ZIP](https://github.com/WuYan-JH/Wonder-Lantern-Z-fc/releases/download/v2.8/WonderLanternZfcTool-macOS-universal.zip)，运行 `./install.sh /path/to/WonderLanternZfcTool-macOS-universal.zip`。不需要 Mac。安装脚本校验归档的 SHA-256，读取内嵌网页并在本地适配，不运行 macOS 程序。安装后可离线使用。若上游替换归档导致校验失败，安装会停止。

## 使用

- 照片页支持 34 款预设和自定义 3D `.cube`。拖入样片，移动分隔线对比效果。强度选项仅影响预览，机身强度另设。
- 可选 1 KiB Direct-ISP、20 MiB NU20 或 64 MiB 完整表。每次最多连续导出 16 个槽位，Z fc 使用 `ZFC/LUT/LUT01.YF4` 至 `LUT16.YF4`。设置中可切换 Z30 目录、语言和主题。
- 快门声音页支持示例、导入音频、波形裁剪和试听。输出为 8 kHz 单声道 16 位 PCM，最长 1.08 秒。可选 `SHUTTER.WAV` 或 `SHUTTER/1.WAV` 至 `4.WAV`。
- 默认导出至 `~/Wonder-Zfc-Exports`。向卡写入前请备份，选中卡根目录并核对路径。覆盖文件需要确认，批量中止会保留已经完成的文件。操作结束后从文件管理器安全弹出。
- 卸载时删除 `~/.local/share/applications/wonder-zfc.desktop` 和克隆目录即可。设置和浏览器配置分别在 `~/.config/wonder-zfc` 与 `~/.local/share/wonder-zfc`。已导出文件单独保留。

## 验证与限制

运行 `python3 -m unittest -v` 测试文件格式、槽位、路径和覆盖保护。运行 `./app.py --test` 使用临时输出目录并关闭设备枚举。请勿手动选择真实存储卡进行测试。

在 Ubuntu 26.04 和 Chrome 下验证了三种 LUT 导出、16 槽批量导出、自定义 CUBE、M4A 导入和 WAV 输出。测试使用本地临时目录。未验证真机读卡、实拍色彩或音效播放。自定义 LUT 使用上游网页的 JavaScript RGB65 拟合，与 macOS 和 Windows 的 Go 实现可能有色差。

## 来源

本仓库提供 Linux 本地服务、桌面启动器、界面适配脚本与测试。界面、示例照片、声音及预设来自 [Wonder Lantern Z fc](https://github.com/WuYan-JH/Wonder-Lantern-Z-fc)，权利归原作者与各自权利人。仓库不包含原版工具、生成网页、预设包或相机固件。请遵守上游使用条件。
