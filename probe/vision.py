import cv2
import numpy as np


def health(frames):
    if any(f.size == 0 or np.percentile(f, 99.5) < 12 for f in frames):
        raise ValueError("Ảnh đen hoặc quá tối")
    if all(np.array_equal(frames[0], f) for f in frames[1:]):
        raise ValueError("Ảnh tĩnh, có thể treo. Hãy thử khi có chuyển động.")


def match(frame, template):
    h, w = template.shape[:2]
    if min(h, w) < 12 or h > frame.shape[0] or w > frame.shape[1]:
        raise ValueError("Kích thước template không hợp lệ")
    if template.std(axis=(0, 1)).max() < 8:
        raise ValueError("Template thiếu chi tiết")
    scores = cv2.matchTemplate(frame, template, cv2.TM_CCOEFF_NORMED)
    _, best, _, (x, y) = cv2.minMaxLoc(scores)
    scores[max(0, y-h//2):y+h//2+1, max(0, x-w//2):x+w//2+1] = -1
    second = float(scores.max())
    return (x, y, w, h), best, second


def confident(result):
    _, best, second = result
    return best >= .92 and best - second >= .06


def verify(previous, current):
    if not confident(previous) or not confident(current) or previous[0] != current[0]:
        raise ValueError("Nhận diện không chắc chắn hoặc mục tiêu đã di chuyển")
