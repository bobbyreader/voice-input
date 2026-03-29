#!/usr/bin/env python3
"""音频录制模块 - 使用 macOS afclip/sox 命令行工具"""

import os
import subprocess
import threading
import time


class AudioRecorder:
    """使用 macOS 命令行工具录制音频"""

    def __init__(self, temp_dir: str = "~/.voice-input"):
        self.temp_dir = os.path.expanduser(temp_dir)
        os.makedirs(self.temp_dir, exist_ok=True)
        self.temp_file = os.path.join(self.temp_dir, "temp_recording.wav")
        self._recording = False
        self._process = None

    def start_recording(self):
        """开始录制"""
        self._recording = True
        # 使用 sox 录制（如果安装了 sox）
        # 或者使用 macOS 内置的记录方式
        try:
            # 尝试使用 sox 的 rec 命令
            self._process = subprocess.Popen([
                'sox', '-d', '-r', '16000', '-c', '1', '-t', 'wav', self.temp_file
            ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        except FileNotFoundError:
            # sox 不可用，使用备用方案
            print("sox 不可用，尝试其他方案...")
            self._recording = False

    def stop_recording(self) -> str:
        """停止录制并返回文件路径"""
        self._recording = False
        if self._process:
            self._process.terminate()
            self._process.wait(timeout=2)
            self._process = None
        return self.temp_file

    def is_recording(self) -> bool:
        return self._recording
