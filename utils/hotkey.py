#!/usr/bin/env python3
"""全局快捷键监听模块 - 使用 NSEvent 全局监控"""

import threading
import time
from AppKit import NSEvent


class GlobalHotkeyListener:
    """监听全局 Option+S 快捷键"""

    def __init__(self, on_press, on_release):
        self.on_press = on_press
        self.on_release = on_release
        self.option_down = False
        self.s_down = False
        self.is_running = False
        self._monitor = None
        self._thread = None

    def _setup_monitor(self):
        """使用 NSEvent.addGlobalMonitorForEvents 监听所有键盘事件"""
        # 监听 keyDown, keyUp 和 flagsChanged
        mask = NSEvent.NSKeyDownMask | NSEvent.NSKeyUpMask | NSEvent.NSFlagsChangedMask

        self._monitor = NSEvent.addGlobalMonitorForEvents(matchingMask=mask, handler=self._handle_event)

    def _handle_event(self, event):
        """处理键盘事件"""
        event_type = event.type()

        if event_type == NSEvent.NSFlagsChanged:
            # 检查 Option 键状态变化
            flags = event.modifierFlags()
            option_now = bool(flags & NSEvent.NSAlternateKeyMask)

            if option_now and not self.option_down:
                # Option 从未按下变为按下
                self.option_down = True
                # 如果 S 也同时按下，触发 on_press
                if self.s_down and self.on_press:
                    self.on_press()
            elif not option_now and self.option_down:
                # Option 从按下变为未按下
                self.option_down = False
                if self.on_release:
                    self.on_release()

        elif event_type == NSEvent.NSKeyDown:
            # 检查 S 键 (keycode 1)
            if event.keyCode() == 1:
                self.s_down = True
                if self.option_down and self.on_press:
                    self.on_press()

        elif event_type == NSEvent.NSKeyUp:
            # 检查 S 键 (keycode 1)
            if event.keyCode() == 1:
                self.s_down = False
                if self.on_release:
                    self.on_release()

    def start(self):
        """启动监听"""
        if self.is_running:
            return
        self.is_running = True
        self._setup_monitor()

    def stop(self):
        """停止监听"""
        if not self.is_running:
            return
        self.is_running = False
        if self._monitor:
            self._monitor.release()
            self._monitor = None