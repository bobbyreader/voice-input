#!/usr/bin/env python3
"""全局输入模块 - 剪贴板+模拟粘贴"""

import pyperclip
import pyautogui
import time

class GlobalInput:
    def __init__(self):
        self._original_clipboard = None

    def save_clipboard(self):
        """保存当前剪贴板内容"""
        try:
            self._original_clipboard = pyperclip.paste()
        except:
            self._original_clipboard = ""

    def restore_clipboard(self):
        """恢复剪贴板内容"""
        if self._original_clipboard is not None:
            pyperclip.copy(self._original_clipboard)

    def input_text(self, text: str):
        """将文字输入到当前焦点应用

        Args:
            text: 要输入的文字
        """
        # 保存当前剪贴板
        self.save_clipboard()

        # 复制文本到剪贴板
        pyperclip.copy(text)
        time.sleep(0.1)

        # 模拟 Cmd+V 粘贴
        pyautogui.hotkey("command", "v")
        time.sleep(0.2)
