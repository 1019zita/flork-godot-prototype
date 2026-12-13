"""
pixel_canvas.py - Core Pixel Art drawing primitives and canvas utility.
"""

from PIL import Image, ImageDraw
import math

# Common Color Palette
COLOR_TRANS = (0, 0, 0, 0)
COLOR_BLACK = (24, 24, 27, 255)       # Soft rich black outline (#18181B)
COLOR_DARK_GRAY = (63, 63, 70, 255)   # #3F3F46
COLOR_MID_GRAY = (113, 113, 122, 255) # #71717A
COLOR_LIGHT_GRAY = (226, 232, 240, 255)# #E2E8F0
COLOR_WHITE = (255, 255, 255, 255)
COLOR_OFF_WHITE = (248, 250, 252, 255)

# Jade & Emerald Palette
JADE_SPECULAR = (240, 253, 244, 255)
JADE_HIGH = (74, 222, 128, 255)
JADE_MID = (22, 163, 74, 255)
JADE_DEEP = (21, 128, 61, 255)
JADE_DARK = (20, 83, 45, 255)
JADE_OUTLINE = (6, 78, 59, 255)

# Wood Palette
WOOD_HIGH = (217, 119, 6, 255)
WOOD_MID = (180, 83, 9, 255)
WOOD_DARK = (120, 53, 15, 255)
WOOD_DEEP = (69, 26, 3, 255)

# Cloth Palette
CLOTH_HIGH = (148, 163, 184, 255)
CLOTH_MID = (100, 116, 139, 255)
CLOTH_DARK = (71, 85, 105, 255)
CLOTH_DEEP = (51, 65, 85, 255)

class PixelCanvas:
    def __init__(self, width: int, height: int):
        self.width = width
        self.height = height
        self.image = Image.new("RGBA", (width, height), COLOR_TRANS)
        self.draw = ImageDraw.Draw(self.image)

    def set_pixel(self, x: int, y: int, color):
        if 0 <= x < self.width and 0 <= y < self.height:
            self.image.putpixel((x, y), color)

    def get_pixel(self, x: int, y: int):
        if 0 <= x < self.width and 0 <= y < self.height:
            return self.image.getpixel((x, y))
        return COLOR_TRANS

    def hline(self, x0: int, x1: int, y: int, color):
        if 0 <= y < self.height:
            start = max(0, min(x0, x1))
            end = min(self.width - 1, max(x0, x1))
            for x in range(start, end + 1):
                self.image.putpixel((x, y), color)

    def vline(self, x: int, y0: int, y1: int, color):
        if 0 <= x < self.width:
            start = max(0, min(y0, y1))
            end = min(self.height - 1, max(y0, y1))
            for y in range(start, end + 1):
                self.image.putpixel((x, y), color)

    def rect(self, x: int, y: int, w: int, h: int, fill=None, outline=None):
        if fill:
            for py in range(y, y + h):
                self.hline(x, x + w - 1, py, fill)
        if outline:
            self.hline(x, x + w - 1, y, outline)
            self.hline(x, x + w - 1, y + h - 1, outline)
            self.vline(x, y, y + h - 1, outline)
            self.vline(x + w - 1, y, y + h - 1, outline)

    def line(self, x0: int, y0: int, x1: int, y1: int, color, width=1):
        # Bresenham's line algorithm
        dx = abs(x1 - x0)
        dy = abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx - dy
        x, y = x0, y0
        while True:
            if width == 1:
                self.set_pixel(x, y, color)
            else:
                for ox in range(-(width // 2), (width + 1) // 2):
                    for oy in range(-(width // 2), (width + 1) // 2):
                        self.set_pixel(x + ox, y + oy, color)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 > -dy:
                err -= dy
                x += sx
            if e2 < dx:
                err += dx
                y += sy

    def ellipse(self, cx: int, cy: int, rx: int, ry: int, fill=None, outline=None):
        # Draw pixel ellipse with integer grid
        for y in range(cy - ry, cy + ry + 1):
            for x in range(cx - rx, cx + rx + 1):
                if rx > 0 and ry > 0:
                    d = ((x - cx) ** 2) / (rx ** 2) + ((y - cy) ** 2) / (ry ** 2)
                    if d <= 1.0:
                        if fill:
                            self.set_pixel(x, y, fill)
        if outline:
            # Detect edge pixels
            edge_pts = []
            for y in range(cy - ry - 1, cy + ry + 2):
                for x in range(cx - rx - 1, cx + rx + 2):
                    if 0 <= x < self.width and 0 <= y < self.height:
                        d = ((x - cx) ** 2) / (rx ** 2) + ((y - cy) ** 2) / (ry ** 2) if (rx > 0 and ry > 0) else 99
                        if d <= 1.0:
                            # Check 4-neighbors
                            is_edge = False
                            for nx, ny in ((x+1, y), (x-1, y), (x, y+1), (x, y-1)):
                                nd = ((nx - cx) ** 2) / (rx ** 2) + ((ny - cy) ** 2) / (ry ** 2) if (rx > 0 and ry > 0) else 99
                                if nd > 1.0:
                                    is_edge = True
                                    break
                            if is_edge:
                                edge_pts.append((x, y))
            for px, py in edge_pts:
                self.set_pixel(px, py, outline)

    def draw_bitmap(self, x0: int, y0: int, bitmap_lines: list[str], palette: dict):
        for r, line in enumerate(bitmap_lines):
            for c, ch in enumerate(line):
                if ch in palette and palette[ch] is not None:
                    self.set_pixel(x0 + c, y0 + r, palette[ch])

    def save(self, filepath: str):
        self.image.save(filepath, "PNG")
