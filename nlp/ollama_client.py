#!/usr/bin/env python3
"""Ollama qwen3.5 文本优化客户端"""

import requests


class OllamaClient:
    def __init__(self, host="http://localhost:11434", model="qwen3.5"):
        self.host = host
        self.model = model

    def punctuate(self, text: str) -> str:
        """用 qwen3.5 为文本添加标点

        Args:
            text: 原始文本（语音转文字结果）

        Returns:
            优化后的文本（添加标点）
        """
        prompt = f"""请为以下语音转文字的内容添加标点符号和基本的格式调整，使其更易读。只需要返回优化后的文字，不要解释。

原文：{text}

优化后："""

        payload = {
            "model": self.model,
            "prompt": prompt,
            "stream": False,
        }

        try:
            response = requests.post(
                f"{self.host}/api/generate",
                json=payload,
                timeout=30
            )
            response.raise_for_status()
            return response.json().get("response", text).strip()
        except Exception as e:
            print(f"Ollama 调用失败: {e}")
            return text  # 失败时返回原文

    def is_available(self) -> bool:
        """检查 Ollama 服务是否可用"""
        try:
            response = requests.get(f"{self.host}/api/tags", timeout=5)
            return response.status_code == 200
        except:
            return False
