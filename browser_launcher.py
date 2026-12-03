"""启动本机已安装的浏览器（不使用打包内置的 Chromium）。

程序运行时依次尝试本机的 Google Chrome、Microsoft Edge，
任一可用即用其启动。因此打包产物中不需要包含浏览器内核，
用户也无需执行 ``playwright install``。
"""

import sys

from playwright.sync_api import Browser, Playwright
from playwright.sync_api import Error as PlaywrightError

# 依次尝试的浏览器通道：优先 Chrome，不可用时回退 Edge
BROWSER_CHANNELS: list[tuple[str, str]] = [
    ("chrome", "Google Chrome"),
    ("msedge", "Microsoft Edge"),
]

# 启动参数（反自动化检测）
LAUNCH_ARGS: list[str] = [
    "--disable-blink-features=AutomationControlled",
]


def _short_error(exc: Exception) -> str:
    """压缩异常信息为单行短文本，便于在提示中展示。"""
    return " ".join(str(exc).split())[:200]


def build_desktop_user_agent(browser: Browser) -> str:
    """根据当前系统与浏览器版本构造常规桌面端 User-Agent（避免出现 HeadlessChrome）。"""
    if sys.platform == "darwin":
        platform_token = "Macintosh; Intel Mac OS X 10_15_7"
    elif sys.platform == "win32":
        platform_token = "Windows NT 10.0; Win64; x64"
    else:
        platform_token = "X11; Linux x86_64"
    return (
        f"Mozilla/5.0 ({platform_token}) AppleWebKit/537.36 "
        f"(KHTML, like Gecko) Chrome/{browser.version} Safari/537.36"
    )


def launch_local_browser(playwright: Playwright, headless: bool = True) -> Browser:
    """启动本机 Chrome / Edge 并返回 Browser 实例（默认无头模式）。

    按 :data:`BROWSER_CHANNELS` 的顺序依次尝试，全部失败时抛出 RuntimeError，
    异常信息中包含每种浏览器的失败原因，便于用户排查。
    """
    failures: list[str] = []
    for channel, label in BROWSER_CHANNELS:
        try:
            browser = playwright.chromium.launch(
                channel=channel,
                headless=headless,
                args=LAUNCH_ARGS,
            )
        except (PlaywrightError, OSError) as exc:  # 未安装或启动失败，继续尝试下一个
            failures.append(f"  - {label}：{_short_error(exc)}")
            continue
        mode = "无头模式" if headless else "窗口模式"
        print(f"已启动本机 {label}（版本 {browser.version}，{mode}）")
        return browser

    reason = "\n".join(failures)
    raise RuntimeError(
        "未能启动浏览器：请先在本机安装 Google Chrome 或 Microsoft Edge。\n"
        f"尝试结果：\n{reason}"
    )
