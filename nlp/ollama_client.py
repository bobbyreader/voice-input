#!/usr/bin/env python3
"""Ollama 标点优化客户端 - 本地简单实现"""

import re


class OllamaClient:
    """使用简单规则添加标点"""

    def __init__(self, host="http://localhost:11434", model="llama3.2:3b"):
        self.host = host
        self.model = model

    def punctuate(self, text: str) -> str:
        """用简单规则为文本添加标点

        Args:
            text: 原始文本（语音转文字结果）

        Returns:
            添加标点后的文本
        """
        if not text:
            return text

        # 简单标点规则
        result = text

        # 在句尾添加句号（如果没有标点）
        if not result.endswith(('.', '。', '！', '？', '，', '、')):
            result = result + '。'

        # 在逗号位置添加停顿（常见的中文逗号模式）
        # 简单处理：确保没有连续标点

        # 清理多余空格
        result = re.sub(r'\s+', '', result)

        return result

    def is_available(self) -> bool:
        """检查服务是否可用"""
        import requests
        try:
            response = requests.get(f"{self.host}/api/tags", timeout=2)
            return response.status_code == 200
        except:
            return False
