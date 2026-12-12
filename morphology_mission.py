import os
import cv2
import numpy as np

# run from the folder that contains this script
os.chdir(os.path.dirname(os.path.abspath(__file__)))

MESSAGE_FILE = "mission1_secret_message (1).png"
COINS_FILE = "mission2_aliens_and_coins.png"
CLEAN_FILE = "mission1_truth.png"


def load(path):
    """Read an image and return it with white objects on a black background."""
    img = cv2.imread(path, cv2.IMREAD_GRAYSCALE)
    if img is None:
        raise FileNotFoundError(path)
    return cv2.threshold(img, 127, 255, cv2.THRESH_BINARY_INV)[1]


# ---------- Mission 1: Rescue the Message ----------
noisy = load(MESSAGE_FILE)
clean = load(CLEAN_FILE)


def score(img):
    """Number of wrong pixels (lower is better)."""
    return int(np.sum(img != clean))


shapes = {"rect": cv2.MORPH_RECT, "ellipse": cv2.MORPH_ELLIPSE, "cross": cv2.MORPH_CROSS}
orders = {"close->open": (cv2.MORPH_CLOSE, cv2.MORPH_OPEN),
          "open->close": (cv2.MORPH_OPEN, cv2.MORPH_CLOSE)}

results = []
for shape_name, shape in shapes.items():
    for size in (2, 3, 5):
        kernel = cv2.getStructuringElement(shape, (size, size))
        for order_name, ops in orders.items():
            out = noisy
            for op in ops:
                out = cv2.morphologyEx(out, op, kernel)
            results.append((score(out), shape_name, size, order_name, out))

results.sort(key=lambda r: r[0])
print("Mission 1 - wrong pixels before:", score(noisy))
for s, shape_name, size, order_name, _ in results:
    print(f"  {shape_name:8s} {size}x{size}  {order_name}: {s}")

s, shape_name, size, order_name, best = results[0]
print(f"BEST: {s} with {shape_name} {size}x{size}, {order_name}")
cv2.imwrite("message_clean.png", 255 - best)

# ---------- Mission 2a: Coin sieve ----------
coins = load(COINS_FILE)
disk = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (25, 25))  # radius 12
big = cv2.morphologyEx(coins, cv2.MORPH_OPEN, disk)
print("Large + medium coins:", cv2.connectedComponents(big)[0] - 1)
cv2.imwrite("coins_sieved.png", 255 - big)

# ---------- Mission 2b: Alien hunt (hit-or-miss) ----------
# 1 = must be object, -1 = must be background
key = -np.ones((20, 20), dtype=np.int8)
key[1:19, 7:13] = 1   # vertical arm of the +
key[7:13, 1:19] = 1   # horizontal arm of the +

hits = cv2.morphologyEx(coins, cv2.MORPH_HITMISS, key)
print("+ aliens found:", cv2.connectedComponents(hits)[0] - 1)

marked = cv2.cvtColor(255 - coins, cv2.COLOR_GRAY2BGR)
for y, x in zip(*np.nonzero(hits)):
    cv2.circle(marked, (int(x), int(y)), 15, (0, 0, 255), 2)
cv2.imwrite("aliens_found.png", marked)