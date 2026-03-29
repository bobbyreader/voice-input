#!/usr/bin/env python3
"""音频录制模块 - 使用 AVAudioEngine"""

import os
import struct
import wave
from AVFoundation import AVAudioEngine, AVAudioPCMBuffer, AVAudioFormat


class AudioRecorder:
    """使用 AVAudioEngine 录制音频"""

    def __init__(self, temp_dir: str = "~/.voice-input"):
        self.temp_dir = os.path.expanduser(temp_dir)
        os.makedirs(self.temp_dir, exist_ok=True)
        self.temp_file = os.path.join(self.temp_dir, "temp_recording.wav")
        self.engine = AVAudioEngine()
        self.is_recording = False
        self._audio_data = []
        self._sample_rate = 16000
        self._channels = 1

    def _setup_audio_session(self):
        """设置音频会话"""
        from AVFoundation import AVAudioSession
        session = AVAudioSession.sharedInstance()
        session.setCategory_(1)  # AVAudioSessionCategoryRecord
        session.setActive_(True)

    def start_recording(self):
        """开始录制"""
        self._setup_audio_session()

        input_node = self.engine.inputNode
        native_format = input_node.outputFormat(0)

        # 强制 16kHz 采样率
        self._sample_rate = 16000
        self._channels = 1

        # 创建重采样格式
        target_format = AVAudioFormat(
            commonFormat=1,  # kAudioFormatFlagIsFloat
            sampleRate=16000,
            channels=1,
            interleaved=False
        )

        self.is_recording = True
        self._audio_data = []

        # 安装 tap 来捕获音频数据，使用重采样格式
        input_node.installTapOnBus_bufferSize_format_block_(
            0, 1024, target_format, self._capture_audio
        )

        self.engine.prepare()
        self.engine.startAndReturnError_(None)

    def _capture_audio(self, buffer: AVAudioPCMBuffer, when):
        """捕获音频数据"""
        if not self.is_recording:
            return
        # 将 float32 转换为 int16 字节并追加
        channel_data = buffer.floatChannelData()
        frame_length = buffer.frameLength()
        samples = channel_data[0][:frame_length]
        int_samples = [int(s * 32767) for s in samples]  # float32 to int16
        self._audio_data.append(struct.pack('<%dh' % len(int_samples), *int_samples))

    def stop_recording(self) -> str:
        """停止录制并保存为 WAV"""
        self.is_recording = False
        self.engine.stop()
        self.engine.inputNode().removeTapOnBus_(0)

        # 保存为 WAV 文件
        self._save_wav(self.temp_file)
        return self.temp_file

    def _save_wav(self, filepath: str):
        """保存音频数据为 WAV 文件"""
        with wave.open(filepath, "wb") as wav_file:
            wav_file.setnchannels(1)
            wav_file.setsampwidth(2)  # 16-bit
            wav_file.setframerate(16000)  # Force 16kHz
            wav_file.writeframes(b"".join(self._audio_data))

    def get_audio_data(self) -> bytes:
        """返回原始音频数据"""
        return b"".join(self._audio_data)
