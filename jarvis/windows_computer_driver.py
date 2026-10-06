from __future__ import annotations

import ctypes
from ctypes import wintypes

from .computer_interaction import ComputerAction, ComputerActionKind


class ComputerInputUncertain(RuntimeError):
    """Raised when Windows may have accepted only part of an input sequence."""

    def __init__(self, sent, expected):
        super().__init__(f"SendInput accepted {sent} of {expected} events")
        self.sent = sent
        self.expected = expected


class WindowsComputerDriver:
    """Bounded Win32 input driver with no authority or shell capability."""

    INPUT_MOUSE = 0
    INPUT_KEYBOARD = 1
    KEYEVENTF_EXTENDEDKEY = 0x0001
    KEYEVENTF_KEYUP = 0x0002
    KEYEVENTF_UNICODE = 0x0004
    MOUSEEVENTF_MOVE = 0x0001
    MOUSEEVENTF_LEFTDOWN = 0x0002
    MOUSEEVENTF_LEFTUP = 0x0004
    MOUSEEVENTF_ABSOLUTE = 0x8000
    MAX_TEXT_UNITS = 2000
    KEYS = {
        "backspace": 0x08,
        "tab": 0x09,
        "enter": 0x0D,
        "escape": 0x1B,
        "space": 0x20,
        "page_up": 0x21,
        "page_down": 0x22,
        "end": 0x23,
        "home": 0x24,
        "left": 0x25,
        "up": 0x26,
        "right": 0x27,
        "down": 0x28,
        "delete": 0x2E,
    }
    EXTENDED_KEYS = {"page_up", "page_down", "end", "home", "left", "up", "right", "down", "delete"}

    def __init__(self, *, user32=None):
        if user32 is None:
            if not hasattr(ctypes, "windll"):
                raise RuntimeError("Win32 APIs unavailable")
            user32 = ctypes.windll.user32
        self.user32 = user32
        ULONG_PTR = wintypes.WPARAM

        class MOUSEINPUT(ctypes.Structure):
            _fields_ = [
                ("dx", wintypes.LONG),
                ("dy", wintypes.LONG),
                ("mouseData", wintypes.DWORD),
                ("dwFlags", wintypes.DWORD),
                ("time", wintypes.DWORD),
                ("dwExtraInfo", ULONG_PTR),
            ]

        class KEYBDINPUT(ctypes.Structure):
            _fields_ = [
                ("wVk", wintypes.WORD),
                ("wScan", wintypes.WORD),
                ("dwFlags", wintypes.DWORD),
                ("time", wintypes.DWORD),
                ("dwExtraInfo", ULONG_PTR),
            ]

        class INPUT_UNION(ctypes.Union):
            _fields_ = [("mi", MOUSEINPUT), ("ki", KEYBDINPUT)]

        class INPUT(ctypes.Structure):
            _anonymous_ = ("union",)
            _fields_ = [("type", wintypes.DWORD), ("union", INPUT_UNION)]

        self.MOUSEINPUT = MOUSEINPUT
        self.KEYBDINPUT = KEYBDINPUT
        self.INPUT_UNION = INPUT_UNION
        self.INPUT = INPUT
        if hasattr(self.user32.SendInput, "argtypes"):
            self.user32.SendInput.argtypes = [wintypes.UINT, ctypes.POINTER(INPUT), ctypes.c_int]
            self.user32.SendInput.restype = wintypes.UINT
        if hasattr(self.user32.GetSystemMetrics, "argtypes"):
            self.user32.GetSystemMetrics.argtypes = [ctypes.c_int]
            self.user32.GetSystemMetrics.restype = ctypes.c_int

    def _send(self, inputs):
        if not inputs:
            raise ValueError("at least one input event required")
        array = (self.INPUT * len(inputs))(*inputs)
        sent = int(self.user32.SendInput(len(inputs), array, ctypes.sizeof(self.INPUT)))
        if sent != len(inputs):
            raise ComputerInputUncertain(sent, len(inputs))

    def _absolute_mouse(self, x, y, flags):
        width = max(1, int(self.user32.GetSystemMetrics(0)) - 1)
        height = max(1, int(self.user32.GetSystemMetrics(1)) - 1)
        if type(x) is not int or type(y) is not int or x < 0 or y < 0 or x > width or y > height:
            raise ValueError("pointer coordinates outside primary display")
        union = self.INPUT_UNION()
        union.mi = self.MOUSEINPUT(
            round(x * 65535 / width),
            round(y * 65535 / height),
            0,
            flags | self.MOUSEEVENTF_ABSOLUTE,
            0,
            0,
        )
        return self.INPUT(self.INPUT_MOUSE, union)

    def _unicode_input(self, unit, *, keyup=False):
        union = self.INPUT_UNION()
        flags = self.KEYEVENTF_UNICODE | (self.KEYEVENTF_KEYUP if keyup else 0)
        union.ki = self.KEYBDINPUT(0, unit, flags, 0, 0)
        return self.INPUT(self.INPUT_KEYBOARD, union)

    def _key_input(self, code, *, extended=False, keyup=False):
        union = self.INPUT_UNION()
        flags = 0
        if extended:
            flags |= self.KEYEVENTF_EXTENDEDKEY
        if keyup:
            flags |= self.KEYEVENTF_KEYUP
        union.ki = self.KEYBDINPUT(code, 0, flags, 0, 0)
        return self.INPUT(self.INPUT_KEYBOARD, union)

    @staticmethod
    def _result(kind, events):
        return {
            "state": "requested",
            "kind": kind.value,
            "driver": "win32-sendinput",
            "events_submitted": events,
            "observed": False,
            "verification": "required_before_retry",
        }

    def execute(self, action: ComputerAction):
        if not isinstance(action, ComputerAction):
            raise TypeError("ComputerAction required")
        if action.kind == ComputerActionKind.POINTER_MOVE:
            event = self._absolute_mouse(action.x, action.y, self.MOUSEEVENTF_MOVE)
            self._send([event])
            return self._result(action.kind, 1)
        if action.kind == ComputerActionKind.POINTER_CLICK:
            move = self._absolute_mouse(action.x, action.y, self.MOUSEEVENTF_MOVE)
            down = self._absolute_mouse(action.x, action.y, self.MOUSEEVENTF_LEFTDOWN)
            up = self._absolute_mouse(action.x, action.y, self.MOUSEEVENTF_LEFTUP)
            self._send([move, down, up])
            return self._result(action.kind, 3)
        if action.kind == ComputerActionKind.TYPE_TEXT:
            if not isinstance(action.text, str) or not action.text:
                raise ValueError("non-empty text required")
            encoded = action.text.encode("utf-16-le")
            units = [int.from_bytes(encoded[index:index + 2], "little") for index in range(0, len(encoded), 2)]
            if len(units) > self.MAX_TEXT_UNITS:
                raise ValueError("text exceeds bounded input length")
            inputs = []
            for unit in units:
                inputs.extend((self._unicode_input(unit), self._unicode_input(unit, keyup=True)))
            self._send(inputs)
            return self._result(action.kind, len(inputs))
        if action.kind == ComputerActionKind.KEY_PRESS:
            if not isinstance(action.key, str):
                raise ValueError("key required")
            key = action.key.strip().lower()
            if key not in self.KEYS:
                raise ValueError("key is not in the fixed allowlist")
            extended = key in self.EXTENDED_KEYS
            inputs = (
                self._key_input(self.KEYS[key], extended=extended),
                self._key_input(self.KEYS[key], extended=extended, keyup=True),
            )
            self._send(inputs)
            return self._result(action.kind, 2)
        raise ValueError("computer action is unsupported by the Win32 input driver")
