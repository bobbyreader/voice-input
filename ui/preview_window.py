#!/usr/bin/env python3
"""预览确认窗口"""

import tkinter as tk
import threading


class PreviewWindow:
    def __init__(self, on_confirm, on_cancel):
        self.on_confirm = on_confirm
        self.on_cancel = on_cancel
        self.root = None
        self.text_widget = None

    def _setup_window(self):
        self.root = tk.Tk()
        self.root.title("语音输入预览")
        self.root.attributes("-topmost", True)

        self.text_widget = tk.Text(self.root, height=8, width=60, font=("Arial", 12))
        self.text_widget.pack(padx=10, pady=10)

        btn_frame = tk.Frame(self.root)
        btn_frame.pack(pady=10)

        tk.Button(btn_frame, text="发送 (Enter)", command=self._confirm,
                  bg="green", fg="white", width=15).pack(side="left", padx=5)
        tk.Button(btn_frame, text="取消 (Esc)", command=self._cancel,
                  bg="red", fg="white", width=15).pack(side="left", padx=5)

        self.root.bind("<Return>", lambda e: self._confirm())
        self.root.bind("<Escape>", lambda e: self._cancel())

    def show(self, text: str):
        if not self.root:
            self._setup_window()

        self.text_widget.delete("1.0", "end")
        self.text_widget.insert("1.0", text)
        self.root.deiconify()
        self.root.focus_force()

    def _confirm(self):
        text = self.text_widget.get("1.0", "end").strip()
        self.root.withdraw()
        if self.on_confirm:
            self.on_confirm(text)

    def _cancel(self):
        self.root.withdraw()
        if self.on_cancel:
            self.on_cancel()

    def start(self):
        if not self.root:
            self._setup_window()
        t = threading.Thread(target=self.root.mainloop, daemon=True)
        t.start()