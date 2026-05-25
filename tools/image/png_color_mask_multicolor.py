import cv2
import numpy as np


# ============================================================
# CONFIGURATION
# ============================================================

INPUT_IMAGE = "/home/karateka/py_ws/toolforge/data/fedora_logo/fedora_filled.png"
# OUTPUT_IMAGE = "fedora_mask_clean.png"
OUTPUT_IMAGE = "fedora_multimask_black.bmp"

# Target color(s) to keep
TARGET_COLORS_HEX = [
    # "#15E0ED",
    "#000000",
    # "#12DCE9",
]

# Euclidean RGB tolerance
TOLERANCE = 300

# Remove connected regions smaller than this
MIN_REGION_SIZE = 20

# Optional:
# If True -> output pure monochrome
# If False -> preserve original RGB where mask is valid
BINARY_OUTPUT = True


# ============================================================
# UTILITIES
# ============================================================

def hex_to_rgb(hex_color):
    """
    Convert '#RRGGBB' -> np.array([R,G,B])
    """
    hex_color = hex_color.lstrip("#")

    return np.array([
        int(hex_color[0:2], 16),
        int(hex_color[2:4], 16),
        int(hex_color[4:6], 16)
    ], dtype=np.float32)


# ============================================================
# LOAD IMAGE
# ============================================================

# Load INCLUDING alpha channel
img_bgra = cv2.imread(INPUT_IMAGE, cv2.IMREAD_UNCHANGED)

if img_bgra is None:
    raise FileNotFoundError(f"Could not load image: {INPUT_IMAGE}")

# Convert BGRA -> RGBA
img_rgba = cv2.cvtColor(img_bgra, cv2.COLOR_BGRA2RGBA)

# Split channels
img = img_rgba[:, :, :3]      # RGB
alpha = img_rgba[:, :, 3]     # Alpha

# Convert to float for distance computation
img_float = img.astype(np.float32)

height, width, _ = img.shape

print(f"Loaded image: {width}x{height}")

# ============================================================
# CROP TO SQUARE
# ============================================================

height, width, _ = img.shape

if width < height:
    # Remove rows from top/bottom
    diff = height - width

    top_crop = diff // 2
    bottom_crop = diff - top_crop

    img = img[top_crop:height - bottom_crop, :]
    alpha = alpha[top_crop:height - bottom_crop, :]

elif height < width:
    # Remove columns from left/right
    diff = width - height

    left_crop = diff // 2
    right_crop = diff - left_crop

    img = img[:, left_crop:width - right_crop]
    alpha = alpha[:, left_crop:width - right_crop]

# Update dimensions
height, width, _ = img.shape

print(f"Squared image: {width}x{height}")

# Rebuild float version after crop
img_float = img.astype(np.float32)

# ============================================================
# BUILD COLOR MASK
# ============================================================

# Final accumulated mask
final_mask = np.zeros((height, width), dtype=bool)

for hex_color in TARGET_COLORS_HEX:

    target_rgb = hex_to_rgb(hex_color)

    # # Euclidean distance in RGB space
    # dist = np.linalg.norm(img_float - target_rgb, axis=2)

    # # Threshold + alpha validity
    # mask = (dist < TOLERANCE) & (alpha > 10)

    mask = np.all(img == target_rgb.astype(np.uint8), axis=2) & (alpha > 10)

    # Combine masks
    final_mask |= mask

    print(f"Processed color {hex_color}")


# ============================================================
# CONVERT TO BINARY
# ============================================================

binary = (final_mask * 255).astype(np.uint8)


# ============================================================
# REMOVE SMALL CONNECTED COMPONENTS
# ============================================================

num_labels, labels, stats, _ = cv2.connectedComponentsWithStats(
    binary,
    connectivity=8
)

cleaned = np.zeros_like(binary)

for label in range(1, num_labels):

    area = stats[label, cv2.CC_STAT_AREA]

    if area >= MIN_REGION_SIZE:
        cleaned[labels == label] = 255

print(f"Connected components found: {num_labels - 1}")


# ============================================================
# OUTPUT
# ============================================================

if BINARY_OUTPUT:

    output = cleaned

else:
    # Preserve original colors where mask exists
    output = np.zeros_like(img)

    output[cleaned == 255] = img[cleaned == 255]

    # Convert RGB back to BGR for OpenCV saving
    output = cv2.cvtColor(output, cv2.COLOR_RGB2BGR)

output = 255 - output # invert for potrace
cv2.imwrite(OUTPUT_IMAGE, output)

print(f"Saved output to: {OUTPUT_IMAGE}")





# potrace fedora_multimask_cyan.bmp -s -C "#15E0ED" --turdsize 10 --alphamax 1.0 --longcurve -o cyan.svg  









