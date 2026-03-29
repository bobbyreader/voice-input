#!/usr/bin/env python3
"""VoiceInput - 本地语音输入应用"""

import sys
import os
from utils.hotkey import GlobalHotkeyListener

class VoiceInputApp:
    def __init__(self):
        self.state = "idle"
        self.config = self.load_config()
        self.hotkey_listener = None

    def _on_hotkey_press(self):
        """快捷键按下回调"""
        print("[热键] 按下")
        self.state = "recording"

    def _on_hotkey_release(self):
        """快捷键释放回调"""
        print("[热键] 释放")
        self.state = "idle"

    def _setup_hotkey(self):
        """设置全局快捷键监听"""
        self.hotkey_listener = GlobalHotkeyListener(
            on_press=self._on_hotkey_press,
            on_release=self._on_hotkey_release
        )
        self.hotkey_listener.start()

    def load_config(self):
        import yaml
        config_path = os.path.expanduser("~/.voice-input/config.yaml")
        if os.path.exists(config_path):
            with open(config_path) as f:
                return yaml.safe_load(f)
        # 默认配置
        return {
            "hotkey": "Option+S",
            "whisper_model": "medium",
            "ollama_model": "qwen3.5",
            "ollama_host": "http://localhost:11434",
            "preview_timeout": 30,
        }

    def run(self):
        print("VoiceInput 已启动，按 Option+S 开始语音输入")
        self.state = "idle"
        self._setup_hotkey()
        while True:
            pass  # 保持运行

if __name__ == "__main__":
    app = VoiceInputApp()
    app.run()
