# 飞越杭电 · Blender HDU

![飞越杭电，南大门与校名塔](docs/images/flight.jpg)

用 Blender 程序化搭建杭州电子科技大学下沙校区，用一段连续航拍串起教学区、生活区和运动场。项目包含可编辑的三维模型、两条相机轨迹、地标标注、合成配乐和离线播放器。

**[打开模型文件](model/HDU_Xiasha.blend)　·　[构建与修改指南](docs/build.md)　·　[素材说明](assets/README.md)　·　[MIT 源码许可](LICENSE)**

## 先看校园

| 蓝图开场 | 三省问天 |
| --- | --- |
| ![校园蓝图逐层展开](docs/images/blueprint.jpg) | ![从中轴接近三省问天](docs/images/sculpture.jpg) |
| **图书馆** | **学生活动中心与东操场** |
| ![图书馆正面](docs/images/library.jpg) | ![学生活动中心与东操场](docs/images/track.jpg) |

全片 88 秒。第 4.5 秒从蓝图切入南门施工特写，随后连续飞行至全景收尾。相机从南大门进入，沿草坪飞向图书馆，从西侧绕到学林街，经过生活区和西北田径场，再从西侧球场横穿校园，沿东区小溪飞向东南角。

- 横屏与竖屏分别取景，正式输出为 1920 × 1080 和 1080 × 1920，均为 60 帧/秒。
- 29 个地标在首次重点展示时标注。播放器支持 20 个章节、画幅切换和同步俯视地图。
- 模型内置 180 名行人和 181 辆移动车辆，建筑升起与南门砖层均有动画。

## 直接打开模型

下载项目后，用 **Blender 5.2** 打开 `model/HDU_Xiasha.blend`。文件停在第 1701 帧，便于查看建成后的校园。回到第 1 帧播放建造过程，或跳到第 271 帧查看南大门。

默认相机为“横屏 · 16×9”。查看竖屏构图时将“竖屏 · 9×16”设为活动相机，并把输出改成 1080 × 1920。打开现成模型无需安装编译器、Node.js 或字体文件。

## 从源码构建

在 Windows 上用 PowerShell 7 进入项目根目录。仅重建模型需要 Blender 5.2 和可用的中文字体，执行以下命令。

```powershell
./build.ps1 -Target Model
```

生成双画幅视频还需 MinGW-w64 g++、OpenGL 4.5、FFmpeg、FFprobe、Node.js 和 ImageMagick 7。先用预览模式跑通流程。

```powershell
./build.ps1 -Target Preview
```

打开 `output/index.html` 即可本地播放。正式渲染使用 `./build.ps1 -Target Film`。两种模式均会覆盖 `output/` 内的同名结果，仓库内置模型保持原样。

| 想修改的内容 | 入口 |
| --- | --- |
| 建筑、树木、路网与动画 | [blender/campus.py](blender/campus.py) |
| 双画幅机位与镜头插值 | [flight/rail.txt](flight/rail.txt)、[blender/route.py](blender/route.py) |
| 标注、显示时间与章节 | [flight/landmarks.txt](flight/landmarks.txt)、[flight/flight.ffmeta](flight/flight.ffmeta) |
| 蓝图、光照、图签与编码 | [renderer](renderer/) |
| 音乐与音效 | [audio](audio/) |
| 本地播放器与小地图 | [viewer](viewer/) |
| 数据与模型校验 | [tests](tests/) |

## 关于模型和素材

这是独立制作的校园可视化项目。建筑尺寸与周边街区依据参考资料估算，适合校园展示，测绘与导航请以实际情况为准。Blender 中可以编辑模型和相机，最终光照、蓝图与动态标注由随附的 OpenGL 渲染器生成。

公开版使用普通 HDU 字标和程序合成音乐。原始实拍照片、地图截图、校徽图稿、字体文件和外部歌曲均未随项目分发。可选输入和版本差异见[素材说明](assets/README.md)。

## 许可

本项目源码采用 [MIT License](LICENSE)，包括 Blender 脚本、渲染器与着色器、航线配置、音频生成脚本、网页播放器和测试。

预制的 `model/HDU_Xiasha.blend` 与 `docs/images/` 中的渲染图未纳入上述源码许可。校名、标识、字体及用户自行提供的其他素材不随项目源码授权。本项目为非官方校园展示。
