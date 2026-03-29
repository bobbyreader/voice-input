#!/usr/bin/env python3
"""VoiceInput 菜单栏版

运行后会在菜单栏显示图标，点击开始录音，录音时长可调
"""

import os
import sys
import yaml
import threading
import time

try:
    import rumps
except ImportError:
    print("需要安装 rumps: pip install rumps")
    sys.exit(1)

from audio.recorder import AudioRecorder
from recognition.whisper_client import WhisperClient
from nlp.ollama_client import OllamaClient
from input.global_input import GlobalInput


class VoiceInputApp(rumps.App):
    def __init__(self):
        super().__init__("🎤")
        self.state = "idle"
        self.recording_timer = None
        self.config = self.load_config()
        self._setup_components()

    def load_config(self):
        config_path = os.path.expanduser("~/.voice-input/config.yaml")
        if os.path.exists(config_path):
            with open(config_path) as f:
                return yaml.safe_load(f)
        return {
            "whisper_model": "medium",
            "ollama_model": "qwen3.5:9b",
            "ollama_host": "http://localhost:11434",
        }

    def _setup_components(self):
        self.recorder = AudioRecorder("~/.voice-input")
        self.whisper = WhisperClient(self.config.get("whisper_model", "medium"))
        self.ollama = OllamaClient(
            self.config.get("ollama_host", "http://localhost:11434"),
            self.config.get("ollama_model", "qwen3.5:9b")
        )
        self.global_input = GlobalInput()

    @rumps.clicked("🎤 开始录音")
    def start_recording(self, sender):
        if self.state == "idle":
            self.state = "recording"
            self.title = "🔴"
            self.recorder.start_recording()
            # 显示提示
            rumps.notification("VoiceInput", "录音中...", "说话完成后将自动停止")

    @rumps.clicked("⏹ 停止录音")
    def stop_recording(self, sender):
        if self.state == "recording":
            self.state = "processing"
            self.title = "⚙️"
            self.recorder.stop_recording()
            threading.Thread(target=self._process_audio, daemon=True).start()

    @rumps.clicked("❌ 退出")
    def quit_app(self, sender):
        rumps.quit_application()

    def _process_audio(self):
        try:
            audio_file = self.recorder.stop_recording()
            print(f"录音文件: {audio_file}")
            text = self.whisper.transcribe(audio_file)
            print(f"识别结果: {repr(text)}")

            if not text:
                self._show_error("未检测到语音")
                return

            # 标点优化（如果小模型可用）
            try:
                print("开始标点优化...")
                text = self.ollama.punctuate(text)
                print(f"标点结果: {repr(text)}")
            except Exception as e:
                print(f"标点优化失败，使用原文: {e}")

            # 发送文本
            self.title = "📝"
            print("开始发送...")
            self.global_input.input_text(text)
            self.title = "✅"
            time.sleep(1)
            self.title = "🎤"
            self.state = "idle"
            print("完成!")

        except Exception as e:
            print(f"错误: {e}")
            self._show_error(f"错误: {str(e)[:50]}")

    def _show_error(self, msg: str):
        self.title = "❌"
        rumps.notification("VoiceInput", "错误", msg)
        time.sleep(2)
        self.title = "🎤"
        self.state = "idle"


def main():
    app = VoiceInputApp()
    app.run()


if __name__ == "__main__":
    main()
