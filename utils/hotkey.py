#!/usr/bin/env python3
"""全局快捷键监听模块 - 使用 pyobjc (CGEvent Tap)"""

import threading
import time
import Quartz
from AppKit import NSEvent


class GlobalHotkeyListener:
    def __init__(self, on_press, on_release):
        self.on_press = on_press
        self.on_release = on_release
        self.is_running = False
        self._thread = None
        self._option_pressed = False
        self._run_loop_source = None

    def _run(self):
        """使用 CGEvent Tap 监听修饰键事件"""
        self.is_running = True

        # 获取当前运行循环
        run_loop = Quartz.CFRunLoopGetCurrent()

        # 设置 CGEvent Tap 回调
        def callback(proxy, type, event, refcon):
            return event

        # 创建 Event Tap (需要 Accessibility 权限)
        # kCGEventFlagsChanged = 11
        event_mask = (1 << 11)  # CGEventType.flagsChanged

        try:
            tap = Quartz.CGEventTapCreate(
                Quartz.kCGHIDEventTap,
                Quartz.kCGHeadInsertEventTap,
                Quartz.kCGEventTapOptionDefault,
                event_mask,
                callback,
                None
            )

            if tap is None:
                print("[热键] 警告: 无法创建 Event Tap，可能需要辅助功能权限")
                # 回退到轮询方式
                self._poll_option_key()
                return

            # 将 tap 添加到运行循环
            self._run_loop_source = Quartz.CFMachPortCreateRunLoopSource(None, tap, 0)
            Quartz.CFRunLoopAddSource(run_loop, self._run_loop_source, Quartz.kCFRunLoopCommonModes)
            Quartz.CGEventTapEnable(tap, True)

        except Exception as e:
            print(f"[热键] Event Tap 错误: {e}")
            # 回退到轮询方式
            self._poll_option_key()
            return

    def _poll_option_key(self):
        """轮询 Option 键状态 (回退方案)"""
        print("[热键] 使用轮询方式检测 Option 键")
        while self.is_running:
            try:
                flags = Quartz.CGEventCreateKeyboardEvent(None, 0, True)
                event_flags = Quartz.CGEventGetFlags(flags)
                option_down = (event_flags & Quartz.kCGEventFlagMaskAlternate) != 0

                if option_down and not self._option_pressed:
                    self._option_pressed = True
                    if self.on_press:
                        self.on_press()
                elif not option_down and self._option_pressed:
                    self._option_pressed = False
                    if self.on_release:
                        self.on_release()
            except Exception:
                pass
            time.sleep(0.02)

    def start(self):
        """启动监听"""
        self.is_running = True
        self._thread = threading.Thread(target=self._run, daemon=True)
        self._thread.start()

    def stop(self):
        """停止监听"""
        self.is_running = False
        if self._run_loop_source:
            run_loop = Quartz.CFRunLoopGetCurrent()
            Quartz.CFRunLoopRemoveSource(run_loop, self._run_loop_source, Quartz.kCFRunLoopCommonModes)
        if self._thread:
            self._thread.join(timeout=1)