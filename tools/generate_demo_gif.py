#!/usr/bin/env python3
"""Generate an animated README demo GIF for ChannelDepot using deterministic demo data.

Uses Win32 PrintWindow (PW_RENDERFULLCONTENT) to capture only the Tkinter window itself
without grabbing the desktop or any other application windows.
"""

from __future__ import annotations

import ctypes
import sys
import tkinter as tk
from ctypes import wintypes
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import yt_fetch_gui  # noqa: E402

OUTPUT = ROOT / "docs" / "screenshots" / "demo.gif"
DEMO_DOWNLOAD_DIR = r"C:\Users\You\Downloads\yt_fetch"


class BITMAPINFOHEADER(ctypes.Structure):
    _fields_ = [
        ("biSize", wintypes.DWORD),
        ("biWidth", wintypes.LONG),
        ("biHeight", wintypes.LONG),
        ("biPlanes", wintypes.WORD),
        ("biBitCount", wintypes.WORD),
        ("biCompression", wintypes.DWORD),
        ("biSizeImage", wintypes.DWORD),
        ("biXPelsPerMeter", wintypes.LONG),
        ("biYPelsPerMeter", wintypes.LONG),
        ("biClrUsed", wintypes.DWORD),
        ("biClrImportant", wintypes.DWORD),
    ]


def _capture_hwnd(hwnd: int, target_width: int = 960) -> Image.Image:
    user32 = ctypes.windll.user32
    gdi32 = ctypes.windll.gdi32
    rect = wintypes.RECT()
    user32.GetWindowRect(hwnd, ctypes.byref(rect))
    w = rect.right - rect.left
    h = rect.bottom - rect.top

    hwnd_dc = user32.GetWindowDC(hwnd)
    mem_dc = gdi32.CreateCompatibleDC(hwnd_dc)
    bmp = gdi32.CreateCompatibleBitmap(hwnd_dc, w, h)
    old_obj = gdi32.SelectObject(mem_dc, bmp)
    # PW_RENDERFULLCONTENT = 2
    user32.PrintWindow(hwnd, mem_dc, 2)

    bmi = BITMAPINFOHEADER()
    bmi.biSize = ctypes.sizeof(BITMAPINFOHEADER)
    bmi.biWidth = w
    bmi.biHeight = -h  # top-down
    bmi.biPlanes = 1
    bmi.biBitCount = 32
    bmi.biCompression = 0  # BI_RGB

    buf = ctypes.create_string_buffer(w * h * 4)
    gdi32.GetDIBits(mem_dc, bmp, 0, h, buf, ctypes.byref(bmi), 0)

    gdi32.SelectObject(mem_dc, old_obj)
    gdi32.DeleteObject(bmp)
    gdi32.DeleteDC(mem_dc)
    user32.ReleaseDC(hwnd, hwnd_dc)

    img = Image.frombuffer("RGBA", (w, h), buf.raw, "raw", "BGRA", 0, 1).convert("RGB")
    if img.width > target_width:
        nh = int(img.height * (target_width / img.width))
        img = img.resize((target_width, nh), Image.Resampling.LANCZOS)
    return img


def generate(output_path: Path = OUTPUT) -> Path:
    root = tk.Tk()
    app = yt_fetch_gui.YtFetchGUI(root)
    app._set_language("en")
    root.geometry("1180x820+40+40")
    root.update_idletasks()
    root.update()
    hwnd = ctypes.windll.user32.GetParent(root.winfo_id()) or root.winfo_id()

    frames: list[Image.Image] = []
    durations: list[int] = []

    def snap(ms: int) -> None:
        root.update_idletasks()
        root.update()
        frames.append(_capture_hwnd(hwnd))
        durations.append(ms)

    # Frame 1: Initial empty form
    app.dir_var.set(DEMO_DOWNLOAD_DIR)
    snap(2000)

    # Frame 2: Channel and filters configured
    for k, v in {
        "channel": "@LinusTechTips",
        "count": "5",
        "quality": "720p",
        "retries": "3",
        "title_include": "build",
        "date_after": "20260101",
        "min_duration": "300",
        "sub_langs": "en,zh-Hant",
    }.items():
        app.vars[k].set(v)
    app.vars["write_subs"].set(True)
    snap(2400)

    # Frame 3: Fetching list & 33%
    app.status_var.set("Downloading…")
    app.progress_var.set(33.0)
    app.progress_text_var.set(app.t("progress_percent", percent=33.0))
    for line in [
        "14:32:01 - INFO - ChannelDepot (yt_fetch) batch archiver",
        "14:32:02 - INFO - Fetching Videos tab (Shorts excluded)",
        "14:32:04 - INFO - Found 30 unique videos; 2 already in archive, 3 needed",
        "14:32:05 - INFO - [1/28] Downloading (0/3 new): How We Built ...",
    ]:
        app._append_log(line)
    snap(2200)

    # Frame 4: 66% + first video done
    app.progress_var.set(66.0)
    app.progress_text_var.set(app.t("progress_percent", percent=66.0))
    app._append_log("14:32:31 - INFO - ✓ Done (1/3 new): How We Built [a1b2c3d4e5f].mp4")
    app._append_log("14:32:32 - INFO - [2/28] Downloading (1/3 new): The Fastest ...")
    item1 = {
        "title": "How We Built",
        "id": "a1b2c3d4e5f",
        "path": r"C:\Users\You\Downloads\yt_fetch\How We Built [a1b2c3d4e5f].mp4",
        "duration": 600,
    }
    app.current_downloaded = [item1]
    app._append_result(item1)
    snap(2200)

    # Frame 5: 100% finished
    app.progress_var.set(100.0)
    app.progress_text_var.set(app.t("progress_percent", percent=100.0))
    app.status_var.set(app.t("status_done", n=2))
    app._append_log("14:32:58 - INFO - ✓ Done (2/3 new): The Fastest [f6g7h8i9j0k].mp4")
    app._append_log("14:32:59 - INFO - Done. Saved 2 files. Support: https://ko-fi.com/SanHsien")
    item2 = {
        "title": "The Fastest",
        "id": "f6g7h8i9j0k",
        "path": r"C:\Users\You\Downloads\yt_fetch\The Fastest [f6g7h8i9j0k].mp4",
        "duration": 420,
    }
    app.current_downloaded.append(item2)
    app._append_result(item2)
    snap(3200)

    root.destroy()

    output_path.parent.mkdir(parents=True, exist_ok=True)
    pal_frames = [f.quantize(colors=128, method=Image.Quantize.MEDIANCUT) for f in frames]
    pal_frames[0].save(
        output_path,
        save_all=True,
        append_images=pal_frames[1:],
        duration=durations,
        loop=0,
        optimize=True,
    )
    print(
        f"Wrote {output_path} ({output_path.stat().st_size // 1024} KB, {len(frames)} frames, {sum(durations) / 1000:.1f}s)"
    )
    return output_path


if __name__ == "__main__":
    generate()
