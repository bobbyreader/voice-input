#!/usr/bin/env python3
"""VoiceInput UI 管理器 - 单个 Tkinter 实例"""

import tkinter as tk
from tkinter import ttk


class UIManager:
    """管理所有 UI 窗口 - 使用单个 Tkinter 实例"""

    def __init__(self, on_confirm, on_cancel):
        self.on_confirm = on_confirm
        self.on_cancel = on_cancel
        self.root = None
        self.status_label = None
        self.preview_text = None
        self.preview_window = None
        self._setup()

    def _setup(self):
        """设置主窗口"""
        self.root = tk.Tk()
        self.root.withdraw()  # 隐藏主窗口
        self._create_status_window()
        self._create_preview_window()

    def _create_status_window(self):
        """创建悬浮状态窗口"""
        self.status_window = tk.Toplevel(self.root)
        self.status_window.overrideredirect(True)
        self.status_window.attributes("-alpha", 0.9)
        self.status_window.attributes("-topmost", True)

        # 黑色背景
        self.status_window.configure(bg="black")

        # 尺寸和位置
        width, height = 280, 80
        screen_w = self.status_window.winfo_screenwidth()
        screen_h = self.status_window.winfo_screenheight()
        x = screen_w - width - 20
        y = screen_h - height - 20
        self.status_window.geometry(f"{width}x{height}+{x}+{y}")

        self.status_label = tk.Label(
            self.status_window,
            text="🎤 就绪",
            fg="white",
            bg="black",
            font=("Arial", 16)
        )
        self.status_label.pack(expand=True, fill="both", padx=20, pady=20)

        # 点击关闭
        self.status_window.bind("<Button-1>", lambda e: self.hide_status())

    def _create_preview_window(self):
        """创建预览确认窗口"""
        self.preview_window = tk.Toplevel(self.root)
        self.preview_window.title("语音输入预览")
        self.preview_window.attributes("-topmost", True)
        self.preview_window.withdraw()

        # 文本框
        self.preview_text = tk.Text(self.preview_window, height=8, width=60, font=("Arial", 12))
        self.preview_text.pack(padx=10, pady=10)

        # 按钮
        btn_frame = tk.Frame(self.preview_window)
        btn_frame.pack(pady=10)

        tk.Button(btn_frame, text="发送 (Enter)", command=self._on_confirm,
                  bg="green", fg="white", width=15).pack(side="left", padx=5)
        tk.Button(btn_frame, text="取消 (Esc)", command=self._on_cancel,
                  bg="red", fg="white", width=15).pack(side="left", padx=5)

        # 快捷键
        self.preview_window.bind("<Return>", lambda e: self._on_confirm())
        self.preview_window.bind("<Escape>", lambda e: self._on_cancel())

    def show_status(self, text: str):
        """显示状态窗口"""
        self.status_label.config(text=text)
        self.status_window.deiconify()

    def hide_status(self):
        self.status_window.withdraw()

    def show_preview(self, text: str):
        """显示预览窗口"""
        self.preview_text.delete("1.0", "end")
        self.preview_text.insert("1.0", text)
        self.preview_window.deiconify()
        self.preview_window.focus_force()

    def hide_preview(self):
        self.preview_window.withdraw()

    def _on_confirm(self):
        text = self.preview_text.get("1.0", "end").strip()
        self.hide_preview()
        if self.on_confirm:
            self.on_confirm(text)

    def _on_cancel(self):
        self.hide_preview()
        if self.on_cancel:
            self.on_cancel()

    def run(self):
        """运行 UI 主循环"""
        self.root.mainloop()
