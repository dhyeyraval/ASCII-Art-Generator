from PIL import Image, ImageDraw, ImageFont, ImageEnhance
import math
import numpy as np

def to_numpy_rgb(img):
    arr = np.asarray(img, dtype=np.uint8)
    return arr

def luminance_simple(block_rgb):
    if block_rgb.size == 0:
        return 0.5  # neutral brightness fallback
    x = block_rgb.astype(np.float32) / 255.0
    R, G, B = x[..., 0], x[..., 1], x[..., 2]
    L = 0.299*R + 0.587*G + 0.114*B
    return float(L.mean())

def L_to_char(L):
    if math.isnan(L):
        L = 0.5
    idx = int((1.0 - L) * (N - 1) + 1e-6)
    return ramp[idx]

img = Image.open("test.jpg")

print(img.size, img.mode)

img = img.convert("RGB")

enhancer = ImageEnhance.Contrast(img)
img = enhancer.enhance(1.5)

target_width = 2000
W, H = img.size
target_height = round(H * (target_width / W))
img_resized = img.resize((target_width, target_height), Image.LANCZOS)

img_resized.save("resized_image.jpg")

arr = to_numpy_rgb(img_resized)
H, W, _ = arr.shape

C = 240 # columns
a = 2.0

block_w = max(1, W // C)
block_h = max(1, round(block_w * a))
rows = max(1, H // block_h)

print(f"Grid: {rows} x {C}, block: {block_w} x {block_h} pixels")

grid_L = np.zeros((rows, C), dtype=np.float32)

for r in range(rows):
    for c in range(C):
        y0 = r * block_h
        x0 = c * block_w
        y1 = min(y0 + block_h, H)
        x1 = min(x0 + block_w, W)
        block = arr[y0:y1, x0:x1, :]
        grid_L[r, c] = luminance_simple(block)

ramp = " .:-=+*#%@"

N = len(ramp)

lines = []
for r in range(rows):
    chars = [L_to_char(grid_L[r, c]) for c in range(C)]
    lines.append("".join(chars))
ascii_text = "\n".join(lines)

font_path = "C:\\Windows\\Fonts\\consola.ttf"
font_size = 14
font = ImageFont.truetype(font_path, font_size)

bbox = font.getbbox("A")
glyph_w = bbox[2] - bbox[0]

ascent, descent = font.getmetrics()
line_h = ascent + descent

print("glyph_w:", glyph_w, "line_h:", line_h)

pad = 10
out_w = pad*2 + glyph_w * C
out_h = pad*2 + line_h * rows

out = Image.new("RGB", (out_w, out_h), "black")
draw = ImageDraw.Draw(out)

y = pad
for line in lines:
    draw.text((pad, y), line, fill="white", font=font)
    y += line_h

out.save("ascii.png")