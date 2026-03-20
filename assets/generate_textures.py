#!/usr/bin/env python3
"""Generate urban/city textures for a retro FPS set in a post-Soviet district."""

import random
import math
from PIL import Image, ImageDraw

random.seed(42)
OUT = "/home/kali/btc/doom/assets"
SIZE = 64

def clamp(v, lo=0, hi=255):
    return max(lo, min(hi, int(v)))

def noise(base, amt=12):
    return clamp(base + random.randint(-amt, amt))

def grey_noise(base, amt=12):
    v = noise(base, amt)
    return (v, v, v, 255)

# ─────────────────────────────────────────────
# 1. tex_panel.png — Soviet panel building wall
# ─────────────────────────────────────────────
def gen_panel():
    img = Image.new("RGBA", (SIZE, SIZE))
    for y in range(SIZE):
        for x in range(SIZE):
            base = random.randint(145, 165)
            # Weathered stain streaks — vertical drip marks
            if random.random() < 0.03:
                base -= random.randint(10, 25)
            # Slight horizontal banding for cast-panel look
            base += int(math.sin(y * 0.3) * 4)
            r = clamp(base + random.randint(-8, 8))
            g = clamp(base + random.randint(-6, 6))
            b = clamp(base + random.randint(-6, 8))
            img.putpixel((x, y), (r, g, b, 255))
    # Horizontal seams every 16 px
    draw = ImageDraw.Draw(img)
    for sy in [15, 16, 31, 32, 47, 48, 63]:
        for x in range(SIZE):
            darkness = random.randint(95, 120)
            if sy in (16, 32, 48):
                darkness = random.randint(110, 130)  # lighter line below seam
            img.putpixel((x, sy), (darkness, darkness, clamp(darkness + 2), 255))
    # Extra weathering: water stain patches
    for _ in range(6):
        cx, cy = random.randint(0, 63), random.randint(0, 63)
        radius = random.randint(4, 10)
        for dy in range(-radius, radius + 1):
            for dx in range(-radius, radius + 1):
                nx, ny = cx + dx, cy + dy
                if 0 <= nx < SIZE and 0 <= ny < SIZE:
                    dist = math.sqrt(dx*dx + dy*dy)
                    if dist < radius and random.random() < 0.6:
                        r, g, b, a = img.getpixel((nx, ny))
                        darken = int((1 - dist / radius) * random.randint(8, 18))
                        img.putpixel((nx, ny), (clamp(r - darken), clamp(g - darken), clamp(b - darken + 2), 255))
    img.save(f"{OUT}/tex_panel.png")
    print("  tex_panel.png")

