# VoiceInput Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build a macOS voice input app that converts speech to text via whisper.cpp, optimizes with qwen3.5 via Ollama, and inputs text into any app via global hotkey Option+S

**Architecture:** Python-based macOS app with pyobjc for hotkeys, whisper.cpp for STT, Ollama API for text punctuation, Tkinter for UI windows, and pyperclip+pyautogui for global text input

**Tech Stack:** Python 3.11+, pyobjc, whisper.cpp, Ollama, pyperclip, pyautogui, Tkinter

---

## File Structure

```
~/Projects/voice-input/
├── requirements.txt
├── config.yaml
├── main.py                     # 入口，状态机
├── audio/
│   └── recorder.py             # 音频录制
├── recognition/
│   └── whisper_client.py       # whisper.cpp 调用
├── nlp/
│   └── ollama_client.py        # Ollama API 调用
├── ui/
│   ├── status_window.py        # 悬浮状态窗口
│   └── preview_window.py       # 预览确认窗口
├── input/
│   └── global_input.py         # 剪贴板+模拟粘贴
└── utils/
    └── hotkey.py               # 全局快捷键监听
```

---

## Task 1: 环境准备

**Files:**
- Create: `~/Projects/voice-input/requirements.txt`
- Create: `~/Projects/voice-input/config.yaml`
- Create: `~/Projects/voice-input/main.py`

- [ ] **Step 1: 创建 requirements.txt**

```txt
pyobjc==10.0
pyperclip==1.1.0
pyautogui==0.9.54
pyyaml==6.0
requests==2.31.0
```

- [ ] **Step 2: 创建 config.yaml**

```yaml
hotkey: "Option+S"
whisper_model: "medium"
ollama_model: "qwen3.5"
ollama_host: "http://localhost:11434"
preview_timeout: 30
audio_temp_dir: "~/.voice-input"
window_position: "right-bottom"
```

- [ ] **Step 3: 创建 main.py 框架（状态机骨架）**

```python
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
        # TODO: 启动快捷键监听、UI窗口
        self.state = "idle"
        while True:
            pass  # 保持运行

if __name__ == "__main__":
    app = VoiceInputApp()
    app.run()
```

- [ ] **Step 4: 测试运行**

Run: `cd ~/Projects/voice-input && python main.py`
Expected: 打印 "VoiceInput 已启动"

- [ ] **Step 5: Commit**

```bash
git add requirements.txt config.yaml main.py
git commit -m "feat: scaffold project structure and main.py skeleton"
```

---

## Task 2: 全局快捷键监听

**Files:**
- Create: `~/Projects/voice-input/utils/hotkey.py`
- Modify: `~/Projects/voice-input/main.py`

- [ ] **Step 1: 编写 hotkey.py**

```python
#!/usr/bin/env python3
"""全局快捷键监听模块"""

import threading
from AppKit import NSEvent, NSKeyDownMask, NSFlagsChangedMask

class GlobalHotkeyListener:
    def __init__(self, on_press, on_release):
        self.on_press = on_press
        self.on_release = on_release
        self.is_running = False
        self._thread = None

    def _run(self):
        # Option 键的掩码
        OPTION_KEY = 1 << 19  # NSAlternateKeyMask

        def mask_from_flags(flags):
            return flags & (1 << 19)

        last_option_pressed = False

        # 监听所有键盘事件
        mask = NSKeyDownMask | NSFlagsChangedMask
        event = NSEvent.otherEventWithType_location_modifierFlags_timestamp_windowNumber_context_subtype_data1_data2_(
            14,  # NSSystemDefined
            (0, 0),
            0,
            0,
            0,
            None,
            14,
            0,
            0
        )

        # 使用 Quartz event tap 更可靠
        pass  # 见完整实现

    def start(self):
        self.is_running = True
        self._thread = threading.Thread(target=self._run, daemon=True)
        self._thread.start()

    def stop(self):
        self.is_running = False
```

