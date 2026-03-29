#!/usr/bin/env python3
"""Whisper.cpp 语音识别客户端"""

import subprocess
import os
import sys


class WhisperClient:
    def __init__(self, model="medium"):
        self.model = model
        self.model_path = os.path.expanduser(f"~/.voice-input/models/ggml-{model}.bin")

    def ensure_model(self):
        """确保模型已下载"""
        if not os.path.exists(self.model_path):
            print(f"下载 whisper {self.model} 模型...")
            # 使用 whisper-cli 下载模型
            cmd = [
                "whisper-cli",
                "-m", f"ggml-{self.model}.bin",
                "-f", "/dev/null",
                "-dl", self.model,
            ]
            result = subprocess.run(cmd)
            if result.returncode != 0:
                raise RuntimeError(f"模型下载失败")

    def transcribe(self, audio_file: str, language: str = "zh") -> str:
        """将音频文件转为文字

        Args:
            audio_file: WAV 文件路径
            language: 语言代码，默认中文

        Returns:
            转录文本
        """
        # 确保模型存在
        if not os.path.exists(self.model_path):
            self.ensure_model()

        # 生成输出文件路径
        txt_file = audio_file.replace(".wav", ".txt")

        cmd = [
            "whisper-cli",
            "-m", self.model_path,
            "-f", audio_file,
            "-l", language,
            "--no-timestamps",
            "-otxt",
            "-of", audio_file.replace(".wav", ""),
        ]

        result = subprocess.run(cmd, capture_output=True, text=True)
        if result.returncode != 0:
            raise RuntimeError(f"Whisper 识别失败: {result.stderr}")

        # 读取转录结果
        if os.path.exists(txt_file):
            with open(txt_file) as f:
                return f.read().strip()
        return ""


if __name__ == "__main__":
    # 测试代码
    client = WhisperClient()
    print(f"模型路径: {client.model_path}")
    print(f"模型存在: {os.path.exists(client.model_path)}")