# ─────────────────────────────────────────────
# 2. tex_window.png — Wall with window
# ─────────────────────────────────────────────
def gen_window():
    img = Image.new("RGBA", (SIZE, SIZE))
    for y in range(SIZE):
        for x in range(SIZE):
            # Concrete wall base
            base = random.randint(145, 165)
            r = clamp(base + random.randint(-8, 8))
            g = clamp(base + random.randint(-6, 6))
            b = clamp(base + random.randint(-6, 8))
            img.putpixel((x, y), (r, g, b, 255))
    # Window region: rows 16-48, cols 12-52
    wx1, wy1, wx2, wy2 = 12, 16, 52, 48
    # White frame (2px thick)
    draw = ImageDraw.Draw(img)
    for t in range(2):
        for x in range(wx1 - t, wx2 + t + 1):
            for yy in [wy1 - t, wy2 + t]:
                if 0 <= x < SIZE and 0 <= yy < SIZE:
                    v = noise(220, 10)
                    img.putpixel((x, yy), (v, v, clamp(v + 5), 255))
        for y in range(wy1 - t, wy2 + t + 1):
            for xx in [wx1 - t, wx2 + t]:
                if 0 <= xx < SIZE and 0 <= y < SIZE:
                    v = noise(220, 10)
                    img.putpixel((xx, y), (v, v, clamp(v + 5), 255))
    # Window cross-bar (center vertical and horizontal divider)
    for y in range(wy1, wy2 + 1):
        for dx in range(-1, 1):
            xx = (wx1 + wx2) // 2 + dx
            v = noise(210, 8)
            img.putpixel((xx, y), (v, v, clamp(v + 5), 255))
    for x in range(wx1, wx2 + 1):
        yy = (wy1 + wy2) // 2
        v = noise(210, 8)
        img.putpixel((x, yy), (v, v, clamp(v + 5), 255))
    # Dark glass with slight blue tint
    for y in range(wy1 + 1, wy2):
        for x in range(wx1 + 1, wx2):
            if abs(x - (wx1 + wx2) // 2) <= 1:
                continue  # skip crossbar
            if y == (wy1 + wy2) // 2:
                continue
            r = noise(18, 8)
            g = noise(22, 8)
            b = noise(42, 12)
            # Reflection highlight — top-left area
            if y < wy1 + 10 and x < wx1 + 14:
                boost = int((1 - (y - wy1) / 10) * (1 - (x - wx1) / 14) * 45)
                r = clamp(r + boost)
                g = clamp(g + boost)
                b = clamp(b + boost + 10)
            img.putpixel((x, y), (r, g, b, 255))
    # Seam lines on concrete (above and below window)
    for sy in [7, 8, 55, 56]:
        for x in range(SIZE):
            v = noise(115, 8)
            img.putpixel((x, sy), (v, v, v, 255))
    img.save(f"{OUT}/tex_window.png")
    print("  tex_window.png")

# ─────────────────────────────────────────────
# 3. tex_asphalt.png — Road/sidewalk
# ─────────────────────────────────────────────
def gen_asphalt():
    img = Image.new("RGBA", (SIZE, SIZE))
    for y in range(SIZE):
        for x in range(SIZE):
            base = random.randint(52, 68)
            # Fine gravel noise
            if random.random() < 0.15:
                base += random.randint(5, 15)
            r = clamp(base + random.randint(-6, 6))
            g = clamp(base + random.randint(-6, 6))
            b = clamp(base + random.randint(-5, 5))
            img.putpixel((x, y), (r, g, b, 255))
    # Crack lines
    # Diagonal crack
    cx, cy = random.randint(5, 20), 0
    for i in range(SIZE + 20):
        cx += random.choice([-1, 0, 0, 1, 1])
        cy += 1
        if 0 <= cx < SIZE and 0 <= cy < SIZE:
            v = noise(30, 6)
            img.putpixel((cx, cy), (v, v, v, 255))
            if cx + 1 < SIZE and random.random() < 0.4:
                img.putpixel((cx + 1, cy), (noise(35, 5), noise(35, 5), noise(35, 5), 255))
    # Horizontal crack
    cy2 = random.randint(35, 50)
    cx2 = 0
    for i in range(SIZE):
        cy2 += random.choice([-1, 0, 0, 0, 1])
        cy2 = clamp(cy2, 30, 60)
        cx2 += 1
        if 0 <= cx2 < SIZE and 0 <= cy2 < SIZE:
            v = noise(32, 6)
            img.putpixel((cx2, cy2), (v, v, v, 255))
    # Small pothole patch
    px, py = random.randint(30, 50), random.randint(10, 30)
    for dy in range(-3, 4):
        for dx in range(-4, 5):
            if dx*dx + dy*dy < 14:
                nx, ny = px + dx, py + dy
                if 0 <= nx < SIZE and 0 <= ny < SIZE:
                    v = noise(40, 6)
                    img.putpixel((nx, ny), (v, v, clamp(v - 2), 255))
    img.save(f"{OUT}/tex_asphalt.png")
    print("  tex_asphalt.png")

# ─────────────────────────────────────────────
# 4. tex_grass.png — Grass ground
# ─────────────────────────────────────────────
def gen_grass():
    img = Image.new("RGBA", (SIZE, SIZE))
    for y in range(SIZE):
        for x in range(SIZE):
            # Mix of greens
            r = noise(38, 12)
            g = noise(65, 15)
            b = noise(28, 10)
            # Occasional brown dirt patches
            if random.random() < 0.12:
                r = noise(75, 10)
                g = noise(58, 10)
                b = noise(35, 8)
            img.putpixel((x, y), (r, g, b, 255))
    # Larger dirt patches
    for _ in range(3):
        cx, cy = random.randint(10, 54), random.randint(10, 54)
        radius = random.randint(3, 7)
        for dy in range(-radius, radius + 1):
            for dx in range(-radius, radius + 1):
                if dx*dx + dy*dy < radius * radius and random.random() < 0.7:
                    nx, ny = cx + dx, cy + dy
                    if 0 <= nx < SIZE and 0 <= ny < SIZE:
                        r = noise(80, 12)
                        g = noise(62, 10)
                        b = noise(38, 8)
                        img.putpixel((nx, ny), (r, g, b, 255))
    # Darker grass clumps for variety
    for _ in range(5):
        cx, cy = random.randint(5, 59), random.randint(5, 59)
        for dy in range(-2, 3):
            for dx in range(-2, 3):
                if random.random() < 0.6:
                    nx, ny = cx + dx, cy + dy
                    if 0 <= nx < SIZE and 0 <= ny < SIZE:
                        r = noise(30, 8)
                        g = noise(50, 10)
                        b = noise(20, 6)
                        img.putpixel((nx, ny), (r, g, b, 255))
    img.save(f"{OUT}/tex_grass.png")
    print("  tex_grass.png")

# ─────────────────────────────────────────────
# 5. tex_fence.png — Metal fence (transparent bg)
# ─────────────────────────────────────────────
def gen_fence():
    img = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 0))
    bar_positions = list(range(0, SIZE, 8))  # every 8 px
    # Vertical bars (3px wide)
    for bx in bar_positions:
        for y in range(SIZE):
            for dx in range(-1, 2):
                x = bx + dx
                if 0 <= x < SIZE:
                    base = 70 + dx * 12  # slight shading for 3D look
                    r = noise(base, 8)
                    g = noise(base, 8)
                    b = noise(base + 3, 8)
                    img.putpixel((x, y), (r, g, b, 255))
    # Horizontal rails at top (rows 2-4) and bottom (rows 59-61)
    for y_range in [range(2, 5), range(59, 62)]:
        for y in y_range:
            for x in range(SIZE):
                base = 75 + (y % 3 - 1) * 10
                r = noise(base, 8)
                g = noise(base, 8)
                b = noise(base + 3, 8)
                img.putpixel((x, y), (r, g, b, 255))
    # Pointed tips at top of each bar
    for bx in bar_positions:
        if 0 <= bx < SIZE:
            v = noise(85, 8)
            img.putpixel((bx, 0), (v, v, v, 255))
            img.putpixel((bx, 1), (v, v, v, 255))
    img.save(f"{OUT}/tex_fence.png")
    print("  tex_fence.png")