- [ ] **Step 2: 更新 main.py 集成热键监听**

在 main.py 中添加热键集成代码

- [ ] **Step 3: 测试热键响应**

手动测试：按 Option+S 观察是否有响应

- [ ] **Step 4: Commit**

```bash
git add utils/hotkey.py main.py
git commit -m "feat: add global hotkey listener using pyobjc"
```

---

## Task 3: 音频录制模块

**Files:**
- Create: `~/Projects/voice-input/audio/recorder.py`
- Modify: `~/Projects/voice-input/main.py`

- [ ] **Step 1: 编写 recorder.py**

```python
#!/usr/bin/env python3
"""音频录制模块 - 使用 macOS Core Audio"""

import os
import struct
import wave
from AppKit import NSSound.alloc()

class AudioRecorder:
    def __init__(self, temp_dir="~/.voice-input"):
        self.temp_dir = os.path.expanduser(temp_dir)
        os.makedirs(self.temp_dir, exist_ok=True)
        self.temp_file = os.path.join(self.temp_dir, "temp_recording.wav")
        self.is_recording = False
        self._recording_data = []

    def start_recording(self):
        """开始录制"""
        self.is_recording = True
        self._recording_data = []
        # TODO: 使用 pyobjc 调用 Core Audio

    def stop_recording(self) -> str:
        """停止录制，返回 WAV 文件路径"""
        self.is_recording = False
        # TODO: 保存为 WAV 文件
        return self.temp_file

    def get_audio_data(self) -> bytes:
        """返回原始音频数据"""
        return b"".join(self._recording_data)
```

- [ ] **Step 2: 测试录制功能**

```bash
# 检查麦克风是否可用
python3 -c "import sounddevice; print(sounddevice.query_devices())"
```

- [ ] **Step 3: Commit**

```bash
git add audio/recorder.py
git commit -m "feat: add audio recorder module"
```

---

## Task 4: Whisper.cpp 集成

**Files:**
- Create: `~/Projects/voice-input/recognition/whisper_client.py`

- [ ] **Step 1: 检查 whisper.cpp 安装**

```bash
which whisper-cli || brew install whisper
```

- [ ] **Step 2: 编写 whisper_client.py**

```python
#!/usr/bin/env python3
"""Whisper.cpp 语音识别客户端"""

import subprocess
import os

class WhisperClient:
    def __init__(self, model="medium"):
        self.model = model
        self.model_path = os.path.expanduser(f"~/.voice-input/models/ggml-{model}.bin")

    def ensure_model(self):
        """确保模型已下载"""
        if not os.path.exists(self.model_path):
            print(f"下载 whisper {self.model} 模型...")
            # whisper-cli 会自动下载
            pass

    def transcribe(self, audio_file: str, language="zh") -> str:
        """将音频文件转为文字"""
        cmd = [
            "whisper-cli",
            "-m", self.model_path,
            "-f", audio_file,
            "-l", language,
            "--no-timestamps",
            "-otxt",
        ]
        result = subprocess.run(cmd, capture_output=True, text=True)
        if result.returncode != 0:
            raise RuntimeError(f"Whisper 识别失败: {result.stderr}")

        # 读取转录结果
        txt_file = audio_file.replace(".wav", ".txt")
        if os.path.exists(txt_file):
            with open(txt_file) as f:
                return f.read().strip()
        return ""
```

- [ ] **Step 3: 测试 whisper 识别**

```bash
# 录制测试音频并识别
whisper-cli -m ~/.voice-input/models/ggml-medium.bin -f test.wav -l zh --no-timestamps -otxt
```

- [ ] **Step 4: Commit**

```bash
git add recognition/whisper_client.py
git commit -m "feat: add whisper.cpp client for speech recognition"
```

---

## Task 5: Ollama qwen3.5 集成

**Files:**
- Create: `~/Projects/voice-input/nlp/ollama_client.py`

- [ ] **Step 1: 编写 ollama_client.py**

