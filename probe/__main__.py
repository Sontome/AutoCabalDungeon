import argparse
import sys
import time
from datetime import datetime
from pathlib import Path

from .win32 import Guard, aim_ground, click_once, windows
import cv2
import mss
import numpy as np

from .capture import grab, sample
from .vision import confident, match, verify


def save(path, frame):
    cv2.imencode(".png", frame)[1].tofile(path)


def preview(frame, template, folder, guard, ground=None):
    result = match(frame, template)
    (x, y, w, h), score, second = result
    print(f"Vùng {result[0]} | điểm {score:.4f} | kế tiếp {second:.4f}")
    marked = frame.copy()
    color = (0, 255, 0) if confident(result) else (0, 0, 255)
    cv2.rectangle(marked, (x, y), (x+w-1, y+h-1), color, 2)
    if ground is not None:
        if result[0] != ground:
            raise ValueError("Vùng đất đã di chuyển")
        point = (x+w//2, y+h//2)
        cv2.drawMarker(marked, point, (0, 255, 255), cv2.MARKER_CROSS, 19, 2)
        print("Tâm click trong game", point)
    save(folder / "match.png", marked)
    print("Xem vùng khớp. Nhấn Enter để đóng hoặc Esc để hủy.")
    cv2.imshow("Match", marked)
    while True:
        guard.check()
        key = cv2.waitKey(30)
        if key == 13:
            break
        if key == 27 or cv2.getWindowProperty("Match", cv2.WND_PROP_VISIBLE) < 1:
            raise ValueError("Hủy")
    cv2.destroyAllWindows()
    verify(result, result)
    return result


def run():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    parser = argparse.ArgumentParser()
    parser.add_argument("--template", type=Path)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--test-click", action="store_true")
    mode.add_argument("--ground", action="store_true", help="Chọn vùng đất, thử click vào tâm sau xác nhận")
    args = parser.parse_args()
    if args.ground and args.template:
        parser.error("--ground cần chọn vùng mới, không dùng --template")
    ground = None
    choices = windows()
    for i, (handle, title) in enumerate(choices, 1):
        print(i, hex(handle), title)
    index = int(input("Số cửa sổ game: "))
    if not 1 <= index <= len(choices):
        raise ValueError("Sai số cửa sổ")
    handle, title = choices[index-1]
    guard = Guard(handle)
    folder = Path("artifacts") / datetime.now().strftime("%Y%m%d-%H%M%S-%f")
    folder.mkdir(parents=True)
    print("Thư mục ảnh", folder)
    with mss.MSS() as camera:
        frame = sample(camera, guard)
        guard.active = False
        save(folder / "screen.png", frame)
        if args.template:
            template = cv2.imdecode(np.fromfile(args.template, np.uint8), cv2.IMREAD_COLOR)
            if template is None:
                raise ValueError("Không đọc được template")
        else:
            if args.ground:
                print("Kéo vùng đất có chi tiết, tâm là điểm đến. Enter để chọn, C để hủy.")
            else:
                print("Kéo chọn template rồi Enter, C để hủy.")
            x, y, w, h = cv2.selectROI("Crop", frame, False, False)
            cv2.destroyAllWindows()
            guard.check()
            if not w or not h:
                raise ValueError("Hủy cắt")
            template = frame[y:y+h, x:x+w].copy()
            if args.ground:
                ground = (x, y, w, h)
            save(folder / "template.png", template)
            frame = sample(camera, guard)
            guard.active = False
        result = preview(frame, template, folder, guard, ground)
        if not (args.test_click or args.ground):
            print("Dry-run hoàn tất. Không gửi input.")
            return
        if args.ground:
            print("Sẽ đưa chuột tới dấu + vàng và click trái một lần trong", title)
            print("Sau khi xác nhận, Alt+Tab về game rồi thả chuột. F12 để hủy.")
        else:
            print("Một click trái tại con trỏ trong vùng xanh của", title)
            print("Sau khi chuyển lại game, đặt chuột trong vùng đó trong 4 giây.")
        confirmation = input("Gõ CLICK để đồng ý, Enter để hủy: ")
        guard.check()
        if confirmation != "CLICK":
            return
        guard.arm()
        deadline = time.monotonic() + 4
        while time.monotonic() < deadline:
            guard.check()
            time.sleep(.02)
        before = sample(camera, guard)
        verify(result, match(before, template))
        target = result[0]
        if args.ground:
            target = aim_ground(guard, target, confirmation)
            time.sleep(.25)
        latest = grab(camera, guard)
        verify(result, match(latest, template))
        click_once(guard, target, confirmation)
        print("Đã gửi một click. Quan sát phản hồi trong game.")
        time.sleep(.8)
        after = grab(camera, guard)
        guard.active = False
        save(folder / "before.png", latest)
        save(folder / "after.png", after)
        print("Tỷ lệ pixel thay đổi", f"{np.any(latest != after, axis=2).mean():.2%}",
              "Hãy đối chiếu với phản hồi mong đợi.")


if __name__ == "__main__":
    try:
        run()
    except (ValueError, OSError, cv2.error, mss.exception.ScreenShotError) as exc:
        raise SystemExit(f"Dừng: {exc}")
    finally:
        cv2.destroyAllWindows()
