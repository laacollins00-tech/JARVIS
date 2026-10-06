from __future__ import annotations

from dataclasses import asdict, dataclass
import ctypes
from ctypes import wintypes
import hashlib
import struct
import time


class ScreenPerceptionUnavailable(RuntimeError):
    pass


@dataclass(frozen=True)
class WindowInfo:
    hwnd: int
    title: str
    left: int
    top: int
    right: int
    bottom: int
    visible: bool

    @property
    def width(self):
        return max(0, self.right - self.left)

    @property
    def height(self):
        return max(0, self.bottom - self.top)

    def public(self):
        return {**asdict(self), "width": self.width, "height": self.height}


@dataclass(frozen=True)
class ScreenFrame:
    width: int
    height: int
    captured_at: float
    sha256: str
    bmp: bytes

    def metadata(self):
        return {
            "width": self.width,
            "height": self.height,
            "captured_at": self.captured_at,
            "sha256": self.sha256,
            "format": "bmp",
            "byte_length": len(self.bmp),
        }


class WindowsScreenPerception:
    """Read-only Win32 screen and top-level-window perception."""

    SRCCOPY = 0x00CC0020
    BI_RGB = 0
    DIB_RGB_COLORS = 0
    MAX_WINDOWS = 512
    MAX_CAPTURE_BYTES = 100_000_000

    def __init__(self, *, user32=None, gdi32=None):
        if user32 is None or gdi32 is None:
            if not hasattr(ctypes, "windll"):
                raise ScreenPerceptionUnavailable("Win32 APIs are unavailable")
            user32 = user32 or ctypes.windll.user32
            gdi32 = gdi32 or ctypes.windll.gdi32
        self.user32 = user32
        self.gdi32 = gdi32
        self._configure_real_apis()

    def _configure_real_apis(self):
        """Preserve pointer-sized Win32 handles on 64-bit Python."""
        if not hasattr(self.user32.GetSystemMetrics, "argtypes"):
            return
        handle = wintypes.HANDLE
        pointer = ctypes.c_void_p
        specifications = (
            (self.user32.GetSystemMetrics, [ctypes.c_int], ctypes.c_int),
            (self.user32.IsWindowVisible, [wintypes.HWND], wintypes.BOOL),
            (self.user32.GetWindowTextLengthW, [wintypes.HWND], ctypes.c_int),
            (self.user32.GetWindowTextW, [wintypes.HWND, wintypes.LPWSTR, ctypes.c_int], ctypes.c_int),
            (self.user32.GetWindowRect, [wintypes.HWND, ctypes.POINTER(wintypes.RECT)], wintypes.BOOL),
            (self.user32.GetForegroundWindow, [], wintypes.HWND),
            (self.user32.GetDC, [wintypes.HWND], handle),
            (self.user32.ReleaseDC, [wintypes.HWND, handle], ctypes.c_int),
            (self.gdi32.CreateCompatibleDC, [handle], handle),
            (self.gdi32.CreateCompatibleBitmap, [handle, ctypes.c_int, ctypes.c_int], handle),
            (self.gdi32.SelectObject, [handle, handle], handle),
            (self.gdi32.BitBlt, [handle, ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_int, handle, ctypes.c_int, ctypes.c_int, wintypes.DWORD], wintypes.BOOL),
            (self.gdi32.GetDIBits, [handle, handle, wintypes.UINT, wintypes.UINT, pointer, pointer, wintypes.UINT], ctypes.c_int),
            (self.gdi32.DeleteObject, [handle], wintypes.BOOL),
            (self.gdi32.DeleteDC, [handle], wintypes.BOOL),
        )
        for function, arguments, result in specifications:
            if hasattr(function, "argtypes"):
                function.argtypes = arguments
                function.restype = result

    def screen_size(self):
        width = int(self.user32.GetSystemMetrics(0))
        height = int(self.user32.GetSystemMetrics(1))
        if width <= 0 or height <= 0:
            raise ScreenPerceptionUnavailable("invalid screen dimensions")
        return width, height

    def windows(self):
        results = []
        callback_type = ctypes.WINFUNCTYPE(
            wintypes.BOOL,
            wintypes.HWND,
            wintypes.LPARAM,
        )

        def callback(hwnd, _):
            if len(results) >= self.MAX_WINDOWS:
                return False
            if not self.user32.IsWindowVisible(hwnd):
                return True
            length = int(self.user32.GetWindowTextLengthW(hwnd))
            if length <= 0:
                return True
            buffer = ctypes.create_unicode_buffer(min(length, 500) + 1)
            self.user32.GetWindowTextW(hwnd, buffer, len(buffer))
            title = buffer.value.strip()
            if not title:
                return True
            rect = wintypes.RECT()
            if not self.user32.GetWindowRect(hwnd, ctypes.byref(rect)):
                return True
            results.append(
                WindowInfo(
                    hwnd=int(hwnd if isinstance(hwnd, int) else hwnd.value or 0),
                    title=title[:500],
                    left=int(rect.left),
                    top=int(rect.top),
                    right=int(rect.right),
                    bottom=int(rect.bottom),
                    visible=True,
                )
            )
            return True

        callback_ref = callback_type(callback)
        if not self.user32.EnumWindows(callback_ref, 0):
            error = ctypes.get_last_error()
            if len(results) < self.MAX_WINDOWS:
                raise ScreenPerceptionUnavailable(f"EnumWindows failed: {error}")
        return tuple(results)

    def foreground_window(self):
        hwnd = self.user32.GetForegroundWindow()
        if not hwnd:
            return None
        identity = int(hwnd if isinstance(hwnd, int) else hwnd.value or 0)
        return next((item for item in self.windows() if item.hwnd == identity), None)

    def capture(self):
        width, height = self.screen_size()
        row_bytes = ((width * 3 + 3) // 4) * 4
        pixel_size = row_bytes * height
        if pixel_size <= 0 or pixel_size > self.MAX_CAPTURE_BYTES:
            raise ScreenPerceptionUnavailable("screen capture exceeds bounded size")

        screen_dc = self.user32.GetDC(0)
        if not screen_dc:
            raise ScreenPerceptionUnavailable("GetDC failed")
        memory_dc = self.gdi32.CreateCompatibleDC(screen_dc)
        if not memory_dc:
            self.user32.ReleaseDC(0, screen_dc)
            raise ScreenPerceptionUnavailable("CreateCompatibleDC failed")
        bitmap = self.gdi32.CreateCompatibleBitmap(screen_dc, width, height)
        if not bitmap:
            self.gdi32.DeleteDC(memory_dc)
            self.user32.ReleaseDC(0, screen_dc)
            raise ScreenPerceptionUnavailable("CreateCompatibleBitmap failed")
        old_object = self.gdi32.SelectObject(memory_dc, bitmap)

        class BITMAPINFOHEADER(ctypes.Structure):
            _fields_ = [
                ("biSize", wintypes.DWORD),
                ("biWidth", wintypes.LONG),
                ("biHeight", wintypes.LONG),
                ("biPlanes", wintypes.WORD),
                ("biBitCount", wintypes.WORD),
                ("biCompression", wintypes.DWORD),
                ("biSizeImage", wintypes.DWORD),
                ("biXPelsPerMeter", wintypes.LONG),
                ("biYPelsPerMeter", wintypes.LONG),
                ("biClrUsed", wintypes.DWORD),
                ("biClrImportant", wintypes.DWORD),
            ]

        try:
            if not self.gdi32.BitBlt(
                memory_dc, 0, 0, width, height, screen_dc, 0, 0, self.SRCCOPY
            ):
                raise ScreenPerceptionUnavailable("BitBlt failed")
            header = BITMAPINFOHEADER()
            header.biSize = ctypes.sizeof(BITMAPINFOHEADER)
            header.biWidth = width
            header.biHeight = height
            header.biPlanes = 1
            header.biBitCount = 24
            header.biCompression = self.BI_RGB
            header.biSizeImage = pixel_size
            pixels = ctypes.create_string_buffer(pixel_size)
            copied_lines = self.gdi32.GetDIBits(
                memory_dc,
                bitmap,
                0,
                height,
                pixels,
                ctypes.byref(header),
                self.DIB_RGB_COLORS,
            )
            if copied_lines != height:
                raise ScreenPerceptionUnavailable("GetDIBits failed")
            offset = 14 + 40
            bmp = (
                struct.pack("<2sIHHI", b"BM", offset + pixel_size, 0, 0, offset)
                + struct.pack(
                    "<IiiHHIIiiII",
                    40,
                    width,
                    height,
                    1,
                    24,
                    self.BI_RGB,
                    pixel_size,
                    0,
                    0,
                    0,
                    0,
                )
                + pixels.raw
            )
            return ScreenFrame(
                width=width,
                height=height,
                captured_at=time.time(),
                sha256=hashlib.sha256(bmp).hexdigest(),
                bmp=bmp,
            )
        finally:
            if old_object:
                self.gdi32.SelectObject(memory_dc, old_object)
            self.gdi32.DeleteObject(bitmap)
            self.gdi32.DeleteDC(memory_dc)
            self.user32.ReleaseDC(0, screen_dc)