# ─────────────────────────────────────────────
# 6. tex_door.png — Soviet entrance door
# ─────────────────────────────────────────────
def gen_door():
    img = Image.new("RGBA", (SIZE, SIZE))
    # Fill with brown-ish metal base
    for y in range(SIZE):
        for x in range(SIZE):
            r = noise(95, 10)
            g = noise(65, 8)
            b = noise(42, 8)
            img.putpixel((x, y), (r, g, b, 255))
    # Darker frame (4px border)
    for y in range(SIZE):
        for x in range(SIZE):
            if x < 4 or x >= 60 or y < 4 or y >= 60:
                r = noise(55, 8)
                g = noise(38, 6)
                b = noise(28, 6)
                img.putpixel((x, y), (r, g, b, 255))
    # Door panels — slight indentation (two panels)
    for panel_y in [(10, 38), (42, 56)]:
        py1, py2 = panel_y
        for y in range(py1, py2):
            for x in range(10, 54):
                if y == py1 or y == py2 - 1 or x == 10 or x == 53:
                    # Panel edge — darker
                    r = noise(65, 6)
                    g = noise(45, 6)
                    b = noise(32, 5)
                    img.putpixel((x, y), (r, g, b, 255))
                else:
                    # Panel interior — slightly different shade
                    r = noise(88, 10)
                    g = noise(60, 8)
                    b = noise(40, 7)
                    img.putpixel((x, y), (r, g, b, 255))
    # Small window at top of door (rows 12-24, cols 18-46)
    for y in range(12, 25):
        for x in range(18, 46):
            if y == 12 or y == 24 or x == 18 or x == 45:
                v = noise(120, 8)
                img.putpixel((x, y), (v, v, clamp(v + 5), 255))
            else:
                r = noise(25, 8)
                g = noise(30, 8)
                b = noise(50, 10)
                # Slight reflection
                if y < 17 and x < 28:
                    boost = int((1 - (y - 12) / 6) * 25)
                    r = clamp(r + boost)
                    g = clamp(g + boost)
                    b = clamp(b + boost + 8)
                img.putpixel((x, y), (r, g, b, 255))
    # Door handle (right side, middle)
    for y in range(38, 46):
        for x in range(46, 50):
            r = noise(140, 10)
            g = noise(135, 10)
            b = noise(120, 10)
            img.putpixel((x, y), (r, g, b, 255))
    # Handle knob
    for dy in range(-2, 3):
        for dx in range(-2, 3):
            if dx*dx + dy*dy <= 5:
                nx, ny = 48 + dx, 42 + dy
                if 0 <= nx < SIZE and 0 <= ny < SIZE:
                    v = noise(160, 10)
                    img.putpixel((nx, ny), (v, clamp(v - 5), clamp(v - 15), 255))
    # Keyhole
    for dy in range(-1, 2):
        for dx in range(-1, 1):
            nx, ny = 47 + dx, 48 + dy
            if 0 <= nx < SIZE and 0 <= ny < SIZE:
                img.putpixel((nx, ny), (noise(25, 5), noise(25, 5), noise(25, 5), 255))
    img.save(f"{OUT}/tex_door.png")
    print("  tex_door.png")

