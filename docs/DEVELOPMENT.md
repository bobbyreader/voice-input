# VoiceInput 开发日志

**日期**: 2026-03-29
**开发者**: Claude (AI Assistant)
**用户**: liuwei

---

## 项目概述

为用户在 Mac mini 上构建一个本地语音输入应用，实现对着麦克风说话即可将文字输入到任意应用程序。

### 原始需求

- 基于本地 Ollama 的 qwen3.5
- 语音识别和输入功能
- 在 Mac mini 上语音输入

---

## 技术选型

### 最终方案

| 组件 | 技术 | 原因 |
|------|------|------|
| 语音识别 | whisper.cpp | 本地离线，中文支持好 |
| 音频录制 | sox | macOS 兼容性好 |
| UI | rumps | 轻量菜单栏应用 |
| 文本输入 | pyperclip + osascript | 跨应用粘贴 |
| 标点优化 | 简单规则 | 本地模型太慢 |

### 备选方案（已排除）

- **pyautogui**: 需要辅助功能权限
- **NSEvent global monitor**: pyobjc 12 API 变更
- **CGEvent Tap**: 需要辅助功能权限
- **pynput**: macOS 支持不完善
- **qwen3.5:9b**: 6.6GB，冷启动太慢

---

## 实现过程

### 1. 设计阶段

- 完成语音输入应用设计文档
- 制定 9 个实现任务
- 使用 superpowers 方法论进行子代理驱动开发

### 2. 核心模块开发

| 模块 | 文件 | 状态 | 说明 |
|------|------|------|------|
| 全局热键 | utils/hotkey.py | ⚠️ | macOS 权限问题 |
| 音频录制 | audio/recorder.py | ✅ | 使用 sox |
| 语音识别 | recognition/whisper_client.py | ✅ | whisper.cpp |
| 标点优化 | nlp/ollama_client.py | ✅ | 简单规则 |
| 全局输入 | input/global_input.py | ✅ | osascript |
| UI 窗口 | ui/*.py | ✅ | rumps 菜单栏 |

### 3. 遇到的问题

#### 问题 1: pyobjc 12 API 变更

**现象**: `NSEvent.addGlobalMonitorForEvents` 等方法不可用

**尝试的解决方案**:
- CGEvent Tap → 需要辅助功能权限
- pynput → macOS 支持不完善
- Carbon API → 已被移除

**最终方案**: 使用 rumps 菜单栏，点击触发录音

#### 问题 2: Ollama 模型太大

**现象**: qwen3.5:9b (6.6GB) 冷启动需要 30-60 秒

**尝试的解决方案**:
- llama3.2:3b → 仍然慢
- qwen2.5-coder:7b → 仍然慢

**最终方案**: 使用简单规则添加标点

#### 问题 3: pyautogui 粘贴不工作

**现象**: `pyautogui.hotkey("command", "v")` 无反应

**解决方案**: 使用 osascript 替代

```python
subprocess.run([
    'osascript', '-e',
    'tell application "System Events" to keystroke "v" using command down'
])
```

#### 问题 4: AVAudioEngine pyobjc 绑定问题

**现象**: `input_node.outputFormat(0)` 等方法调用失败

**解决方案**: 使用 sox 命令行工具录制音频

---

## 当前状态

### ✅ 已完成

- [x] 菜单栏应用 UI
- [x] 音频录制（sox）
- [x] Whisper 语音识别
- [x] 自动粘贴功能
- [x] 简单标点规则

### ⚠️ 待优化

- [ ] 全局热键 Option+S（需要辅助功能权限）
- [ ] 智能标点规则（当前太简单）
- [ ] 预览确认窗口

### ❌ 未实现

- [ ] 全局快捷键触发（macOS 权限限制）

---

## 使用方法

```bash
cd ~/Projects/voice-input

# 安装依赖
pip install -r requirements.txt
brew install sox

# 下载 whisper 模型
curl -L -o ~/.voice-input/models/ggml-medium.bin \
  "https://huggingface.co/ggerganov/whisper.cpp/resolve/main/ggml-medium.bin"

# 启动 Ollama
ollama serve

# 运行应用
python3 main_menu.py
```

---

## 下一步计划

1. **标点规则优化**: 实现基于规则的智能标点
2. **全局热键**: 在获得用户授权后启用 Option+S
3. **预览功能**: 添加识别结果预览和编辑
4. **快捷键支持**: 考虑使用键盘快捷键替代菜单点击

---

## 经验总结

### macOS 权限限制

macOS 对全局键盘监听有严格限制：
- 辅助功能权限：需要用户手动授权
- 即使有权限，Python 绑定也不稳定

### 本地模型选择

- 7B+ 模型冷启动慢，不适合实时场景
- 简单规则在多数情况下足够使用

### Python macOS 绑定

- pyobjc 12 有较大 API 变化
- 优先使用命令行工具（如 sox）而非原生绑定

---

*最后更新: 2026-03-29*
