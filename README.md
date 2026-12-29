# MyHome

在 Windows 上以第一人称探索一栋两层住宅。从玄关出发，左边是客厅和餐桌，右边的木楼梯通往书房、主卧、娱乐室和阳台。楼层之间连续通行。门和灯都有近距离交互，进入庭院后也可以沿原路回家。

**0.2.0 新增降雪**。按 **F6** 开始下雪，想直接看铺满雪的庭院可以按 **F7**。站在玄关转身，对准入户门按 E 就能走进院子。

![雪中的门廊、庭院和暖色路灯](docs/images/snow.jpg)

![书房的双屏实木工作台、绿植和双面采光](docs/images/studio.jpg)

## 直接运行

**已经拿到 MyHome.exe** 时，双击即可。模型、材质和脚本都包含在这个 Windows x86_64 文件里。运行时无需网络、Blender、Python、Godot 编辑器或配套 PCK。首次启动时引擎可能需要编译着色器。发布文件未做代码签名。

**从 GitHub 获取源码** 时，仓库已经包含 106 份 GLB、49 张贴图、配套场景和 Windows 导出配置。可直接导入，不必先运行 Blender。源码仓库不跟踪构建缓存和 EXE。

1. 下载仓库 ZIP 后完整解压，或执行下面的命令。建议使用较短的路径，如 `D:\MyHome`。
2. 已有 Godot 4.6.1 标准版时，在项目管理器中导入根目录的 `project.godot`，等待资源导入后按 F5。也可以将编辑器加入 PATH 或设置 `GODOT_EXE`，然后双击 `Play.cmd`。
3. 没有安装工具时，在联网环境执行 `.\SetupTools.cmd -EngineOnly` 安装便携引擎，再双击 `Play.cmd`。要同时安装 Blender 和导出模板，双击 `SetupTools.cmd` 即可。工具放在项目内的 `tools/portable/`，不改系统 PATH。

```powershell
git clone https://github.com/LIKE9426334946/MyHome.git
cd MyHome
.\SetupTools.cmd -EngineOnly
.\Play.cmd
```

## 第一次进屋

| 操作 | 按键 |
| --- | --- |
| 前后左右移动、转动视角 | W A S D、鼠标 |
| 加速、跳跃 | 按住 Shift、按 Space |
| 开关房门、切换灯光 | 靠近并对准门、墙上开关或支持直控的灯具，出现提示时按 E |
| 暂停、设置、继续、退出 | Esc |
| 窗口和全屏切换 | F11 |
| 临时显示帧率 | F3 |
| 晴天与降雪之间切换 | F6 |
| 立即下雪并铺满庭院 | F7 |

站在门扇扫过的范围内时，门会暂停。退开一步便会继续转动。书房台灯、床头灯、落地灯和吊灯控制所在区域的灯光。楼梯上下各有一个开关，控制同一组灯。

玩家身高 1.75 米，视点高 1.65 米，步行 3 米/秒，奔跑 5 米/秒，默认视野 75°。设置中可调整视野、鼠标灵敏度、渲染比例、全局光照和环境光遮蔽。偏好保存在 `%APPDATA%\Godot\app_userdata\MyHome\preferences.cfg`。

## 雪中的家

每次普通启动都是晴天。按 **Esc** 打开“庭院天气”，可以选择“晴天”“下雪”或“立即积满”，同时查看积雪进度。游戏暂停时，雪花、脚印和积雪计时一起停止。天气与脚印只保留在本次游玩中。

| 从初雪到融雪 | 游戏内效果 |
| --- | --- |
| 下雪 | 约 90 秒从无雪到积满。裸露的草地先出现雪斑，随后铺满，树根和路边形成雪堆。石板路轮廓仍可辨认 |
| 立即积满 | 将庭院直接覆盖到约 12 厘米的参考厚度，填平已有脚印，继续下雪。各处实际视觉厚度会随遮挡和地形变化 |
| 踩雪 | 在庭院雪地上走动，回头向下看能看到鞋印。持续降雪时约 48 秒盖住旧脚印 |
| 转晴 | 雪花逐渐停下，日照恢复。满地的雪约 36 秒融完，途中再下雪会从剩余厚度继续 |

房间、门廊和阳台下方挡住落雪，露天的阳台外沿、栏杆、雨棚、屋顶、围墙和枝叶会覆雪。雪层和脚印属于视觉效果，沿用原有地面碰撞、行走速度和跳跃手感。暂时没有铲雪、打滑或堆雪人操作。

| 初雪时的庭院 | 客厅窗外 |
| --- | --- |
| ![初雪斑驳的草地](docs/images/first_snow.jpg) | ![客厅向外看雪](docs/images/winter_window.jpg) |
| 踩过石板路 | 下雪的书房 |
| ![走到庭院后回看脚印](docs/images/snow_tracks.jpg) | ![书桌和窗外覆雪的树](docs/images/winter_study.jpg) |

![MyHome 两层户型与开关位置](docs/plan.svg)

## 住宅实景

以下画面由 Godot 的 Windows Forward+ 渲染器在同一场景内截取，展示时隐藏了准星。点击图片可查看原图。

