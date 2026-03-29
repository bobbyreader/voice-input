#!/usr/bin/env python3
"""VoiceInput - 本地语音输入应用"""

import sys
import os

class VoiceInputApp:
    def __init__(self):
        self.state = "idle"
        self.config = self.load_config()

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
        while True:
            pass  # 保持运行

if __name__ == "__main__":
    app = VoiceInputApp()
    app.run()