# ─────────────────────────────────────────────
# 7. decor_bush.png — Green bush sprite
# ─────────────────────────────────────────────
def gen_bush():
    img = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 0))
    # Bush: bottom-center aligned, ~40px wide, ~32px tall
    cx, cy = 32, 48  # center-bottom reference
    bush_w, bush_h = 40, 32
    # Build bush shape with overlapping ellipses
    def in_bush(x, y):
        # Main body
        dx = (x - cx) / (bush_w / 2)
        dy = (y - (cy - bush_h / 2)) / (bush_h / 2)
        if dx*dx + dy*dy < 1.0:
            return True
        # Extra bumps on top for organic look
        for ox, oy, r in [(-8, -14, 8), (6, -16, 9), (-2, -18, 7), (10, -10, 7), (-12, -8, 6)]:
            ddx = x - (cx + ox)
            ddy = y - (cy - bush_h//2 + oy)
            if ddx*ddx + ddy*ddy < r*r:
                return True
        return False

    for y in range(SIZE):
        for x in range(SIZE):
            if in_bush(x, y):
                # Distance from center for shading
                dx = x - cx
                dy = y - (cy - bush_h // 2)
                dist = math.sqrt(dx*dx + dy*dy)
                # Darker toward interior/bottom, lighter on top-right
                shade = clamp(int(55 - dist * 0.5 + dx * 0.3 - dy * 0.4), 30, 75)
                r = noise(shade - 20, 10)
                g = noise(shade, 12)
                b = noise(shade - 30, 8)
                img.putpixel((x, y), (clamp(r), clamp(g), clamp(b), 255))
    img.save(f"{OUT}/decor_bush.png")
    print("  decor_bush.png")

# ─────────────────────────────────────────────
# 8. decor_tree.png — Tree sprite
# ─────────────────────────────────────────────
def gen_tree():
    img = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 0))
    # Trunk: 8px wide, bottom half (y 32-63), centered at x=32
    trunk_x1, trunk_x2 = 28, 36
    for y in range(32, 64):
        for x in range(trunk_x1, trunk_x2):
            # Brown bark
            base_r = 75 + (x - trunk_x1) * 3  # slight roundness shading
            base_g = 50 + (x - trunk_x1) * 2
            base_b = 30
            # Bark texture — horizontal lines
            if y % 4 == 0:
                base_r -= 12
                base_g -= 8
                base_b -= 5
            r = noise(base_r, 8)
            g = noise(base_g, 6)
            b = noise(base_b, 5)
            img.putpixel((x, y), (r, g, b, 255))

    # Foliage: round blob centered at (32, 18), radius ~20
    foliage_cx, foliage_cy, foliage_r = 32, 18, 20
    # Lumpy edges
    for y in range(SIZE):
        for x in range(SIZE):
            dx = x - foliage_cx
            dy = y - foliage_cy
            dist = math.sqrt(dx*dx + dy*dy)
            # Perturb radius for organic shape
            angle = math.atan2(dy, dx)
            r_perturb = foliage_r + 3 * math.sin(angle * 5) + 2 * math.cos(angle * 3)
            if dist < r_perturb:
                # Shading: lighter on top, darker at bottom
                shade_base = 55 - dy * 0.8 + dx * 0.3
                shade = clamp(int(shade_base), 35, 80)
                r = noise(shade - 25, 10)
                g = noise(shade, 12)
                b = noise(shade - 30, 8)
                img.putpixel((x, y), (clamp(r), clamp(g), clamp(b), 255))
    img.save(f"{OUT}/decor_tree.png")
    print("  decor_tree.png")

