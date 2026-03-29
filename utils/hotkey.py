#!/usr/bin/env python3
"""全局快捷键监听模块 - 使用 Tkinter 事件 + 轮询"""

import threading
import time


class GlobalHotkeyListener:
    """监听全局 Option+S 快捷键
    注意：需要窗口有焦点才能检测按键
    """

    def __init__(self, on_press, on_release):
        self.on_press = on_press
        self.on_release = on_release
        self.option_down = False
        self.s_down = False
        self.is_running = False
        self._thread = None
        self._use_events = True

    def _setup_tkinter_listener(self, root):
        """设置 Tkinter 事件监听"""
        self._root = root

        def on_key_down(event):
            # Option 键 (alt)
            if event.keysym == 'Alt_L' or event.keysym == 'Alt_R':
                self.option_down = True
                if self.s_down and self.on_press:
                    self.on_press()

            # S 键
            if event.keysym == 's' or event.keysym == 'S':
                self.s_down = True
                if self.option_down and self.on_press:
                    self.on_press()

        def on_key_up(event):
            if event.keysym == 'Alt_L' or event.keysym == 'Alt_R':
                self.option_down = False
                if self.on_release:
                    self.on_release()

            if event.keysym == 's' or event.keysym == 'S':
                self.s_down = False

        root.bind('<KeyPress>', on_key_down)
        root.bind('<KeyRelease>', on_key_up)

    def start(self):
        """启动监听"""
        if self.is_running:
            return
        self.is_running = True
        self._thread = threading.Thread(target=self._poll, daemon=True)
        self._thread.start()

    def _poll(self):
        """轮询方式检测修饰键（备用）"""
        while self.is_running:
            time.sleep(0.05)

    def stop(self):
        """停止监听"""
        if not self.is_running:
            return
        self.is_running = False
        if self._thread:
            self._thread.join(timeout=1)
            self._thread = None
