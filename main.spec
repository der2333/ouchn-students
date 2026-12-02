# -*- mode: python ; coding: utf-8 -*-
"""PyInstaller 单文件打包配置（兼容 Windows 与 macOS）。

Playwright 自带的 PyInstaller hook 会自动收集驱动程序（Windows 为 node.exe + cli.js，
macOS 为 node + cli.js），**不包含任何浏览器内核**；本配置在其基础上进一步裁剪文档、
类型声明、Trace Viewer / HTML Report 前端与安装脚本等非运行时资源。
程序启动时直接调用本机已安装的 Google Chrome / Microsoft Edge。

构建（Windows / macOS 均在对应平台上执行）：
    uv run pyinstaller main.spec --clean --noconfirm
"""

import os
import sys

is_windows = sys.platform == "win32"

a = Analysis(
    ["main.py"],
    pathex=[],
    binaries=[],
    datas=[],
    hiddenimports=[],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[
        "tkinter",
        "_tkinter",
        "unittest",
        "pydoc",
        "doctest",
        "playwright.async_api",
    ],
    noarchive=False,
)

# 裁剪 Playwright 官方 hook 收集的非运行时资源（统一转为 "/" 以兼容 Windows 与 macOS）
_EXCLUDED_DATA_PREFIXES = (
    "playwright/driver/package/types/",
    "playwright/driver/package/bin/",
    "playwright/driver/package/lib/vite/",
)
_EXCLUDED_DATA_FILES = {
    "playwright/driver/package/api.json",
    "playwright/driver/package/protocol.yml",
}


def _keep_data(entry):
    dest = entry[0].replace("\\", "/")
    if dest in _EXCLUDED_DATA_FILES:
        return False
    if dest.startswith(_EXCLUDED_DATA_PREFIXES):
        return False
    if dest.startswith("playwright/") and dest.endswith(".d.ts"):
        return False
    return True


a.datas = [entry for entry in a.datas if _keep_data(entry)]

pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.datas,
    [],
    name="学生点课",
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,  # macOS 下 strip 可能破坏二进制签名，保持关闭
    upx=False,
    # 程序通过 print/input 与用户交互，必须保留控制台窗口
    console=True,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    # 版本信息仅 Windows 有效（减少杀毒软件误报）；macOS 下传 None 避免警告
    version=os.path.join(SPECPATH, "version_info.txt") if is_windows else None,
)
