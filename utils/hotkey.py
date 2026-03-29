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
        try:
            # pyobjc < 12 API
            mask = NSEvent.NSKeyDownMask | NSEvent.NSKeyUpMask | NSEvent.NSFlagsChangedMask
            self._monitor = NSEvent.addGlobalMonitorForEvents(matchingMask=mask, handler=self._handle_event)
        except AttributeError:
            # pyobjc >= 12 API
            try:
                mask = NSEvent.EventTypeMask.keyDown | NSEvent.EventTypeMask.keyUp | NSEvent.EventTypeMask.flagsChanged
                self._monitor = NSEvent.addGlobalMonitorForEvents(matchingMask=mask, handler=self._handle_event)
            except AttributeError:
                # Try with .type
                try:
                    # Try CGEvent tap as fallback for newer pyobjc
                    self._monitor = None
                    self._use_cgevent = True
                    return
                except Exception:
                    self._monitor = None
                    self._use_cgevent = True
                    return
        self._use_cgevent = False

    def _handle_event(self, event):
        """处理键盘事件"""
        try:
            # pyobjc < 12 API
            event_type = event.type()
            NSFlagsChanged = NSEvent.NSFlagsChanged
            NSKeyDown = NSEvent.NSKeyDown
        except AttributeError:
            # pyobjc >= 12 API
            event_type = event.type()
            NSFlagsChanged = 12  # flagsChanged type value
            NSKeyDown = 10  # keyDown type value

        if event_type == NSFlagsChanged:
            # 检查 Option 键状态变化
            flags = event.modifierFlags()
            try:
                option_now = bool(flags & NSEvent.NSAlternateKeyMask)
            except AttributeError:
                option_now = bool(flags & 1 << 19)  # NSAlternateKeyMask = 1<<19

            if option_now and not self.option_down:
                self.option_down = True
                if self.s_down and self.on_press:
                    self.on_press()
            elif not option_now and self.option_down:
                self.option_down = False
                if self.on_release:
                    self.on_release()

        elif event_type == NSKeyDown:
            # 检查 S 键 (keycode 1)
            if event.keyCode() == 1:
                self.s_down = True
                if self.option_down and self.on_press:
                    self.on_press()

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
            try:
                self._monitor.release()
            except Exception:
                pass
            self._monitor = None