# ─────────────────────────────────────────────
# 9. decor_lamp.png — Street lamp sprite
# ─────────────────────────────────────────────
def gen_lamp():
    img = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 0))
    # Pole: 4px wide, centered at x=32, full height (y 10 to 63)
    pole_x1, pole_x2 = 30, 34
    for y in range(10, 64):
        for x in range(pole_x1, pole_x2):
            # Dark grey metal with slight cylindrical shading
            cx_off = x - 32
            base = 65 + cx_off * 8
            r = noise(base, 6)
            g = noise(base, 6)
            b = noise(base + 3, 6)
            img.putpixel((x, y), (r, g, b, 255))
    # Base plate (wider at bottom)
    for y in range(60, 64):
        for x in range(27, 37):
            base = 60
            r = noise(base, 5)
            g = noise(base, 5)
            b = noise(base + 2, 5)
            img.putpixel((x, y), (r, g, b, 255))
    # Lamp housing bracket (angled arm)
    for i in range(8):
        x = 33 + i
        y = 12 - i // 2
        if 0 <= x < SIZE and 0 <= y < SIZE:
            for dy in range(2):
                v = noise(70, 6)
                img.putpixel((x, y + dy), (v, v, v, 255))
    # Lamp head (housing)
    lamp_cx, lamp_cy = 40, 7
    for y in range(3, 12):
        for x in range(35, 46):
            dx = x - lamp_cx
            dy = y - lamp_cy
            if dx*dx / 30 + dy*dy / 18 < 1:
                v = noise(75, 8)
                img.putpixel((x, y), (v, v, clamp(v + 2), 255))
    # Glow circle (yellow/orange)
    glow_cx, glow_cy, glow_r = 40, 9, 6
    for y in range(SIZE):
        for x in range(SIZE):
            dx = x - glow_cx
            dy = y - glow_cy
            dist = math.sqrt(dx*dx + dy*dy)
            if dist < glow_r:
                intensity = 1.0 - dist / glow_r
                r = clamp(int(220 * intensity + 40), 40, 255)
                g = clamp(int(180 * intensity + 30), 30, 230)
                b = clamp(int(50 * intensity + 10), 10, 80)
                # Blend: stronger at center
                r = noise(r, 6)
                g = noise(g, 6)
                b = noise(b, 4)
                alpha = clamp(int(255 * intensity * 1.5), 80, 255)
                img.putpixel((x, y), (r, g, b, alpha))
    img.save(f"{OUT}/decor_lamp.png")
    print("  decor_lamp.png")

