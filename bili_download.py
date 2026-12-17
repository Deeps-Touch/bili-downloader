#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""B 站视频下载器 —— 自动选择公开可见的最高画质（分辨率 > 帧率 > 码率）。

双击同目录下的「B站视频下载.bat」即可运行，不需要联网调用任何 AI。
"""

import subprocess
import sys
from pathlib import Path


def ensure_ytdlp() -> None:
    """确保 yt-dlp 可用，缺失时自动安装。"""
    try:
        subprocess.run(
            [sys.executable, "-m", "yt_dlp", "--version"],
            check=True,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
    except subprocess.CalledProcessError:
        print("首次运行：正在安装 yt-dlp，请稍候 ...")
        subprocess.run(
            [sys.executable, "-m", "pip", "install", "-U", "yt-dlp"],
            check=True,
        )


def main() -> None:
    ensure_ytdlp()

    out_dir = Path(__file__).resolve().parent / "下载"
    out_dir.mkdir(exist_ok=True)

    print("=" * 64)
    print("B 站视频下载器（最高画质）")
    print(f"下载目录：{out_dir}")
    print("输入视频链接后回车即可下载；输入 q 退出。")
    print("=" * 64)

    use_cookie = input("是否使用浏览器登录态以下载大会员画质？[y/N]：").strip().lower() == "y"
    browser = ""
    if use_cookie:
        browser = input("浏览器（edge / chrome / firefox，默认 edge）：").strip().lower() or "edge"

    while True:
        url = input("\n请输入 B 站视频链接：").strip()
        if not url:
            continue
        if url.lower() in ("q", "quit", "exit"):
            break

        cmd = [
            sys.executable, "-m", "yt_dlp",
            "-f", "bv+ba/b",                 # 最高画质视频 + 最高音质音频
            "-S", "res,fps,br",              # 同分辨率下按码率优先，避免误选低码率 AV1
            "--merge-output-format", "mp4",  # 合并为 MP4
            "--no-playlist",                 # 只下当前视频，不抓整个合集
            "-o", str(out_dir / "%(title)s.%(ext)s"),
        ]
        if browser:
            cmd += ["--cookies-from-browser", browser]

        cmd.append(url)
        print("开始下载 ...")
        try:
            subprocess.run(cmd, check=True)
            print("下载完成。")
        except subprocess.CalledProcessError:
            print("下载失败，请检查链接、网络或登录态。")

    print("\n已退出。按回车关闭窗口。")
    input()


if __name__ == "__main__":
    main()
