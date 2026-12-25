import unittest
from unittest.mock import Mock, patch
import numpy as np

from probe.vision import health, match, verify, confident
from probe.win32 import click_once, Guard
from probe.__main__ import run


class Tests(unittest.TestCase):
    def setUp(self):
        self.frame = np.random.default_rng(12).integers(0, 256, (90, 120, 3), np.uint8)
        self.template = self.frame[10:30, 20:40].copy()

    def test_health(self):
        for f in (self.frame, np.zeros_like(self.frame)):
            with self.assertRaises(ValueError):
                health([f, f])
        health([self.frame, 255-self.frame])

    def test_match(self):
        result = match(self.frame, self.template)
        self.assertEqual(result[0], (20, 10, 20, 20))
        self.assertTrue(confident(result))
        self.assertFalse(confident(match(255-self.frame, self.template)))
        self.frame[50:70, 60:80] = self.template
        with self.assertRaises(ValueError):
            verify(result, match(self.frame, self.template))

    def test_bad_crop(self):
        for t in (self.template[:2], np.zeros_like(self.template)):
            with self.assertRaises(ValueError):
                match(self.frame, t)

    @patch("probe.win32.u")
    def test_stop(self, api):
        for key, foreground in [(32768, 1), (0, 2)]:
            guard = Guard.__new__(Guard)
            guard.handle, guard.active, guard.reason = 1, True, None
            api.GetAsyncKeyState.return_value = key
            api.GetForegroundWindow.return_value = foreground
            with self.assertRaises(ValueError):
                click_once(guard, (0, 0, 50, 50), "CLICK")
        api.SendInput.assert_not_called()

    @patch("probe.win32.u")
    def test_confirmation(self, api):
        guard = Mock(active=True, handle=1, box=dict(left=0, top=0))
        api.WindowFromPoint.return_value = 1
        api.GetAsyncKeyState.return_value = 0
        api.SendInput.return_value = 2
        for token, x in [("", 0), ("CLICK", 1)]:
            with self.assertRaises(ValueError):
                click_once(guard, (x, 0, 20, 20), token)
        api.SendInput.assert_not_called()
        click_once(guard, (0, 0, 20, 20), "CLICK")
        api.SendInput.assert_called_once()
        self.assertEqual([e.mouse.flags for e in api.SendInput.call_args.args[1]], [2, 4])

    @patch("sys.argv", ["probe"])
    @patch("builtins.input", return_value="1")
    @patch("probe.__main__.windows", return_value=[(1, "dummy")])
    @patch("probe.__main__.Guard")
    @patch("probe.__main__.mss.MSS")
    @patch("probe.__main__.sample")
    @patch("probe.__main__.cv2.selectROI", return_value=(20, 10, 20, 20))
    @patch("probe.__main__.cv2.destroyAllWindows")
    @patch("probe.__main__.preview")
    @patch("probe.__main__.save")
    @patch("probe.__main__.Path.mkdir")
    @patch("probe.__main__.click_once")
    def test_default(self, click, mkdir, save, preview, destroy, roi, sample, *args):
        sample.return_value = self.frame
        run()
        click.assert_not_called()
        preview.assert_called_once()

    @patch("probe.win32.u")
    def test_ground(self, api):
        from probe.win32 import aim_ground
        guard = Mock(active=True, handle=7, box=dict(left=-500, top=100))
        target = (30, 50, 81, 60)
        api.GetAsyncKeyState.return_value = 0
        api.WindowFromPoint.return_value = 9
        for token in ("", "CLICK"):
            with self.assertRaises(ValueError):
                aim_ground(guard, target, token)
        api.SetCursorPos.assert_not_called()
        api.WindowFromPoint.return_value = 7
        pixel = aim_ground(guard, target, "CLICK")
        self.assertEqual(pixel, (70, 80, 1, 1))
        api.SetCursorPos.assert_called_once_with(-430, 180)
        with self.assertRaises(ValueError):
            click_once(guard, pixel, "CLICK")
        api.SendInput.assert_not_called()

    @patch("probe.win32.u")
    def test_position_failure(self, api):
        import ctypes
        from probe.win32 import aim_ground
        guard = Mock(active=True, handle=7, box=dict(left=100, top=50))
        api.WindowFromPoint.return_value = 7
        api.GetAsyncKeyState.return_value = 0
        for code, message in [(5, "WinError 5"), (0, "Windows")]:
            def fail(x, y):
                ctypes.set_last_error(code)
                return 0
            api.SetCursorPos.side_effect = fail
            with self.assertRaisesRegex(ValueError, message):
                aim_ground(guard, (410, 322, 101, 71), "CLICK")
            api.SetCursorPos.assert_called_with(560, 407)
        api.SendInput.assert_not_called()