# ─────────────────────────────────────────────
# 10. decor_barrel.png — Rusty barrel sprite
# ─────────────────────────────────────────────
def gen_barrel():
    img = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 0))
    # Barrel: cylindrical, centered, roughly 32px wide, 52px tall
    barrel_cx = 32
    barrel_top, barrel_bot = 6, 58
    barrel_half_w = 16

    for y in range(barrel_top, barrel_bot):
        # Barrel width varies slightly (wider in middle for bulge)
        t = (y - barrel_top) / (barrel_bot - barrel_top)
        bulge = math.sin(t * math.pi) * 2
        hw = barrel_half_w + int(bulge)

        for x in range(barrel_cx - hw, barrel_cx + hw):
            if 0 <= x < SIZE:
                # Cylindrical shading
                cx_off = (x - barrel_cx) / hw
                shade = 1.0 - cx_off * cx_off * 0.6
                # Rust-brown/orange base
                base_r = int(145 * shade)
                base_g = int(80 * shade)
                base_b = int(40 * shade)
                # Rust patches
                if random.random() < 0.2:
                    base_r = int(base_r * 1.15)
                    base_g = int(base_g * 0.8)
                    base_b = int(base_b * 0.7)
                r = noise(base_r, 10)
                g = noise(base_g, 8)
                b = noise(base_b, 6)
                img.putpixel((x, y), (r, g, b, 255))
    # Metal bands (horizontal stripes)
    for band_y in [12, 13, 28, 29, 44, 45, 52, 53]:
        if barrel_top <= band_y < barrel_bot:
            t = (band_y - barrel_top) / (barrel_bot - barrel_top)
            bulge = math.sin(t * math.pi) * 2
            hw = barrel_half_w + int(bulge)
            for x in range(barrel_cx - hw, barrel_cx + hw):
                if 0 <= x < SIZE:
                    cx_off = (x - barrel_cx) / hw
                    shade = 1.0 - cx_off * cx_off * 0.5
                    v = int(100 * shade)
                    r = noise(v, 6)
                    g = noise(v - 5, 6)
                    b = noise(v - 10, 5)
                    img.putpixel((x, y), (r, g, b, 255))
    # Top rim (ellipse)
    for x in range(barrel_cx - barrel_half_w, barrel_cx + barrel_half_w):
        if 0 <= x < SIZE:
            dx = (x - barrel_cx) / barrel_half_w
            rim_y = barrel_top - int((1 - dx*dx) * 3)
            for dy in range(3):
                ny = rim_y + dy
                if 0 <= ny < SIZE:
                    v = noise(90, 8)
                    img.putpixel((x, ny), (v, clamp(v - 10), clamp(v - 20), 255))
    # Dent detail (darker oval on one side)
    dent_cx, dent_cy = 38, 35
    for dy in range(-5, 6):
        for dx in range(-3, 4):
            if dx*dx / 10 + dy*dy / 28 < 1:
                nx, ny = dent_cx + dx, dent_cy + dy
                if 0 <= nx < SIZE and 0 <= ny < SIZE:
                    r2, g2, b2, a = img.getpixel((nx, ny))
                    if a > 0:
                        darken = int((1 - (dx*dx/10 + dy*dy/28)) * 25)
                        img.putpixel((nx, ny), (clamp(r2 - darken), clamp(g2 - darken), clamp(b2 - darken), 255))
    img.save(f"{OUT}/decor_barrel.png")
    print("  decor_barrel.png")

# ─────────────────────────────────────────────
# Generate all
# ─────────────────────────────────────────────
if __name__ == "__main__":
    print("Generating textures...")
    gen_panel()
    gen_window()
    gen_asphalt()
    gen_grass()
    gen_fence()
    gen_door()
    print("Generating decoration sprites...")
    gen_bush()
    gen_tree()
    gen_lamp()
    gen_barrel()
    print("Done! All 10 textures saved to", OUT)
