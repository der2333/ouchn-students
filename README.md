# OUCHN 学习平台自动登录工具

自动化登录国家开放大学(ouchn.cn)学习平台，遍历学生课程并模拟学习活动。

## 功能特点

- 读取学生账号文件（Excel `.xlsx` 或 `.csv`）批量登录
- 使用 Playwright 浏览器自动化
- 直接调用本机已安装的 Chrome / Edge，无需下载内置浏览器内核
- 自动遍历课程并触发学习活动
- 支持专升本学生切换
- 反检测措施（隐藏 webdriver 属性）

## 项目结构

```
ouchn-students/
├── main.py              # 主程序入口
├── students.py          # 读取学生账号（xlsx / csv）
├── browser_launcher.py  # 启动本机 Chrome / Edge
├── student_login.py     # 学生登录模块
├── process_course.py    # 课程处理模块
├── init_page.py         # 页面初始化（反检测脚本）
├── slider_validation.py # 滑块验证（已禁用）
├── main.spec            # PyInstaller 打包配置
├── version_info.txt     # 打包用版本信息
├── 学生账号.xlsx / .csv  # 学生账号数据（二选一，同时存在时用 xlsx）
└── pyproject.toml       # 项目依赖
```

## 依赖

- Python 3.14（由 `.python-version` 固定，uv 自动安装）
- playwright
- openpyxl（读取 xlsx）
- pyinstaller（开发/打包依赖，位于 `dev` 依赖组）

运行前提：本机已安装 Google Chrome 或 Microsoft Edge（程序优先使用 Chrome，不可用时回退 Edge）。

## 使用方法

### 1. 配置账号

在程序所在目录放一个 `学生账号.xlsx` 或 `学生账号.csv`，两者同时存在时优先使用 xlsx。

**xlsx 格式**：第一个工作表的 A 列学号、B 列密码，首行表头可有可无：

| 学号 | 密码 |
| --- | --- |
| 20230001 | password123 |
| 20230002 | password456 |

**csv 格式**：

```
学号,密码
20230001,password123
```

说明：

- 表头行（`学号` / `密码` / `name` / `password` 等）会自动识别并跳过，没有表头也能正常读取
- 学号、密码的首尾空格会自动去掉
- 学号或密码为空的行会被跳过，并在控制台提示跳过了多少行
- xlsx 中按数字保存的学号会按整数读取，不会出现 `20230001.0`
- csv 支持 UTF-8（含 BOM）与 ANSI(GBK) 编码

### 2. 安装依赖

```bash
uv sync
```

> 项目通过 `.python-version` 固定使用 Python 3.14，首次 `uv sync` 会自动下载 3.14 解释器与依赖。
> 无需执行 `playwright install`：程序使用本机浏览器，不下载 Playwright 内置浏览器。

### 3. 运行

```bash
uv run python main.py
```

## 打包

使用 PyInstaller 单文件打包，支持 Windows 与 macOS，产物中**不含浏览器内核**。

> PyInstaller 不支持跨平台交叉编译：Windows 包需在 Windows 上执行打包，macOS 包需在 macOS 上执行打包（且与本机 CPU 架构一致，如 Apple Silicon 为 `arm64`）。

在目标平台执行相同命令：

```bash
uv run pyinstaller main.spec --clean --noconfirm
```

产物位置：

- **Windows**：`dist/学生点课.exe`
- **macOS**：`dist/学生点课`（单文件可执行程序，双击会在终端中运行）

配置说明：

- `main.spec`：仅收集 Playwright 运行时驱动（`node` / `node.exe` + `cli.js` 及核心库），裁剪了文档、类型声明、Trace Viewer 前端等非运行时资源，不包含任何浏览器；`openpyxl` 由导入分析自动打包
- `version_info.txt`：仅在 Windows 打包时生效，写入产品名、公司名、版本号等文件属性，减少杀毒软件误报
- 程序通过 `print` / `input` 与用户交互，因此保留控制台窗口（`console=True`）

macOS 分发提示：

- 未经 Apple 公证的可执行文件传到其他 Mac 后可能被 Gatekeeper 拦截，首次运行可右键点击选择“打开”，或在终端执行：
  ```bash
  xattr -dr com.apple.quarantine ./学生点课
  ```

## 注意事项

- 学生账号文件放在可执行文件 / `main.py` 所在目录；该目录没有时也会查找当前工作目录
- 程序优先启动本机 Chrome，未安装时自动回退到 Edge；两者都不存在时会提示先安装
- 浏览器以无头模式在后台运行，不会弹出浏览器窗口
- 启动时使用临时用户配置目录，不会读取或修改你日常浏览器的书签、密码与登录状态
- 不限制登录次数与登录天数
- 滑块验证功能已注释（可直接启用）
- 请确保账号密码正确，避免锁定
- 打包前建议先用 `python main.py` 本地测试运行
