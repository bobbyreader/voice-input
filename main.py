#!/usr/bin/env python3
"""VoiceInput - 本地语音输入应用"""

import os
import sys
import yaml
import threading
import time

from audio.recorder import AudioRecorder
from recognition.whisper_client import WhisperClient
from nlp.ollama_client import OllamaClient
from ui.status_window import StatusWindow
from ui.preview_window import PreviewWindow
from input.global_input import GlobalInput
from utils.hotkey import GlobalHotkeyListener


class VoiceInputApp:
    def __init__(self):
        self.state = "idle"
        self.config = self.load_config()
        self._setup_components()
        self._setup_hotkey()

    def load_config(self):
        config_path = os.path.expanduser("~/.voice-input/config.yaml")
        if os.path.exists(config_path):
            with open(config_path) as f:
                return yaml.safe_load(f)
        return {
            "hotkey": "Option+S",
            "whisper_model": "medium",
            "ollama_model": "qwen3.5",
            "ollama_host": "http://localhost:11434",
            "preview_timeout": 30,
        }

    def _setup_components(self):
        """初始化所有组件"""
        self.recorder = AudioRecorder(self.config.get("audio_temp_dir", "~/.voice-input"))
        self.whisper = WhisperClient(self.config.get("whisper_model", "medium"))
        self.ollama = OllamaClient(
            self.config.get("ollama_host", "http://localhost:11434"),
            self.config.get("ollama_model", "qwen3.5")
        )
        self.status_window = StatusWindow()
        self.preview_window = PreviewWindow(on_confirm=self._on_confirm, on_cancel=self._on_cancel)
        self.global_input = GlobalInput()

        # 启动 UI 窗口
        self.status_window.start()
        self.preview_window.start()

    def _setup_hotkey(self):
        """设置全局快捷键"""
        self.hotkey = GlobalHotkeyListener(
            on_press=self._on_press,
            on_release=self._on_release
        )
        self.hotkey.start()

    def _on_press(self):
        """热键按下：开始录音"""
        if self.state == "idle":
            self.state = "recording"
            self.status_window.show("🎤 录音中...")
            self.recorder.start_recording()

    def _on_release(self):
        """热键松开：停止录音并处理"""
        if self.state == "recording":
            self.state = "processing"
            self.status_window.show("⚙️ 识别中...")
            audio_file = self.recorder.stop_recording()

            # 在后台线程处理
            threading.Thread(target=self._process_audio, args=(audio_file,), daemon=True).start()

    def _process_audio(self, audio_file: str):
        """处理音频：识别 + 优化"""
        try:
            # Whisper 识别
            text = self.whisper.transcribe(audio_file)
            if not text:
                self.status_window.show("❌ 未检测到语音")
                time.sleep(2)
                self.state = "idle"
                return

            # Ollama 标点优化
            self.status_window.show("✏️ 优化文字...")
            text = self.ollama.punctuate(text)

            # 显示预览窗口
            self.state = "previewing"
            self.preview_window.show(text)

        except Exception as e:
            print(f"处理失败: {e}")
            self.status_window.show(f"❌ 错误: {str(e)[:20]}")
            time.sleep(3)
            self.state = "idle"

    def _on_confirm(self, text: str):
        """用户确认发送"""
        self.state = "sending"
        self.status_window.show("📝 输入中...")
        self.global_input.input_text(text)
        self.status_window.show("✅ 已发送")
        time.sleep(1)
        self.state = "idle"

    def _on_cancel(self):
        """用户取消"""
        self.state = "idle"
        self.status_window.show("❌ 已取消")
        time.sleep(1)

    def run(self):
        print("VoiceInput 已启动")
        print(f"快捷键: {self.config['hotkey']}")
        print("按 Ctrl+C 退出")

        try:
            while True:
                time.sleep(0.1)
        except KeyboardInterrupt:
            print("\n退出...")
            self.hotkey.stop()
            sys.exit(0)


if __name__ == "__main__":
    app = VoiceInputApp()
    app.run()