| 客厅 | 餐厅和咖啡角 |
| --- | --- |
| ![客厅](docs/images/lounge.jpg) | ![餐厅](docs/images/dining.jpg) |
| 厨房与中岛 | 玄关视角 |
| ![厨房](docs/images/kitchen.jpg) | ![玄关](docs/images/foyer.jpg) |
| 主卧 | 卫浴 |
| ![主卧](docs/images/bedroom.jpg) | ![卫浴](docs/images/vanity.jpg) |
| 书房藏书墙 | 娱乐室 |
| ![书柜](docs/images/library.jpg) | ![娱乐室](docs/images/cinema.jpg) |
| 木楼梯 | 二楼起居厅 |
| ![楼梯](docs/images/stairs.jpg) | ![起居厅](docs/images/atrium.jpg) |
| 阳台 | 住宅正面 |
| ![阳台](docs/images/terrace.jpg) | ![住宅外立面](docs/images/exterior.jpg) |

## 开发和导出

| 用途 | 本次验证环境 |
| --- | --- |
| 运行目标 | Windows 10/11 x86_64、支持 Vulkan 的显卡与驱动。实际测试系统为 Windows 11 |
| 引擎 | [Godot 4.6.1 stable，Windows x86_64 标准版](https://godotengine.org/download/archive/4.6.1-stable/)，GDScript、Forward+、Jolt Physics |
| 建模 | [Blender 4.5.6 LTS，Windows x64](https://download.blender.org/release/Blender4.5/)，使用内置 Python 和 NumPy |
| 导出 | Godot 4.6.1 stable 对应的普通版 Export Templates，预设 `Windows Desktop` |
| 脚本 | Windows PowerShell 5.1，联机准备工具时还要有 curl.exe |

### 已安装工具的电脑

目录不在 PATH 时，可在 PowerShell 中设置下面的变量，替换为本机的可执行文件路径。也可以新建 `tools/paths.local.json`，填入 `godot` 和 `blender` 两个字段，使用正斜线书写 Windows 文件路径。此文件不会被提交。

```powershell
$env:GODOT_EXE = 'D:\Tools\Godot_v4.6.1-stable_win64_console.exe'
$env:BLENDER_EXE = 'C:\Program Files\Blender Foundation\Blender 4.5\blender.exe'
.\Play.cmd
```

### 一键命令

在项目根目录执行。生成前先保存手工编辑的场景，关闭正在运行的游戏和正在导入资源的编辑器。

| 文件或命令 | 作用 |
| --- | --- |
| `Play.cmd` | 初始化导入并启动 |
| `GenerateModels.cmd` | 后台运行 Blender，重建贴图、GLB、碰撞、导览图及布局。检测到 Godot 后自动导入 |
| `GenerateModels.cmd -Assets task_chair` | 重新导出指定模型并刷新清单 |
| `Check.cmd` | 导入后运行晴天及厚雪通行、物理、菜单和天气周期测试 |
| `ExportWindows.cmd` | 生成 `build/MyHome.exe`，资源内嵌 |
| `MyHome.exe -- --benchmark --long` | 用导出程序运行 12 个机位的 1440p 帧时间测试 |
| `MyHome.exe -- --benchmark --long --snow-full` | 满雪状态下测试 12 个机位，另测雪地行走与脚印 |
| `MyHome.exe -- --snow` 或 `MyHome.exe -- --snow-full` | 启动后直接开始下雪或显示铺满雪的庭院 |

手动安装导出模板时，打开 Godot 编辑器的导出模板管理器，选择同版本的 `.tpz` 文件。再进入项目的导出窗口，使用仓库中的 `Windows Desktop` 预设。不要混用其他引擎版本的模板。

### 离线开发

完全离线的运行机只需 EXE。离线开发机可以复制已经准备好的 `tools/portable/`，或者在联网电脑下载以下三个原始文件，放在同一个缓存目录。脚本会先验证 SHA-512 或 SHA-256，缓存完全匹配时不发起下载。

- [Godot_v4.6.1-stable_win64.exe.zip](https://github.com/godotengine/godot-builds/releases/download/4.6.1-stable/Godot_v4.6.1-stable_win64.exe.zip)
- [Godot_v4.6.1-stable_export_templates.tpz](https://github.com/godotengine/godot-builds/releases/download/4.6.1-stable/Godot_v4.6.1-stable_export_templates.tpz)
- [blender-4.5.6-windows-x64.zip](https://download.blender.org/release/Blender4.5/blender-4.5.6-windows-x64.zip)

```powershell
.\SetupTools.cmd -Cache D:\MyHomeCache
.\GenerateModels.cmd
.\Check.cmd
.\ExportWindows.cmd
```

## 项目维护

- [开发说明](docs/开发说明.md) 介绍建筑尺寸、独立场景替换、门窗开口、灯光分组、脚本分工和新增房间的方法。
- [验收记录](docs/验收记录.md) 包含真实的性能数据、通行与碰撞测试步骤，以及尚未测试的环境。
- [第三方声明](THIRD_PARTY_NOTICES.txt) 包含 Godot 的许可信息。造型、材质纹理及显示屏图案均由本项目脚本生成。

本阶段可自由探索住宅和围合庭院。家具和电器主要作为陈设，目前没有坐下、开柜、操作电脑等生活模拟行为。存档恢复、宠物、其他天气及昼夜变化尚未实现。
