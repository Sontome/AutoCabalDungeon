"""Interactive desktop smoke test. No input injection."""
from probe.win32 import windows, region
from probe.vision import match, confident, health
import cv2
import numpy as np
import mss

name = "Probe smoke test"
image = np.random.default_rng(4).integers(0, 256, (300, 500, 3), dtype=np.uint8)
cv2.imshow(name, image)
cv2.waitKey(500)
handle = next(h for h, title in windows() if title == name)
frames = []
with mss.MSS() as camera:
    for i in range(3):
        image[:60] = i * 100
        cv2.imshow(name, image)
        cv2.waitKey(250)
        frames.append(np.asarray(camera.grab(region(handle)))[:, :, :3].copy())
health(frames)
result = match(frames[-1], image[100:160, 100:180])
print(result)
assert confident(result)
cv2.destroyAllWindows()
