import time
import numpy as np
from .vision import health


def grab(camera, guard):
    guard.check()
    frame = np.asarray(camera.grab(guard.box))[:, :, :3].copy()
    guard.check()
    return frame


def sample(camera, guard):
    if not guard.active:
        guard.arm()
    frames = []
    for _ in range(4):
        time.sleep(.35)
        frames.append(grab(camera, guard))
    health(frames)
    return frames[-1]
