#!/usr/bin/env python3
"""VoiceInput - 本地语音输入应用（简化版）

使用方法：
1. 运行 python main.py
2. 在菜单栏点击图标触发录音
3. 或者直接按 Enter 键触发录音
"""

import os
import sys
import yaml
import threading
import time
import tkinter as tk
from tkinter import ttk

from audio.recorder import AudioRecorder
from recognition.whisper_client import WhisperClient
from nlp.ollama_client import OllamaClient
from input.global_input import GlobalInput


class VoiceInputApp:
    def __init__(self):
        self.state = "idle"
        self.config = self.load_config()
        self._setup_components()
        self._setup_ui()

    def load_config(self):
        config_path = os.path.expanduser("~/.voice-input/config.yaml")
        if os.path.exists(config_path):
            with open(config_path) as f:
                return yaml.safe_load(f)
        return {
            "whisper_model": "medium",
            "ollama_model": "qwen3.5:9b",
            "ollama_host": "http://localhost:11434",
            "preview_timeout": 30,
        }

    def _setup_components(self):
        """初始化所有组件"""
        self.recorder = AudioRecorder("~/.voice-input")
        self.whisper = WhisperClient(self.config.get("whisper_model", "medium"))
        self.ollama = OllamaClient(
            self.config.get("ollama_host", "http://localhost:11434"),
            self.config.get("ollama_model", "qwen3.5:9b")
        )
        self.global_input = GlobalInput()

    def _setup_ui(self):
        """设置 UI"""
        self.root = tk.Tk()
        self.root.title("VoiceInput")
        self.root.geometry("400x300")

        # 状态显示
        self.status_label = tk.Label(self.root, text="🎤 就绪", font=("Arial", 24))
        self.status_label.pack(pady=20)

        # 提示
        self.hint_label = tk.Label(self.root, text="按 Enter 键开始录音\n或点击下方按钮", font=("Arial", 12))
        self.hint_label.pack(pady=10)

        # 录音按钮
        self.record_btn = tk.Button(
            self.root,
            text="🎤 开始录音 (Enter)",
            font=("Arial", 14),
            command=self._on_press
        )
        self.record_btn.pack(pady=20)

        # 预览文本框
        self.preview = tk.Text(self.root, height=6, width=45, font=("Arial", 11))
        self.preview.pack(pady=10)

        # 绑定 Enter 键
        self.root.bind('<Return>', lambda e: self._on_press())
        self.root.bind('<KP_Enter>', lambda e: self._on_press())

        # 绑定 Escape 取消
        self.root.bind('<Escape>', lambda e: self._on_cancel())

    def _on_press(self):
        """开始录音"""
        if self.state == "idle":
            self.state = "recording"
            self.status_label.config(text="🎤 录音中...")
            self.record_btn.config(state='disabled', text="录音中...")
            self.recorder.start_recording()

    def _on_release(self):
        """停止录音并处理"""
        if self.state == "recording":
            self.state = "processing"
            self.status_label.config(text="⚙️ 识别中...")
            audio_file = self.recorder.stop_recording()
            threading.Thread(target=self._process_audio, args=(audio_file,), daemon=True).start()

    def _process_audio(self, audio_file: str):
        """处理音频"""
        try:
            text = self.whisper.transcribe(audio_file)
            if not text:
                self._show_error("未检测到语音")
                return

            # 优化标点
            self.status_label.config(text="✏️ 优化文字...")
            text = self.ollama.punctuate(text)

            # 显示预览
            self.preview.delete("1.0", "end")
            self.preview.insert("1.0", text)
            self.state = "previewing"
            self.status_label.config(text="📝 预览 - 按 Enter 发送，Esc 取消")

        except Exception as e:
            self._show_error(f"错误: {str(e)[:30]}")

    def _show_error(self, msg: str):
        self.status_label.config(text=f"❌ {msg}")
        self.state = "idle"
        self.record_btn.config(state='normal', text="🎤 开始录音 (Enter)")

    def _on_cancel(self):
        """取消"""
        if self.state in ["previewing", "idle"]:
            self._reset()

    def _reset(self):
        """重置状态"""
        self.state = "idle"
        self.status_label.config(text="🎤 就绪")
        self.record_btn.config(state='normal', text="🎤 开始录音 (Enter)")
        self.preview.delete("1.0", "end")

    def _send_text(self):
        """发送文本"""
        text = self.preview.get("1.0", "end").strip()
        if text:
            self.status_label.config(text="📝 输入中...")
            self.global_input.input_text(text)
            self.status_label.config(text="✅ 已发送")
            time.sleep(1)
        self._reset()

    def run(self):
        """运行"""
        # 绑定发送键（在主循环中）
        self.root.bind('<Control-Return>', lambda e: self._send_text())
        self.root.mainloop()


if __name__ == "__main__":
    app = VoiceInputApp()
    app.run()