```python
#!/usr/bin/env python3
"""Ollama qwen3.5 文本优化客户端"""

import requests

class OllamaClient:
    def __init__(self, host="http://localhost:11434", model="qwen3.5"):
        self.host = host
        self.model = model

    def punctuate(self, text: str) -> str:
        """用 qwen3.5 为文本添加标点"""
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
```

- [ ] **Step 2: 测试 Ollama 连接**

```bash
curl http://localhost:11434/api/tags
```

- [ ] **Step 3: 测试文本优化**

```bash
python3 -c "
from nlp.ollama_client import OllamaClient
client = OllamaClient()
print(client.punctuate('今天天气真好我们出去玩吧'))
"
```

- [ ] **Step 4: Commit**

```bash
git add nlp/ollama_client.py
git commit -m "feat: add Ollama client for text punctutation"
```

---

## Task 6: UI 窗口

**Files:**
- Create: `~/Projects/voice-input/ui/status_window.py`
- Create: `~/Projects/voice-input/ui/preview_window.py`

- [ ] **Step 1: 编写 status_window.py**

```python
#!/usr/bin/env python3
"""悬浮状态窗口"""

import tkinter as tk
import threading

class StatusWindow:
    def __init__(self):
        self.root = None
        self.label = None
        self._setup_window()

    def _setup_window(self):
        self.root = tk.Tk()
        self.root.overrideredirect(True)  # 无边框
        self.root.attributes("-alpha", 0.9)
        self.root.attributes("-topmost", True)

        # 圆角黑色背景
        self.root.configure(bg="black")

        # 尺寸和位置
        width, height = 280, 80
        screen_w = self.root.winfo_screenwidth()
        screen_h = self.root.winfo_screenheight()
        x = screen_w - width - 20
        y = screen_h - height - 20
        self.root.geometry(f"{width}x{height}+{x}+{y}")

        self.label = tk.Label(
            self.root,
            text="🎤 就绪",
            fg="white",
            bg="black",
            font=("Arial", 16)
        )
        self.label.pack(expand=True, fill="both", padx=20, pady=20)

        # 点击关闭（最小化到托盘）
        self.root.bind("<Button-1>", lambda e: self.hide())

    def show(self, status="🎤 就绪"):
        """更新状态并显示窗口"""
        self.label.config(text=status)
        self.root.deiconify()

    def hide(self):
        self.root.withdraw()

    def update_status(self, status: str):
        """更新状态文本"""
        if self.label:
            self.label.config(text=status)

    def start(self):
        """启动窗口主循环"""
        self.root.withdraw()  # 启动时隐藏
        threading.Thread(target=self.root.mainloop, daemon=True).start()
```

- [ ] **Step 2: 编写 preview_window.py**

```python
#!/usr/bin/env python3
"""预览确认窗口"""

import tkinter as tk
import threading

class PreviewWindow:
    def __init__(self, on_confirm, on_cancel):
        self.on_confirm = on_confirm
        self.on_cancel = on_cancel
        self.root = None
        self.text_widget = None
        self._result = None

    def _setup_window(self):
        self.root = tk.Tk()
        self.root.title("语音输入预览")
        self.root.attributes("-topmost", True)

        # 文本框
        self.text_widget = tk.Text(self.root, height=8, width=60, font=("Arial", 12))
        self.text_widget.pack(padx=10, pady=10)

        # 按钮
        btn_frame = tk.Frame(self.root)
        btn_frame.pack(pady=10)

        tk.Button(btn_frame, text="发送 (Enter)", command=self._confirm,
                  bg="green", fg="white", width=15).pack(side="left", padx=5)
        tk.Button(btn_frame, text="取消 (Esc)", command=self._cancel,
                  bg="red", fg="white", width=15).pack(side="left", padx=5)

        # 快捷键绑定
        self.root.bind("<Return>", lambda e: self._confirm())
        self.root.bind("<Escape>", lambda e: self._cancel())

    def show(self, text: str):
        """显示窗口，内容可编辑"""
        if not self.root:
            self._setup_window()

        self.text_widget.delete("1.0", "end")
        self.text_widget.insert("1.0", text)

        self.root.deiconify()
        self.root.focus_force()

    def _confirm(self):
        text = self.text_widget.get("1.0", "end").strip()
        self.root.withdraw()
        if self.on_confirm:
            self.on_confirm(text)

    def _cancel(self):
        self.root.withdraw()
        if self.on_cancel:
            self.on_cancel()

    def start(self):
        """启动窗口主循环"""
        threading.Thread(target=self.root.mainloop, daemon=True).start()
```

