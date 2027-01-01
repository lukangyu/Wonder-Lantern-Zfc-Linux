# Wonder Lantern Z fc for Linux

在 Ubuntu 上用自己的照片对比 **34 款胶片风格**，把选中的 LUT 导出到相机槽位，或剪一段声音作为快门音效。支持导入自定义 `.cube`、批量制作 YF4 和离线使用。

这是 [Wonder Lantern Z fc v2.8](https://github.com/WuYan-JH/Wonder-Lantern-Z-fc/releases/tag/v2.8) 的非官方 Linux 桌面适配。**不插卡也能完成下面的教程。** 在相机上使用导出的文件需要兼容的神灯环境，本工具不会刷写机身固件。

![Ubuntu 实际界面，左侧为原图，右侧为富士 CC 经典正片，拖动中线可对比同一区域](docs/images/preview.png)

[安装](#安装) · [导出照片风格](#导出照片风格) · [导入自定义色表](#导入自定义色表) · [制作快门声音](#制作快门声音) · [写入存储卡](#写入存储卡) · [常见问题](#常见问题)

## 安装

建议使用 Chrome 或 Chromium。在 Ubuntu 终端中运行以下命令。只有安装系统依赖时需要 `sudo`。

```bash
sudo apt install git python3 zenity xdg-utils util-linux ffmpeg
git clone https://github.com/lukangyu/Wonder-Lantern-Zfc-Linux.git
cd Wonder-Lantern-Zfc-Linux
./install.sh
./app.py
```

第一次安装会从上游下载 v2.8 的 macOS 压缩包，校验 SHA-256 后提取内嵌界面，在本地生成 Linux 版页面。整个过程无需 Mac，也不会运行 macOS 程序。安装完成后可以离线使用。

以后按 **Super** 键搜索 **Wonder Lantern Z fc** 即可启动。请保留项目目录，应用菜单入口会引用这里的文件。

<details>
<summary>已有压缩包，或安装时无法连接 GitHub？</summary>

先准备好项目源码和上述依赖，再从上游获取 [WonderLanternZfcTool-macOS-universal.zip](https://github.com/WuYan-JH/Wonder-Lantern-Z-fc/releases/download/v2.8/WonderLanternZfcTool-macOS-universal.zip)。无需解压。在项目目录运行以下命令，将路径换成自己的文件位置。

```bash
./install.sh "/path/to/WonderLanternZfcTool-macOS-universal.zip"
./app.py
```

如果校验失败，请确认下载的是 v2.8 对应的完整 ZIP。上游更换文件也会导致校验失败，此时请等待适配更新。

</details>

## 导出照片风格

下面用 **富士 NC 经典负片**和**富士 CC 经典正片**做一次双槽位导出。默认输出目录是 `~/Wonder-Zfc-Exports`。截图来自 Ubuntu 上的测试模式，所以图中的路径以 `/tmp/zfc-test-` 开头。

### 1. 选照片和预设

打开「照片 LUT」，点击「换自己的照片」选择一张本地照片。也可以直接用内置样片。

在「选择 LUT」里点击「清空」，再选「富士」，依次点击 **NC 经典负片** 和 **CC 经典正片**。卡片右上角的数字表示导出顺序。再次点击已选卡片会取消选择，所以导出前先看「已选」数量。

![富士分类中选中 NC 和 CC，编号 1、2 对应选取顺序](docs/images/presets.png)

### 2. 比较效果并选择格式

拖动预览图中间的分隔线，观察同一处肤色、天空或阴影的变化。点击 100%、75%、50% 或 25% 比较不同强度。**强度按钮只影响预览**，导出后请在机身上另设强度。

| 导出格式 | 用哪个预览 | 适合的场景 |
|---|---|---|
| 1 KiB Direct-ISP | 1 KiB 硬件模拟 | 优先考虑文件体积和拍摄响应 |
| 20 MiB NU20 | 3D LUT 预览 | 第一次试用，兼顾体积和颜色细节 |
| 64 MiB 完整表 | 3D LUT 预览 | 希望保留完整查表数据，卡上空间充足 |

硬件模拟只能近似呈现机身处理效果。建议用同一张照片在两种预览之间切换，再决定导出格式。

### 3. 选起始槽位并导出

在「写到哪里」选择 **20 MiB 非均匀表**，点击「本地输出目录」，选择起始槽位 **01**。检查目标范围为 **01–02**，再点击「导出到所选目录」。

![导出成功界面，01 和 02 槽位标为 20M，底部列出两份 YF4 的文件名与风格](docs/images/export.png)

点击「打开目录」，进入 `ZFC/LUT/`，检查以下两个文件。

| 文件 | 对应预设 |
|---|---|
| `LUT01.YF4` | 富士 NC 经典负片 |
| `LUT02.YF4` | 富士 CC 经典正片 |

每次最多选 16 款，从起始槽位连续写入。比如从 15 开始只剩 15、16 两个位置。已有文件会提示确认覆盖，途中取消会保留已完成的文件。

## 导入自定义色表

1. 在「选择 LUT」中切换到「.cube 文件」，点击或拖入标准 3D `.cube` 文件。支持每边 2 至 65 个采样点，不支持 1D LUT。
2. 等待界面显示网格大小和 RGB65 拟合结果。把「机身显示名」改成便于辨认的英文或数字，最多 31 个 ASCII 字符。
3. 回到预览区检查颜色，再选择格式和槽位。若已完成前面的教程，可以从 **03** 开始，保留前两款风格。

![导入示例文件 SoftWarm.cube 后，界面显示 17³ 网格和机身显示名 Soft Warm](docs/images/cube.png)

Linux 版使用上游网页内置的 JavaScript RGB65 拟合算法。自定义色表的硬件模拟效果可能与 macOS、Windows 桌面工具的 Go 实现略有不同。

## 制作快门声音

1. 切换到「快门声音」，点击内置示例 **2 双段快门**，也可以拖入 MP3、WAV、M4A、OGG 或 FLAC。
2. 点击「自动裁剪」去掉首尾静音。拖动波形选区两端调整起止位置，拖动选区内部可以整体移动。最长 **1.08 秒**。
3. 在「原声」与「试听 (8 kHz)」之间对比。若提示有削波，降低增益后再试听。可按需启用「归一化」和「防爆音」。
4. 选择「本地输出目录」，再选 **2.WAV**，点击「写入快门声音」。本例会生成 `SHUTTER/2.WAV`，格式为 8 kHz、单声道、16 位 PCM。

![深色主题下的快门声音编辑器，双段快门波形和 2.WAV 导出结果](docs/images/sound.png)

示例编号决定用哪段声音，槽位编号决定保存到哪里，两者可以不同。只用一个声音时可选根目录下的 `SHUTTER.WAV`。希望在机身上切换时，可分别写入 `SHUTTER/1.WAV` 至 `SHUTTER/4.WAV`。

## 写入存储卡

点击右上角齿轮，在「目标机身路径」确认选择了 **Nikon Z fc**。这里也可以切换深浅主题和中英文。选择 Z30 会把照片 LUT 的目标目录改为 `Z30/LUT/`。

![设置面板里的 Z fc 与 Z30 目录、主题和语言选项](docs/images/settings.png)

先备份卡中数据并确认 Ubuntu 已挂载存储卡，再选择一种方式。

- **复制已导出的文件**。从本地输出目录打开 `ZFC/LUT/` 和 `SHUTTER/`，只复制需要的文件到卡上同名目录，保留卡里已有的补丁、设置和其他槽位。
- **从工具直接导出**。点击「刷新盘符」选择存储卡，或点击「选择文件夹或 SD 卡…」手动选择**卡根目录**。不要选到 `ZFC/LUT/` 里，工具会自动创建子目录。核对窗口顶部的输出路径后再导出。

完成上述示例后，卡上新增的文件应当如下。

```text
SD 卡根目录/
├── ZFC/
│   └── LUT/
│       ├── LUT01.YF4
│       └── LUT02.YF4
└── SHUTTER/
    └── 2.WAV
```

点击「重新扫描」检查槽位。在 Ubuntu 文件管理器中安全弹出存储卡，再把卡插入已关机的相机。已安装兼容神灯环境的 Z fc 可从主菜单第 8 个标签页进入「照片 LUT」或「快门声音」，选择对应编号。机身端操作请参阅[上游使用说明](https://github.com/WuYan-JH/Wonder-Lantern-Z-fc#readme)。

## 常见问题

**启动后没有弹出窗口怎么办？**

在项目目录运行 `./app.py`，保持终端打开，用浏览器访问终端输出的 `http://127.0.0.1:端口`。每次启动端口可能不同。直接双击 `index.html` 无法使用 Linux 本地服务。

**导出成功，为什么卡里没有文件？**

先看窗口顶部的「输出到」。若指向 `~/Wonder-Zfc-Exports`，文件保存在电脑上。点击「打开目录」即可找到。识别到存储卡后仍需手动选中它。

**移动项目后，应用菜单打不开怎么办？**

在新目录重新运行 `./install.sh` 更新入口。已有本地 ZIP 时也可以使用上面的离线命令。

**如何卸载？**

关闭窗口，删除 `~/.local/share/applications/wonder-zfc.desktop` 和项目目录。偏好设置及独立浏览器配置分别位于 `~/.config/wonder-zfc` 和 `~/.local/share/wonder-zfc`。导出的文件保存在你选择的目录中。

## 测试与来源

在 Ubuntu 26.04 和 Chrome 下验证了三种 LUT 格式、16 槽批量导出、自定义 CUBE、M4A 导入和 WAV 输出。导出测试使用临时目录，尚未验证相机读卡、实拍色彩或机内音效播放。

```bash
python3 -m unittest -v
./app.py --test
```

第一条命令检查文件格式、路径和覆盖保护。第二条启动测试服务，默认使用临时目录并关闭设备枚举。请使用终端显示的地址，测试时不要手动选择真实存储卡。

本仓库提供 Linux 本地服务、桌面启动器、界面适配脚本与测试。以上截图来自实际运行的 Linux 版。界面、示例照片、音效及预设来自 [WuYan-JH / Wonder Lantern Z fc](https://github.com/WuYan-JH/Wonder-Lantern-Z-fc)，权利归各自作者。仓库不包含原版工具、生成网页、预设包或相机固件。
