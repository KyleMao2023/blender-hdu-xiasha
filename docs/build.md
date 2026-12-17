# 构建与修改指南

[返回项目首页](../README.md) · [本地素材](../assets/README.md)

## 环境

现有构建脚本面向 Windows，渲染器使用 Win32、WGL 和 GDI。运行时在 PowerShell 7 中进入仓库根目录。建模脚本由 Blender 内置 Python 执行，使用随附的 bpy、mathutils 和 NumPy，无需另装 Python。

| 目标 | 依赖 | 主要输出 |
| --- | --- | --- |
| `Model`（默认） | Blender 5.2、中文字体 | `output/HDU_Xiasha.blend` 与模型检查日志 |
| `Audio` | Node.js、FFmpeg、FFprobe | `output/HDU_Mix.flac` |
| `Preview` | 上述全部、MinGW-w64 g++、OpenGL 4.5、ImageMagick 7 | 640 × 360 与 360 × 640，15 帧/秒，88 秒 |
| `Film` | 同 Preview | 1920 × 1080 与 1080 × 1920，60 帧/秒，88 秒 |

FFmpeg 需要支持 libx264 和 AAC。g++ 需要 C++17 及 Windows OpenGL 头文件。建模优先使用微软雅黑、华文行楷与华文楷体，缺少部分字体时会尝试其他中文字体。图签由 GDI 以 Microsoft YaHei 和 Bahnschrift 排版。字体替换可能改变字宽。

## 操作

```powershell
# 默认生成建成状态的模型，并检查两条飞行轨迹
./build.ps1

# 指定安装路径与 Blender 线程数
./build.ps1 -Blender 'C:\Program Files\Blender Foundation\Blender 5.2\blender.exe' -Threads 8

# 快速预览，两种画幅和章节均完整
./build.ps1 -Target Preview

# 正式视频，使用合成配乐
./build.ps1 -Target Film

# 只听原有音效
./build.ps1 -Target Audio -Music Effects
```

请确保命令行工具位于 PATH，或通过 `-Blender` 指定可执行文件。完成视频构建后直接打开 `output/index.html`。分发本地播放器时，将 HTML、guide.js、campus.jpg、两张封面、两份 MP4 和模型保存在同一目录。若要单独播放成片，只需 MP4。

仓库中的 `model/HDU_Xiasha.blend` 是公开版快照。构建时会从脚本重新生成场景，保存在 `output/` 中。在 Blender 中手动修改模型后请单独另存。要把修改带入自定义渲染器，需同步修改建模脚本及导出步骤。脚本不会自动读取手动编辑过的 .blend。

## 从哪个文件改起

1. **校园布局**　[blender/campus.py](../blender/campus.py) 以米为单位，X 向东、Y 向北、Z 向上。按中文建筑名称定位对应的建模块。文字在建模时转为网格。场景的顶点、材质、相机和运动矩阵经 [blender/export.py](../blender/export.py) 等写入 `work/`。
2. **航线**　[flight/rail.txt](../flight/rail.txt) 每行 13 列。第 1 列为秒数，其后各 6 列分别为横屏与竖屏的 X、Y、Z、偏航角、俯角、焦距。偏航角从正北顺时针计算，向下俯角为正，单位为度。焦距以毫米计。第 4.5 秒的重复记录表示一次切镜。[blender/route.py](../blender/route.py) 分段插值并平滑转向。
3. **图签**　[flight/landmarks.txt](../flight/landmarks.txt) 依次记录开始秒、结束秒、目标 XYZ、横屏标签中心 XY、竖屏标签中心 XY 和三段文字。屏幕坐标以左上角为原点，按画幅归一化。文字格式为 `主标|副标|英文分类`。引线指向三维目标。
4. **章节**　[flight/flight.ffmeta](../flight/flight.ffmeta) 统一管理 MP4、Blender 时间标记和网页章节。修改后用 [viewer/guide.cjs](../viewer/guide.cjs) 重新生成播放器数据和辅助字幕，完整构建会自动运行此步骤。
5. **渲染**　[renderer/render.cpp](../renderer/render.cpp) 负责离屏绘制和编码，着色器位于 [renderer/shaders](../renderer/shaders/)，[renderer/titles.hpp](../renderer/titles.hpp) 负责图签与标题。正式模式对每个输出像素进行 3 × 3 采样，预览模式每 4 帧取 1 帧并使用单采样。
6. **声音**　[audio/score.cjs](../audio/score.cjs) 生成合成配乐和音效，[audio/mix.ps1](../audio/mix.ps1) 生成混音。自备音乐请参见[本地素材](../assets/README.md)。

## 检查

```powershell
node --test tests/flight.test.cjs
```

数据测试只依赖 Node.js，检查章节连续性、标注、相机参数和文档链接。模型构建会重新打开工程，执行 [tests/verify_scene.py](../tests/verify_scene.py)，检查模型引用、两条相机、人物车辆、标注投影和相机净距。预览与正式模式还会对两条视频进行完整解码。

| 文件 | 排查内容 |
| --- | --- |
| `work/build.log` | 字体、标牌输入或 Blender 脚本错误 |
| `work/qa.log` | 机位、标注是否超出画幅、潜在遮挡 |
| `work/Wide.log`、`work/Phone.log` | 显卡、着色器、渲染进度与编码错误 |

当前模板固定为 88 秒、29 组标注和 20 章。改变总时长或地标数量时，需同步更新相机、建模动画、音轨、图签、播放器、构建校验和测试。预览和正式模式都会覆盖此前生成的同名文件。
