# PortableHub

PortableHub 是一个基于 `PySide6` 的便携软件启动器，用来集中管理本地 `exe` 工具，支持分类、搜索、收藏、图标展示和详情面板。

当前仓库已经预置了一批从 `D:\05_Tool` 手动扫描后写入的工具配置，并生成了对应图标。

## 界面预览

![PortableHub 主界面](assets/screenshots/portablehub-main-20260325.png)

## 功能

- 扫描后手动维护的本地软件列表
- 按分类、关键词筛选
- 收藏常用工具
- 展示软件图标、摘要和详细介绍
- 双击卡片直接启动目标 `exe`
- 打开软件所在目录
- 支持打包为 Windows 可执行程序

## 目录结构

```text
portable-hub/
├─ core/                核心逻辑，如配置、注册表、启动器
├─ gui/                 界面层
├─ models/              数据模型
├─ data/                运行时数据
│  ├─ apps.json         软件配置列表
│  ├─ config.json       应用配置
│  └─ icons/            软件图标
├─ sources/             预留源数据目录
├─ main.py              主入口
├─ PortableHub.pyw      无控制台启动入口
├─ PortableHub.bat      本地 Python 启动脚本
└─ build_exe.bat        一键打包脚本
```

## 环境要求

- Windows
- Python 3.13 或兼容版本
- `PySide6`

安装依赖：

```bash
pip install -r requirements.txt
```

## 本地运行

直接运行：

```bash
python main.py
```

或者双击：

- `PortableHub.pyw`
- `PortableHub.bat`

## 配置文件说明

### `data/apps.json`

保存软件列表。每个条目主要字段如下：

- `id`: 唯一标识
- `name`: 显示名称
- `exe_path`: 目标程序路径
- `working_dir`: 启动工作目录
- `args`: 启动参数
- `category`: 分类
- `tags`: 标签
- `favorite`: 是否收藏
- `summary`: 卡片摘要
- `description`: 详情介绍
- `icon`: 图标文件路径

### `data/config.json`

保存界面和运行设置：

- `theme`
- `library_dirs`
- `show_only_existing`

## 打包 EXE

先安装打包工具：

```bash
pip install pyinstaller
```

然后执行：

```bash
build_exe.bat
```

打包完成后输出目录为：

```text
dist/PortableHub/
├─ PortableHub.exe
├─ data/
└─ _internal/
```

说明：

- 当前是 `onedir` 打包，不是单文件模式
- 打包后的程序会以 `exe` 所在目录作为运行根目录
- `data` 目录会在打包后复制到 `dist/PortableHub/data`

## 当前数据来源

当前仓库内的工具条目主要来自：

- `D:\05_Tool`
- `D:\05_Tool\zip-tool`

这些条目已经补充了：

- 图标
- 分类
- 摘要
- 详细介绍

## 后续可扩展项

- 增加自动扫描目录并导入
- 增加导出 / 备份配置
- 增加自定义图标提取或覆盖
- 增加多来源软件库管理
- 增加安装包与便携版混合管理
