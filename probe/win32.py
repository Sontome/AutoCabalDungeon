import ctypes as c
from ctypes import wintypes as w
import threading
import time

u = c.WinDLL("user32", use_last_error=True)
u.SetProcessDpiAwarenessContext(c.c_void_p(-4))
u.GetForegroundWindow.restype = w.HWND
u.WindowFromPoint.restype = w.HWND
u.WindowFromPoint.argtypes = [w.POINT]
u.SetCursorPos.argtypes = [c.c_int, c.c_int]
u.SetCursorPos.restype = w.BOOL
callback = c.WINFUNCTYPE(w.BOOL, w.HWND, w.LPARAM)


def windows():
    found = []

    @callback
    def visit(handle, _):
        hwnd = w.HWND(handle)
        title = c.create_unicode_buffer(1024)
        if u.IsWindowVisible(hwnd) and u.GetWindowTextW(hwnd, title, len(title)):
            found.append((handle, title.value))
        return True

    if not u.EnumWindows(visit, 0):
        raise c.WinError(c.get_last_error())
    return found


def region(handle):
    hwnd = w.HWND(handle)
    rect, pt = w.RECT(), w.POINT()
    if (u.IsIconic(hwnd) or not u.GetClientRect(hwnd, c.byref(rect))
            or not u.ClientToScreen(hwnd, c.byref(pt)) or min(rect.right, rect.bottom) <= 0):
        raise ValueError("Cửa sổ không khả dụng")
    return dict(left=pt.x, top=pt.y, width=rect.right, height=rect.bottom)


class Guard:
    def __init__(self, handle):
        self.handle = handle
        self.active = False
        self.reason = None
        threading.Thread(target=self.watch, daemon=True).start()

    def watch(self):
        while not self.reason:
            self.poll()
            time.sleep(.01)

    def poll(self):
        if u.GetAsyncKeyState(0x7B) & 0x8000:
            self.reason = "F12"
        if self.active and u.GetForegroundWindow() != self.handle:
            self.reason = "Mất focus"

    def check(self):
        self.poll()
        if self.reason:
            raise ValueError(self.reason)
        if self.active and region(self.handle) != self.box:
            raise ValueError("Vùng game thay đổi")

    def arm(self):
        print("Chuyển sang cửa sổ đã chọn trong 15 giây. F12 để dừng.")
        deadline = time.monotonic() + 15
        while u.GetForegroundWindow() != self.handle:
            self.check()
            if time.monotonic() >= deadline:
                raise ValueError("Hết thời gian chờ focus")
            time.sleep(.02)
        self.box = region(self.handle)
        self.active = True
        self.check()


class MouseInput(c.Structure):
    _fields_ = [('dx', w.LONG), ('dy', w.LONG), ('data', w.DWORD),
                ('flags', w.DWORD), ('time', w.DWORD), ('extra', c.c_size_t)]


class Input(c.Structure):
    _fields_ = [('kind', w.DWORD), ('mouse', MouseInput)]


def error_detail(code):
    return f"WinError {code}: {c.FormatError(code).strip()}" if code else "Windows không trả mã lỗi"


def aim_ground(guard, target, confirmation):
    if confirmation != "CLICK" or not guard.active:
        raise ValueError("Chưa xác nhận")
    x, y, w0, h0 = target
    px, py = x + w0 // 2, y + h0 // 2
    guard.check()
    point = w.POINT(guard.box["left"] + px, guard.box["top"] + py)
    if u.WindowFromPoint(point) != guard.handle:
        raise ValueError("Điểm đã chọn bị che")
    if any(u.GetAsyncKeyState(k) & 0x8000 for k in (1, 2, 4)):
        raise ValueError("Đang giữ chuột")
    guard.check()
    c.set_last_error(0)
    if not u.SetCursorPos(point.x, point.y):
        code = c.get_last_error()
        raise ValueError(f"SetCursorPos thất bại tại desktop ({point.x}, {point.y}), "
                         f"game ({px}, {py}). {error_detail(code)}. Chưa gửi click.")
    return px, py, 1, 1


def click_once(guard, target, confirmation):
    if confirmation != "CLICK" or not guard.active:
        raise ValueError("Chưa xác nhận")
    x, y, width, height = target
    events = (Input * 2)(Input(0, MouseInput(flags=2)), Input(0, MouseInput(flags=4)))
    pt = w.POINT()
    guard.check()
    if not u.GetCursorPos(c.byref(pt)) or u.WindowFromPoint(pt) != guard.handle:
        raise ValueError("Con trỏ ngoài cửa sổ")
    px, py = pt.x - guard.box['left'], pt.y - guard.box['top']
    if not (x <= px < x+width and y <= py < y+height):
        raise ValueError("Con trỏ ngoài template")
    if any(u.GetAsyncKeyState(k) & 0x8000 for k in (1, 2, 4, 16, 17, 18, 91, 92)):
        raise ValueError("Đang giữ nút chuột hoặc phím bổ trợ")
    guard.check()
    c.set_last_error(0)
    sent = u.SendInput(2, events, c.sizeof(Input))
    if sent != 2:
        code = c.get_last_error()
        raise ValueError(f"SendInput gửi {sent}/2 sự kiện. {error_detail(code)}. "
                         "Kiểm tra trạng thái nút chuột.")
