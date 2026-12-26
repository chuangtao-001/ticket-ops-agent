"""
演示截图脚本：用 Playwright 驱动系统 Edge，真实登录后截取各页面，留痕到 docs/。

用法：
    .venv/Scripts/python.exe scripts/capture_demo.py

依赖：playwright（pip install playwright），使用本机已安装的 Edge，无需下载浏览器。
"""
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT.parent / "docs"
DOCS.mkdir(exist_ok=True)

BASE = "http://localhost:5173"


def main():
    with sync_playwright() as p:
        # 用系统已安装的 Edge
        browser = p.chromium.launch(channel="msedge", headless=True)
        ctx = browser.new_context(viewport={"width": 1440, "height": 900})
        page = ctx.new_page()

        # 1) 登录页
        page.goto(f"{BASE}/login", wait_until="networkidle")
        page.screenshot(path=str(DOCS / "01-login.png"), full_page=True)
        print("saved 01-login.png")

        # 2) 登录（员工）
        page.fill("input[placeholder*='用户名'], input[type='text']", "employee")
        page.fill("input[placeholder*='密码'], input[type='password']", "123456")
        page.get_by_role("button", name="登录").click()
        page.wait_for_load_state("networkidle")
        page.wait_for_timeout(1500)
        page.screenshot(path=str(DOCS / "02-ticket-list.png"), full_page=True)
        print("saved 02-ticket-list.png")

        # 3) 工单详情（id=42 演示工单）
        page.goto(f"{BASE}/ticket/42", wait_until="networkidle")
        page.wait_for_timeout(1500)
        page.screenshot(path=str(DOCS / "03-ticket-detail.png"), full_page=True)
        print("saved 03-ticket-detail.png")

        # 4) 提交工单页
        page.goto(f"{BASE}/ticket/submit", wait_until="networkidle")
        page.wait_for_timeout(1000)
        page.screenshot(path=str(DOCS / "04-ticket-submit.png"), full_page=True)
        print("saved 04-ticket-submit.png")

        # 5) AI 助手
        page.goto(f"{BASE}/chat", wait_until="networkidle")
        page.wait_for_timeout(1000)
        page.screenshot(path=str(DOCS / "05-ai-chat.png"), full_page=True)
        print("saved 05-ai-chat.png")

        browser.close()


if __name__ == "__main__":
    main()
