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
        format = input_node.outputFormat(0)

        # 确保单声道 16kHz
        self._sample_rate = int(format.sampleRate())
        self._channels = int(format.channelCount())

        self.is_recording = True
        self._audio_data = []

        # 安装 tap 来捕获音频数据
        input_node.installTapOnBus_bufferSize_format_block_(
            0, 1024, format, self._capture_audio
        )

        self.engine.prepare()
        self.engine.startAndReturnError_(None)

    def _capture_audio(self, buffer: AVAudioPCMBuffer, when):
        """捕获音频数据"""
        if not self.is_recording:
            return
        # 将 PCM 数据追加到 _audio_data
        channel_data = buffer.floatChannelData()
        frame_length = buffer.frameLength()
        samples = channel_data[0][:frame_length]
        self._audio_data.append(samples)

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
        # 合并所有音频数据
        audio_data = b"".join(self._audio_data)

        with wave.open(filepath, "wb") as wav_file:
            wav_file.setnchannels(self._channels)
            wav_file.setsampwidth(2)  # 16-bit
            wav_file.setframerate(self._sample_rate)
            # 转换为字节
            int_data = struct.pack(
                "<%dh" % len(audio_data), *map(int, audio_data)
            )
            wav_file.writeframes(int_data)

    def get_audio_data(self) -> bytes:
        """返回原始音频数据"""
        return b"".join(self._audio_data)
