#!/usr/bin/env python3
"""悬浮状态窗口"""

import tkinter as tk
import threading


class StatusWindow:
    def __init__(self):
        self.root = None
        self.label = None
        self._setup_window()

    def _setup_window(self):
        self.root = tk.Tk()
        self.root.overrideredirect(True)  # 无边框
        self.root.attributes("-alpha", 0.9)
        self.root.attributes("-topmost", True)

        # 黑色背景
        self.root.configure(bg="black")

        # 尺寸和位置
        width, height = 280, 80
        screen_w = self.root.winfo_screenwidth()
        screen_h = self.root.winfo_screenheight()
        x = screen_w - width - 20
        y = screen_h - height - 20
        self.root.geometry(f"{width}x{height}+{x}+{y}")

        self.label = tk.Label(
            self.root,
            text="🎤 就绪",
            fg="white",
            bg="black",
            font=("Arial", 16)
        )
        self.label.pack(expand=True, fill="both", padx=20, pady=20)

    def show(self, status: str = "🎤 就绪"):
        """更新状态并显示窗口"""
        self.label.config(text=status)
        self.root.deiconify()

    def hide(self):
        self.root.withdraw()

    def start(self):
        """启动窗口主循环"""
        self.root.withdraw()
        t = threading.Thread(target=self.root.mainloop, daemon=True)
        t.start()