- [ ] **Step 3: 测试窗口显示**

```bash
python3 -c "
from ui.status_window import StatusWindow
w = StatusWindow()
w.start()
import time; time.sleep(1)
w.show('🎤 录音中')
"
```

- [ ] **Step 4: Commit**

```bash
git add ui/status_window.py ui/preview_window.py
git commit -m "feat: add Tkinter UI windows for status and preview"
```

---

## Task 7: 全局输入模块

**Files:**
- Create: `~/Projects/voice-input/input/global_input.py`

- [ ] **Step 1: 编写 global_input.py**

```python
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
        """将文字输入到当前焦点应用"""
        # 保存当前剪贴板
        self.save_clipboard()

        # 复制文本到剪贴板
        pyperclip.copy(text)
        time.sleep(0.1)

        # 模拟 Cmd+V 粘贴
        pyautogui.hotkey("command", "v")
        time.sleep(0.2)

        # 可选：恢复原剪贴板（注释掉以保持粘贴内容）
        # self.restore_clipboard()
```

- [ ] **Step 2: 测试全局输入**

```bash
# 在终端中测试：打开一个文本框，运行后文字应该被粘贴
python3 -c "
from input.global_input import GlobalInput
gi = GlobalInput()
gi.input_text('Hello World')
"
```

- [ ] **Step 3: Commit**

```bash
git add input/global_input.py
git commit -m "feat: add global input via clipboard and Cmd+V"
```

---

## Task 8: 状态机集成

**Files:**
- Modify: `~/Projects/voice-input/main.py`

- [ ] **Step 1: 重写 main.py 完整状态机**

```python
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
        self.recorder = AudioRecorder(self.config.get("audio_temp_dir", "~/.voice-input"))
        self.whisper = WhisperClient(self.config.get("whisper_model", "medium"))
        self.ollama = OllamaClient(
            self.config.get("ollama_host", "http://localhost:11434"),
            self.config.get("ollama_model", "qwen3.5")
        )
        self.status_window = StatusWindow()
        self.preview_window = PreviewWindow(on_confirm=self._on_confirm, on_cancel=self._on_cancel)
        self.global_input = GlobalInput()

        # 启动 UI
        self.status_window.start()
        self.preview_window.start()

    def _setup_hotkey(self):
        # TODO: 集成热键监听
        pass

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
            sys.exit(0)

if __name__ == "__main__":
    app = VoiceInputApp()
    app.run()
```

- [ ] **Step 2: 测试完整流程**

```bash
cd ~/Projects/voice-input && python main.py
# 按 Option+S 测试
```

- [ ] **Step 3: Commit**

```bash
git add main.py
git commit -m "feat: integrate all components with state machine"
```

---

## Task 9: 最终测试

- [ ] **Step 1: 安装依赖**

```bash
cd ~/Projects/voice-input
pip install -r requirements.txt
```

- [ ] **Step 2: 验证 Ollama 可用**

```bash
curl http://localhost:11434/api/tags
```

- [ ] **Step 3: 完整 E2E 测试**

手动测试：Option+S → 说话 → 松开 → 预览 → 确认

- [ ] **Step 4: Commit 最终版本**

```bash
git add -A && git commit -m "feat: complete voice-input app E2E"
```
