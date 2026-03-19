#!/usr/bin/env python3
"""
Doom-style 64x64 sprite generator.
Generates 12 PNG sprite files with gritty, detailed pixel art.
Uses per-pixel drawing with noise/dithering for pre-rendered 3D aesthetic.
"""

import random
import math
from PIL import Image, ImageDraw, ImageFilter

ASSETS = "/home/kali/btc/doom/assets"
SIZE = 64
random.seed(42)


def clamp(v, lo=0, hi=255):
    return max(lo, min(hi, int(v)))


def noise(base, spread=15):
    """Add gritty noise to a color value."""
    return clamp(base + random.randint(-spread, spread))


def noisy_color(r, g, b, a=255, spread=12):
    """Return an RGBA tuple with per-channel noise."""
    return (noise(r, spread), noise(g, spread), noise(b, spread), a)


def shade(r, g, b, factor, spread=10):
    """Shade a color darker/lighter with noise."""
    return noisy_color(
        clamp(int(r * factor), 0, 255),
        clamp(int(g * factor), 0, 255),
        clamp(int(b * factor), 0, 255),
        255, spread
    )


def dist(x1, y1, x2, y2):
    return math.sqrt((x1 - x2) ** 2 + (y1 - y2) ** 2)


def in_ellipse(x, y, cx, cy, rx, ry):
    if rx == 0 or ry == 0:
        return False
    return ((x - cx) ** 2 / rx ** 2 + (y - cy) ** 2 / ry ** 2) <= 1.0


def ellipse_dist(x, y, cx, cy, rx, ry):
    """Normalized distance from center of ellipse (0=center, 1=edge)."""
    if rx == 0 or ry == 0:
        return 999
    return math.sqrt((x - cx) ** 2 / rx ** 2 + (y - cy) ** 2 / ry ** 2)


def draw_filled_ellipse(img, cx, cy, rx, ry, base_r, base_g, base_b,
                         shade_edge=0.5, spread=12):
    """Draw a shaded ellipse with 3D-like depth."""
    for py in range(max(0, int(cy - ry - 1)), min(SIZE, int(cy + ry + 2))):
        for px in range(max(0, int(cx - rx - 1)), min(SIZE, int(cx + rx + 2))):
            d = ellipse_dist(px, py, cx, cy, rx, ry)
            if d <= 1.0:
                # 3D shading: brighter near top-left, darker at edges
                light_x = (px - cx) / max(rx, 1) * -0.3
                light_y = (py - cy) / max(ry, 1) * -0.4
                light = 1.0 + light_x + light_y - d * (1.0 - shade_edge) * 0.5
                light = max(shade_edge, min(1.3, light))
                img.putpixel((px, py), shade(base_r, base_g, base_b, light, spread))


def draw_line_thick(img, x1, y1, x2, y2, thickness, base_r, base_g, base_b, spread=10):
    """Draw a thick line with noise."""
    steps = int(dist(x1, y1, x2, y2) * 2) + 1
    for i in range(steps + 1):
        t = i / max(steps, 1)
        cx = x1 + (x2 - x1) * t
        cy = y1 + (y2 - y1) * t
        for dy in range(-thickness, thickness + 1):
            for dx in range(-thickness, thickness + 1):
                if dx * dx + dy * dy <= thickness * thickness:
                    px, py = int(cx + dx), int(cy + dy)
                    if 0 <= px < SIZE and 0 <= py < SIZE:
                        d = math.sqrt(dx * dx + dy * dy) / max(thickness, 1)
                        f = 1.0 - d * 0.3
                        img.putpixel((px, py), shade(base_r, base_g, base_b, f, spread))


def draw_blood_drip(img, x, start_y, length, base_r=140, base_g=10, base_b=10):
    """Draw a blood drip down from a point."""
    for dy in range(length):
        py = start_y + dy
        if 0 <= py < SIZE and 0 <= x < SIZE:
            fade = 1.0 - dy / length * 0.4
            width = max(1, int(2 * (1.0 - dy / length)))
            for dx in range(-width // 2, width // 2 + 1):
                px = x + dx
                if 0 <= px < SIZE:
                    img.putpixel((px, py), shade(base_r, base_g, base_b, fade, 15))


def add_dither_noise(img, intensity=8):
    """Add subtle dithering noise to all non-transparent pixels."""
    for py in range(SIZE):
        for px in range(SIZE):
            r, g, b, a = img.getpixel((px, py))
            if a > 0:
                img.putpixel((px, py), (
                    clamp(r + random.randint(-intensity, intensity)),
                    clamp(g + random.randint(-intensity, intensity)),
                    clamp(b + random.randint(-intensity, intensity)),
                    a
                ))


def draw_gore_wound(img, cx, cy, rx, ry):
    """Draw a gory wound/opening."""
    for py in range(max(0, int(cy - ry - 1)), min(SIZE, int(cy + ry + 2))):
        for px in range(max(0, int(cx - rx - 1)), min(SIZE, int(cx + rx + 2))):
            d = ellipse_dist(px, py, cx, cy, rx, ry)
            if d <= 1.0:
                if d < 0.5:
                    # Deep wound - dark red/black
                    img.putpixel((px, py), noisy_color(60, 5, 5, 255, 10))
                elif d < 0.75:
                    # Exposed flesh
                    img.putpixel((px, py), noisy_color(130, 20, 20, 255, 12))
                else:
                    # Wound edge - torn skin
                    img.putpixel((px, py), noisy_color(160, 50, 40, 255, 10))


def draw_muscle_striations(img, cx, cy, rx, ry, base_r, base_g, base_b, angle=0):
    """Draw muscle fiber texture within an area."""
    for py in range(max(0, int(cy - ry - 1)), min(SIZE, int(cy + ry + 2))):
        for px in range(max(0, int(cx - rx - 1)), min(SIZE, int(cx + rx + 2))):
            d = ellipse_dist(px, py, cx, cy, rx, ry)
            if d <= 1.0:
                # Muscle fiber pattern
                fiber = math.sin((px * math.cos(angle) + py * math.sin(angle)) * 1.5) * 0.15
                light = 1.0 + fiber - d * 0.3
                existing = img.getpixel((px, py))
                if existing[3] > 0:
                    # Blend with existing
                    f = 0.4
                    nr = clamp(int(existing[0] * (1 - f) + base_r * light * f))
                    ng = clamp(int(existing[1] * (1 - f) + base_g * light * f))
                    nb = clamp(int(existing[2] * (1 - f) + base_b * light * f))
                    img.putpixel((px, py), (noise(nr, 6), noise(ng, 6), noise(nb, 6), 255))


# ============================================================
# IMP SPRITES
# ============================================================

def draw_imp_body(img, offset_x=0, offset_y=0):
    """Draw the imp's base body - hunched humanoid demon."""
    # Torso - hunched, leaning forward
    tcx, tcy = 32 + offset_x, 34 + offset_y
    for py in range(max(0, tcy - 14), min(SIZE, tcy + 10)):
        for px in range(max(0, tcx - 9), min(SIZE, tcx + 9)):
            dx = (px - tcx) / 9.0
            dy = (py - tcy) / 12.0
            d = math.sqrt(dx * dx + dy * dy)
            if d <= 1.0:
                # Brown-red leathery skin with 3D shading
                light = 1.0 - d * 0.3 + dx * -0.2 + dy * -0.25
                light = max(0.4, min(1.2, light))
                # Muscle striation effect
                stripe = math.sin(py * 1.2 + px * 0.3) * 0.08
                light += stripe
                r = clamp(int(120 * light))
                g = clamp(int(55 * light))
                b = clamp(int(35 * light))
                img.putpixel((px, py), noisy_color(r, g, b, 255, 10))

    # Spine bumps along the back
    for i in range(5):
        sy = 24 + i * 4 + offset_y
        sx = 37 + offset_x - i * 1
        if 0 <= sx < SIZE and 0 <= sy < SIZE:
            draw_filled_ellipse(img, sx, sy, 2, 1.5, 90, 40, 25, 0.5, 8)

    # Protruding spine ridge
    for i in range(18):
        sy = 22 + i + offset_y
        sx = 37 + offset_x - int(i * 0.5)
        if 0 <= sx < SIZE and 0 <= sy < SIZE:
            img.putpixel((sx, sy), noisy_color(100, 45, 30, 255, 8))
            if sx + 1 < SIZE:
                img.putpixel((sx + 1, sy), noisy_color(80, 35, 22, 255, 8))


def draw_imp_head(img, offset_x=0, offset_y=0):
    """Draw imp's skull-like head with horns."""
    hcx, hcy = 32 + offset_x, 16 + offset_y

    # Skull shape
    for py in range(max(0, hcy - 7), min(SIZE, hcy + 7)):
        for px in range(max(0, hcx - 6), min(SIZE, hcx + 6)):
            d = ellipse_dist(px, py, hcx, hcy, 6, 7)
            if d <= 1.0:
                # Skull-like texture, darker than body
                light = 1.0 - d * 0.2 + (hcx - px) * 0.02 + (hcy - py) * 0.03
                light = max(0.5, min(1.15, light))
                r = clamp(int(105 * light))
                g = clamp(int(50 * light))
                b = clamp(int(32 * light))
                img.putpixel((px, py), noisy_color(r, g, b, 255, 8))

    # Deep eye sockets
    for eye_side in [-1, 1]:
        ecx = hcx + eye_side * 3
        ecy = hcy - 1
        for py in range(ecy - 2, ecy + 3):
            for px in range(ecx - 2, ecx + 2):
                if 0 <= px < SIZE and 0 <= py < SIZE:
                    d = dist(px, py, ecx, ecy)
                    if d <= 2.0:
                        if d < 1.0:
                            # Faint red glow in socket
                            img.putpixel((px, py), noisy_color(80, 10, 5, 255, 15))
                        else:
                            img.putpixel((px, py), noisy_color(40, 12, 8, 255, 8))

    # Glowing eye dots
    for eye_side in [-1, 1]:
        ex = hcx + eye_side * 3
        ey = hcy - 1
        if 0 <= ex < SIZE and 0 <= ey < SIZE:
            img.putpixel((ex, ey), (200, 40, 20, 255))

    # Lipless mouth showing teeth
    for px in range(hcx - 4, hcx + 4):
        py = hcy + 3
        if 0 <= px < SIZE and 0 <= py < SIZE:
            img.putpixel((px, py), noisy_color(30, 8, 5, 255, 5))
    # Teeth
    for i in range(6):
        tx = hcx - 3 + i
        ty = hcy + 3
        if 0 <= tx < SIZE and 0 <= ty < SIZE:
            if i % 2 == 0:
                img.putpixel((tx, ty), noisy_color(180, 170, 140, 255, 10))
                if ty + 1 < SIZE:
                    img.putpixel((tx, ty + 1), noisy_color(160, 150, 120, 255, 10))
    # Gums above teeth
    for px in range(hcx - 4, hcx + 4):
        py = hcy + 2
        if 0 <= px < SIZE and 0 <= py < SIZE:
            img.putpixel((px, py), noisy_color(120, 30, 25, 255, 8))

    # Curved horns
    for side in [-1, 1]:
        for i in range(8):
            hx = hcx + side * (3 + i * 0.7)
            hy = hcy - 7 + i * 0.2 - (i * i * 0.08)
            if 0 <= int(hx) < SIZE and 0 <= int(hy) < SIZE:
                brightness = 1.0 - i * 0.08
                hr = clamp(int(80 * brightness))
                hg = clamp(int(60 * brightness))
                hb = clamp(int(40 * brightness))
                img.putpixel((int(hx), int(hy)), noisy_color(hr, hg, hb, 255, 6))
                if int(hy) + 1 < SIZE:
                    img.putpixel((int(hx), int(hy) + 1), noisy_color(hr - 15, hg - 10, hb - 8, 255, 6))


def draw_imp_arms(img, mode="idle", offset_x=0, offset_y=0):
    """Draw imp arms with claws."""
    if mode == "attack":
        # Arms forward
        for side in [-1, 1]:
            # Upper arm
            ax1 = 32 + side * 10 + offset_x
            ay1 = 28 + offset_y
            ax2 = 32 + side * 14 + offset_x
            ay2 = 22 + offset_y
            draw_line_thick(img, ax1, ay1, ax2, ay2, 2, 110, 50, 30, 10)
            # Forearm reaching forward
            ax3 = 32 + side * 10 + offset_x
            ay3 = 16 + offset_y
            draw_line_thick(img, ax2, ay2, ax3, ay3, 2, 115, 52, 32, 10)
            # Clawed fingers
            for finger in range(3):
                fx = ax3 + side * (finger - 1) * 2
                fy = ay3 - 3 - finger
                if 0 <= fx < SIZE and 0 <= fy < SIZE:
                    img.putpixel((fx, fy), noisy_color(70, 65, 50, 255, 8))
                    if fy - 1 >= 0:
                        img.putpixel((fx, fy - 1), noisy_color(60, 55, 40, 255, 6))
    else:
        # Arms hanging, slightly forward (hunched)
        for side in [-1, 1]:
            ax1 = 32 + side * 10 + offset_x
            ay1 = 28 + offset_y
            ax2 = 32 + side * 12 + offset_x
            ay2 = 40 + offset_y
            draw_line_thick(img, ax1, ay1, ax2, ay2, 2, 110, 50, 30, 10)
            ax3 = 32 + side * 10 + offset_x
            ay3 = 50 + offset_y
            draw_line_thick(img, ax2, ay2, ax3, ay3, 2, 115, 52, 32, 10)
            # Claws
            for finger in range(3):
                fx = ax3 + side * (finger - 1)
                fy = ay3 + 2 + finger
                if 0 <= fx < SIZE and 0 <= fy < SIZE:
                    img.putpixel((fx, fy), noisy_color(70, 65, 50, 255, 8))


def draw_imp_legs(img, offset_x=0, offset_y=0):
    """Draw imp legs."""
    for side in [-1, 1]:
        # Thigh
        lx1 = 32 + side * 5 + offset_x
        ly1 = 42 + offset_y
        lx2 = 32 + side * 7 + offset_x
        ly2 = 52 + offset_y
        draw_line_thick(img, lx1, ly1, lx2, ly2, 3, 105, 48, 30, 10)
        # Shin
        lx3 = 32 + side * 6 + offset_x
        ly3 = 60 + offset_y
        draw_line_thick(img, lx2, ly2, lx3, ly3, 2, 100, 45, 28, 10)
        # Foot/hoof
        draw_filled_ellipse(img, lx3, ly3 + 2, 3, 2, 80, 60, 40, 0.5, 8)


def generate_imp_alive():
    img = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 0))
    draw_imp_body(img)
    draw_imp_head(img)
    draw_imp_arms(img, "idle")
    draw_imp_legs(img)
    # Add muscle striations on torso
    draw_muscle_striations(img, 32, 34, 8, 10, 140, 50, 30, 0.3)
    add_dither_noise(img, 6)
    img.save(f"{ASSETS}/imp_alive.png")
    print("  imp_alive.png")


def generate_imp_dead():
    img = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 0))
    # Crumpled body on ground - rotated/collapsed
    # Torso flat on ground
    for py in range(38, min(SIZE, 52)):
        for px in range(12, 52):
            d = ellipse_dist(px, py, 32, 45, 18, 6)
            if d <= 1.0:
                light = 1.0 - d * 0.3
                r = clamp(int(85 * light))
                g = clamp(int(38 * light))
                b = clamp(int(25 * light))
                img.putpixel((px, py), noisy_color(r, g, b, 255, 12))

    # Head tilted to side
    for py in range(35, 48):
        for px in range(10, 24):
            d = ellipse_dist(px, py, 17, 41, 6, 5)
            if d <= 1.0:
                light = 0.7 - d * 0.2
                img.putpixel((px, py), noisy_color(
                    clamp(int(90 * light)), clamp(int(42 * light)),
                    clamp(int(28 * light)), 255, 8))

    # Dead eyes - no glow
    for ex in [15, 19]:
        ey = 40
        if 0 <= ex < SIZE and 0 <= ey < SIZE:
            img.putpixel((ex, ey), noisy_color(20, 5, 5, 255, 5))

    # Gore: large wound on torso
    draw_gore_wound(img, 35, 44, 5, 3)
    # Blood pool
    for py in range(48, min(SIZE, 58)):
        for px in range(18, 48):
            d = ellipse_dist(px, py, 32, 53, 14, 5)
            if d <= 1.0:
                dark = 1.0 - d * 0.5
                img.putpixel((px, py), noisy_color(
                    clamp(int(100 * dark)), clamp(int(8 * dark)),
                    clamp(int(5 * dark)), 255, 12))

    # Limp arms
    draw_line_thick(img, 12, 44, 6, 50, 2, 95, 42, 28, 10)
    draw_line_thick(img, 48, 44, 54, 48, 2, 95, 42, 28, 10)

    # Blood drips
    draw_blood_drip(img, 35, 47, 8)
    draw_blood_drip(img, 30, 46, 10)

    add_dither_noise(img, 8)
    img.save(f"{ASSETS}/imp_dead.png")
    print("  imp_dead.png")


def generate_imp_attack():
    img = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 0))
    draw_imp_body(img)
    draw_imp_head(img)
    draw_imp_arms(img, "attack")
    draw_imp_legs(img)

    # Fireball between claws
    fbx, fby = 32, 12
    for py in range(max(0, fby - 5), min(SIZE, fby + 5)):
        for px in range(max(0, fbx - 5), min(SIZE, fbx + 5)):
            d = dist(px, py, fbx, fby)
            if d <= 5:
                # Bright orange-yellow core fading to dark orange
                intensity = 1.0 - d / 5.0
                r = clamp(int(255 * intensity))
                g = clamp(int(180 * intensity * intensity))
                b = clamp(int(40 * intensity * intensity * intensity))
                a = clamp(int(255 * min(1.0, intensity * 1.5)))
                img.putpixel((px, py), (noise(r, 15), noise(g, 15), noise(b, 10), a))

    # Brighter eyes during attack
    for side in [-1, 1]:
        ex = 32 + side * 3
        ey = 15
        if 0 <= ex < SIZE and 0 <= ey < SIZE:
            img.putpixel((ex, ey), (240, 60, 20, 255))
            for dx in [-1, 0, 1]:
                for dy in [-1, 0, 1]:
                    px, py = ex + dx, ey + dy
                    if 0 <= px < SIZE and 0 <= py < SIZE:
                        existing = img.getpixel((px, py))
                        if existing[3] > 0:
                            img.putpixel((px, py), (
                                min(255, existing[0] + 30),
                                min(255, existing[1] + 10),
                                existing[2], existing[3]))

    draw_muscle_striations(img, 32, 34, 8, 10, 140, 50, 30, 0.3)
    add_dither_noise(img, 6)
    img.save(f"{ASSETS}/imp_attack.png")
    print("  imp_attack.png")


# ============================================================
# ZOMBIE SHOTGUNNER SPRITES
# ============================================================

def draw_zombie_body(img, offset_x=0, offset_y=0):
    """Draw zombie soldier torso with torn uniform."""
    tcx, tcy = 32 + offset_x, 32 + offset_y

    # Uniform torso
    for py in range(max(0, tcy - 12), min(SIZE, tcy + 12)):
        for px in range(max(0, tcx - 8), min(SIZE, tcx + 8)):
            d = ellipse_dist(px, py, tcx, tcy, 8, 12)
            if d <= 1.0:
                light = 1.0 - d * 0.25 + (tcx - px) * 0.015 + (tcy - py) * 0.02
                light = max(0.45, min(1.15, light))
                # Olive/brown uniform
                r = clamp(int(75 * light))
                g = clamp(int(72 * light))
                b = clamp(int(45 * light))
                img.putpixel((px, py), noisy_color(r, g, b, 255, 10))

    # Torn areas revealing decomposing skin
    tears = [(28, 30, 3, 2), (35, 36, 2, 3), (30, 38, 4, 2)]
    for tx, ty, trx, try_ in tears:
        tx += offset_x
        ty += offset_y
        for py in range(max(0, ty - try_), min(SIZE, ty + try_ + 1)):
            for px in range(max(0, tx - trx), min(SIZE, tx + trx + 1)):
                d = ellipse_dist(px, py, tx, ty, trx, try_)
                if d <= 1.0:
                    # Grey-green decomposing skin
                    light = 0.8 - d * 0.2
                    img.putpixel((px, py), noisy_color(
                        clamp(int(95 * light)),
                        clamp(int(105 * light)),
                        clamp(int(80 * light)), 255, 12))

    # Intestines visible at torn belly
    belly_x, belly_y = 30 + offset_x, 40 + offset_y
    for py in range(belly_y - 2, belly_y + 3):
        for px in range(belly_x - 3, belly_x + 3):
            if 0 <= px < SIZE and 0 <= py < SIZE:
                d = dist(px, py, belly_x, belly_y)
                if d < 3:
                    # Pinkish-grey intestine loops
                    wave = math.sin(px * 2 + py * 0.5) * 0.2
                    img.putpixel((px, py), noisy_color(
                        clamp(int(140 + wave * 30)),
                        clamp(int(70 + wave * 20)),
                        clamp(int(75 + wave * 15)), 255, 15))

    # Belt
    for px in range(max(0, tcx - 8 + offset_x), min(SIZE, tcx + 8)):
        py = tcy + 8 + offset_y
        if 0 <= py < SIZE and 0 <= px < SIZE:
            img.putpixel((px, py), noisy_color(45, 35, 25, 255, 6))


def draw_zombie_head(img, offset_x=0, offset_y=0):
    """Draw decomposing zombie head."""
    hcx, hcy = 32 + offset_x, 14 + offset_y

    # Head shape
    for py in range(max(0, hcy - 6), min(SIZE, hcy + 7)):
        for px in range(max(0, hcx - 5), min(SIZE, hcx + 5)):
            d = ellipse_dist(px, py, hcx, hcy, 5, 6)
            if d <= 1.0:
                light = 1.0 - d * 0.2 + (hcx - px) * 0.015
                # Grey-green dead skin
                r = clamp(int(90 * light))
                g = clamp(int(100 * light))
                b = clamp(int(78 * light))
                img.putpixel((px, py), noisy_color(r, g, b, 255, 10))

    # Sunken cheeks - darker areas
    for side in [-1, 1]:
        cx = hcx + side * 3
        cy = hcy + 2
        for py in range(cy - 2, cy + 2):
            for px in range(cx - 1, cx + 2):
                if 0 <= px < SIZE and 0 <= py < SIZE:
                    img.putpixel((px, py), noisy_color(60, 68, 52, 255, 8))

    # Exposed jawbone on right side
    for py in range(hcy + 2, hcy + 6):
        for px in range(hcx + 2, hcx + 5):
            if 0 <= px < SIZE and 0 <= py < SIZE:
                img.putpixel((px, py), noisy_color(175, 165, 140, 255, 8))

    # Milky dead eyes
    for side in [-1, 1]:
        ex = hcx + side * 2
        ey = hcy - 1
        for dy in range(-1, 2):
            for dx in range(-1, 2):
                px, py = ex + dx, ey + dy
                if 0 <= px < SIZE and 0 <= py < SIZE and abs(dx) + abs(dy) <= 1:
                    img.putpixel((px, py), noisy_color(180, 185, 175, 255, 10))
        # Tiny dark pupil
        if 0 <= ex < SIZE and 0 <= ey < SIZE:
            img.putpixel((ex, ey), noisy_color(50, 55, 50, 255, 8))

    # Bite wound on neck
    nx, ny = hcx + 3 + offset_x, hcy + 6 + offset_y
    for py in range(ny - 1, ny + 2):
        for px in range(nx - 2, nx + 1):
            if 0 <= px < SIZE and 0 <= py < SIZE:
                img.putpixel((px, py), noisy_color(120, 15, 10, 255, 10))
    draw_blood_drip(img, nx, ny + 1, 5)

    # Helmet/cap remnant
    for px in range(hcx - 4, hcx + 5):
        for py in range(hcy - 7, hcy - 4):
            if 0 <= px < SIZE and 0 <= py < SIZE:
                d = ellipse_dist(px, py, hcx, hcy - 5, 5, 2)
                if d <= 1.0:
                    img.putpixel((px, py), noisy_color(55, 52, 38, 255, 8))


def draw_zombie_shotgun(img, mode="idle", offset_x=0, offset_y=0):
    """Draw the shotgun held in right hand."""
    if mode == "attack":
        # Raised to shoulder, pointing forward
        # Stock at shoulder
        sx, sy = 38 + offset_x, 22 + offset_y
        # Barrel tip
        bx, by = 55 + offset_x, 18 + offset_y

        # Stock (wood)
        draw_line_thick(img, sx - 3, sy + 2, sx + 2, sy, 2, 85, 55, 30, 6)
        # Receiver (dark metal)
        draw_line_thick(img, sx + 2, sy, sx + 8, sy - 1, 2, 50, 50, 55, 5)
        # Barrel
        draw_line_thick(img, sx + 8, sy - 1, bx, by, 1, 45, 45, 50, 5)
        # Pump grip
        draw_line_thick(img, sx + 5, sy + 1, sx + 9, sy, 1, 75, 50, 28, 5)

        # Muzzle flash
        for r_dist in range(8):
            angle_steps = max(4, r_dist * 4)
            for a in range(angle_steps):
                angle = a / angle_steps * 2 * math.pi
                fx = bx + math.cos(angle) * r_dist * 0.8
                fy = by + math.sin(angle) * r_dist * 0.6
                if 0 <= int(fx) < SIZE and 0 <= int(fy) < SIZE:
                    intensity = 1.0 - r_dist / 8.0
                    fr = clamp(int(255 * intensity))
                    fg = clamp(int(220 * intensity * intensity))
                    fb = clamp(int(80 * intensity * intensity * intensity))
                    fa = clamp(int(200 * intensity))
                    img.putpixel((int(fx), int(fy)),
                                 (noise(fr, 15), noise(fg, 15), noise(fb, 10), fa))

    else:
        # Held down at right side
        # Stock near hip
        sx, sy = 40 + offset_x, 34 + offset_y
        # Barrel pointing down-right
        bx, by = 48 + offset_x, 52 + offset_y

        # Stock (wood)
        draw_line_thick(img, sx - 2, sy - 2, sx + 1, sy, 2, 85, 55, 30, 6)
        # Receiver
        draw_line_thick(img, sx + 1, sy, sx + 3, sy + 6, 2, 50, 50, 55, 5)
        # Barrel
        draw_line_thick(img, sx + 3, sy + 6, bx, by, 1, 45, 45, 50, 5)
        # Pump
        draw_line_thick(img, sx + 2, sy + 3, sx + 4, sy + 8, 1, 75, 50, 28, 5)


def draw_zombie_arms(img, mode="idle", offset_x=0, offset_y=0):
    """Draw zombie arms."""
    # Left arm (no gun)
    if mode == "attack":
        # Left arm supporting gun
        draw_line_thick(img, 24 + offset_x, 26 + offset_y,
                        20 + offset_x, 22 + offset_y, 2, 85, 95, 72, 10)
        draw_line_thick(img, 20 + offset_x, 22 + offset_y,
                        30 + offset_x, 20 + offset_y, 2, 85, 95, 72, 10)
        # Right arm holding gun at shoulder
        draw_line_thick(img, 40 + offset_x, 26 + offset_y,
                        42 + offset_x, 22 + offset_y, 2, 70, 68, 44, 10)
        draw_line_thick(img, 42 + offset_x, 22 + offset_y,
                        38 + offset_x, 22 + offset_y, 2, 85, 95, 72, 10)
    else:
        # Left arm hanging
        draw_line_thick(img, 24 + offset_x, 26 + offset_y,
                        20 + offset_x, 38 + offset_y, 2, 85, 95, 72, 10)
        draw_line_thick(img, 20 + offset_x, 38 + offset_y,
                        22 + offset_x, 46 + offset_y, 2, 85, 95, 72, 10)
        # Right arm holding gun
        draw_line_thick(img, 40 + offset_x, 26 + offset_y,
                        42 + offset_x, 34 + offset_y, 2, 70, 68, 44, 10)


def draw_zombie_legs(img, offset_x=0, offset_y=0):
    """Draw zombie legs in torn pants."""
    for side in [-1, 1]:
        # Thigh (uniform pants)
        lx1 = 32 + side * 4 + offset_x
        ly1 = 44 + offset_y
        lx2 = 32 + side * 5 + offset_x
        ly2 = 52 + offset_y
        draw_line_thick(img, lx1, ly1, lx2, ly2, 3, 65, 62, 40, 8)
        # Shin
        lx3 = 32 + side * 5 + offset_x
        ly3 = 60 + offset_y
        draw_line_thick(img, lx2, ly2, lx3, ly3, 2, 60, 58, 38, 8)
        # Boot
        draw_filled_ellipse(img, lx3, ly3 + 2, 3, 2, 35, 30, 25, 0.5, 6)


def generate_zombie_alive():
    img = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 0))
    draw_zombie_body(img)
    draw_zombie_head(img)
    draw_zombie_legs(img)
    draw_zombie_arms(img, "idle")
    draw_zombie_shotgun(img, "idle")
    add_dither_noise(img, 6)
    img.save(f"{ASSETS}/zombie_alive.png")
    print("  zombie_alive.png")


def generate_zombie_dead():
    img = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 0))

    # Collapsed body, face down
    # Torso flat
    for py in range(36, 50):
        for px in range(14, 50):
            d = ellipse_dist(px, py, 32, 43, 16, 6)
            if d <= 1.0:
                light = 0.7 - d * 0.2
                img.putpixel((px, py), noisy_color(
                    clamp(int(60 * light)), clamp(int(58 * light)),
                    clamp(int(38 * light)), 255, 12))

    # Head to the side
    for py in range(34, 44):
        for px in range(8, 20):
            d = ellipse_dist(px, py, 14, 39, 5, 4)
            if d <= 1.0:
                img.putpixel((px, py), noisy_color(70, 78, 60, 255, 10))

    # Dead eye visible
    img.putpixel((12, 38), noisy_color(140, 145, 135, 255, 8))

    # Shotgun on ground nearby
    draw_line_thick(img, 40, 48, 56, 52, 1, 45, 45, 50, 5)
    draw_line_thick(img, 36, 46, 40, 48, 1, 75, 50, 28, 5)

    # Large blood pool
    for py in range(46, 58):
        for px in range(16, 50):
            d = ellipse_dist(px, py, 32, 52, 16, 6)
            if d <= 1.0:
                dark = 0.9 - d * 0.4
                img.putpixel((px, py), noisy_color(
                    clamp(int(110 * dark)), clamp(int(10 * dark)),
                    clamp(int(8 * dark)), 255, 14))

    # Massive wound on back
    draw_gore_wound(img, 34, 42, 5, 3)

    # Limp arms
    draw_line_thick(img, 14, 42, 6, 48, 2, 78, 85, 65, 10)
    draw_line_thick(img, 48, 42, 56, 46, 2, 78, 85, 65, 10)

    # Legs splayed
    draw_line_thick(img, 28, 48, 22, 58, 2, 55, 52, 36, 8)
    draw_line_thick(img, 36, 48, 42, 58, 2, 55, 52, 36, 8)

    add_dither_noise(img, 8)
    img.save(f"{ASSETS}/zombie_dead.png")
    print("  zombie_dead.png")


def generate_zombie_attack():
    img = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 0))
    draw_zombie_body(img)
    draw_zombie_head(img)
    draw_zombie_legs(img)
    draw_zombie_arms(img, "attack")
    draw_zombie_shotgun(img, "attack")
    add_dither_noise(img, 6)
    img.save(f"{ASSETS}/zombie_attack.png")
    print("  zombie_attack.png")


# ============================================================
# CACODEMON SPRITES
# ============================================================

def draw_caco_body(img, offset_x=0, offset_y=0, scale=1.0):
    """Draw the floating spherical cacodemon body."""
    ccx, ccy = 32 + offset_x, 32 + offset_y
    radius = int(20 * scale)

    for py in range(max(0, ccy - radius - 1), min(SIZE, ccy + radius + 2)):
        for px in range(max(0, ccx - radius - 1), min(SIZE, ccx + radius + 2)):
            d = dist(px, py, ccx, ccy)
            if d <= radius:
                # Spherical 3D shading
                nd = d / radius  # normalized distance
                # Light coming from upper-left
                lx = (px - ccx) / radius
                ly = (py - ccy) / radius
                # Surface normal Z component
                nz = math.sqrt(max(0, 1.0 - lx * lx - ly * ly))
                # Light direction (upper-left-front)
                light_dot = (-0.3 * lx + -0.4 * ly + 0.85 * nz)
                light_dot = max(0.15, min(1.0, light_dot))

                # Bumpy texture
                bump = math.sin(px * 1.3) * math.cos(py * 1.5) * 0.06
                bump += math.sin(px * 3.1 + py * 2.7) * 0.03
                light_dot += bump

                # Vein texture
                vein = math.sin(px * 0.8 + py * 2.5) * math.sin(px * 2.3 - py * 0.7)
                if abs(vein) > 0.85:
                    # Vein - slightly darker/bluer
                    r = clamp(int(130 * light_dot * 0.85))
                    g = clamp(int(18 * light_dot))
                    b = clamp(int(25 * light_dot))
                else:
                    # Dark red/crimson skin
                    r = clamp(int(155 * light_dot))
                    g = clamp(int(22 * light_dot))
                    b = clamp(int(18 * light_dot))

                # Pustules
                for pust_seed in range(8):
                    prand = random.Random(pust_seed * 137 + 42)
                    pux = ccx + prand.randint(-radius + 3, radius - 3)
                    puy = ccy + prand.randint(-radius + 3, radius - 3)
                    pd = dist(px, py, pux, puy)
                    if pd < 2.5:
                        pustule_light = 1.0 - pd / 2.5
                        r = clamp(int(r + 30 * pustule_light))
                        g = clamp(int(g + 15 * pustule_light))

                img.putpixel((px, py), noisy_color(r, g, b, 255, 8))


def draw_caco_eye(img, offset_x=0, offset_y=0, wide=False):
    """Draw the cacodemon's single large eye."""
    ecx, ecy = 28 + offset_x, 26 + offset_y
    erx, ery = 6, 5
    if wide:
        erx, ery = 7, 6

    for py in range(max(0, ecy - ery - 1), min(SIZE, ecy + ery + 2)):
        for px in range(max(0, ecx - erx - 1), min(SIZE, ecx + erx + 2)):
            d = ellipse_dist(px, py, ecx, ecy, erx, ery)
            if d <= 1.0:
                # Whites of eye (bloodshot)
                if d > 0.85:
                    # Rim
                    img.putpixel((px, py), noisy_color(100, 20, 15, 255, 8))
                else:
                    # Sclera with bloodshot veins
                    base_r, base_g, base_b = 200, 190, 175
                    # Bloodshot lines
                    vein_check = math.sin(px * 3 + py * 1.5) * math.cos(px * 1.2 - py * 2.8)
                    if abs(vein_check) > 0.7:
                        base_r = 210
                        base_g = 140
                        base_b = 130
                    img.putpixel((px, py), noisy_color(base_r, base_g, base_b, 255, 8))

    # Dark green iris
    icx, icy = ecx, ecy
    irx, iry = 3, 3
    for py in range(icy - irx, icy + irx + 1):
        for px in range(icx - irx, icx + irx + 1):
            if 0 <= px < SIZE and 0 <= py < SIZE:
                d = dist(px, py, icx, icy)
                if d <= irx:
                    nd = d / irx
                    # Dark green iris with texture
                    iris_tex = math.sin(math.atan2(py - icy, px - icx) * 6) * 0.15
                    r = clamp(int((25 + iris_tex * 20) * (1 - nd * 0.3)))
                    g = clamp(int((80 + iris_tex * 30) * (1 - nd * 0.3)))
                    b = clamp(int((20 + iris_tex * 10) * (1 - nd * 0.3)))
                    img.putpixel((px, py), noisy_color(r, g, b, 255, 6))

    # Slit pupil
    for dy in range(-2, 3):
        py = icy + dy
        if 0 <= py < SIZE and 0 <= icx < SIZE:
            img.putpixel((icx, py), (5, 5, 3, 255))


def draw_caco_mouth(img, offset_x=0, offset_y=0, open_wide=False):
    """Draw the cacodemon's mouth with teeth."""
    mcx, mcy = 30 + offset_x, 38 + offset_y
    mrx = 8
    mry = 4 if not open_wide else 7

    # Mouth opening
    for py in range(max(0, mcy - mry), min(SIZE, mcy + mry + 1)):
        for px in range(max(0, mcx - mrx), min(SIZE, mcx + mrx + 1)):
            d = ellipse_dist(px, py, mcx, mcy, mrx, mry)
            if d <= 1.0:
                if d > 0.8:
                    # Lip/gum area
                    img.putpixel((px, py), noisy_color(130, 25, 20, 255, 8))
                else:
                    # Dark mouth interior
                    img.putpixel((px, py), noisy_color(25, 5, 8, 255, 6))

    # Irregular sharp teeth - top row
    for i in range(10):
        tx = mcx - 7 + i * 1.5
        ty = mcy - mry + 2
        tooth_len = random.randint(2, 4)
        if 0 <= int(tx) < SIZE:
            for tl in range(tooth_len):
                tpy = int(ty + tl)
                if 0 <= tpy < SIZE:
                    brightness = 1.0 - tl / tooth_len * 0.3
                    img.putpixel((int(tx), tpy), noisy_color(
                        clamp(int(190 * brightness)),
                        clamp(int(180 * brightness)),
                        clamp(int(150 * brightness)), 255, 8))

    # Bottom teeth
    for i in range(8):
        tx = mcx - 6 + i * 1.6
        ty = mcy + mry - 2
        tooth_len = random.randint(1, 3)
        if 0 <= int(tx) < SIZE:
            for tl in range(tooth_len):
                tpy = int(ty - tl)
                if 0 <= tpy < SIZE:
                    brightness = 1.0 - tl / tooth_len * 0.3
                    img.putpixel((int(tx), tpy), noisy_color(
                        clamp(int(185 * brightness)),
                        clamp(int(175 * brightness)),
                        clamp(int(145 * brightness)), 255, 8))


def draw_caco_horns(img, offset_x=0, offset_y=0):
    """Draw small vestigial horns on top."""
    for side in [-1, 0, 1]:
        hx = 32 + side * 6 + offset_x
        hy = 14 + offset_y
        for i in range(5):
            px = int(hx + side * i * 0.3)
            py = int(hy - i)
            if 0 <= px < SIZE and 0 <= py < SIZE:
                brightness = 1.0 - i * 0.12
                img.putpixel((px, py), noisy_color(
                    clamp(int(70 * brightness)),
                    clamp(int(30 * brightness)),
                    clamp(int(25 * brightness)), 255, 6))
                if px + 1 < SIZE:
                    img.putpixel((px + 1, py), noisy_color(
                        clamp(int(55 * brightness)),
                        clamp(int(22 * brightness)),
                        clamp(int(20 * brightness)), 255, 6))


def generate_caco_alive():
    img = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 0))
    draw_caco_body(img)
    draw_caco_eye(img)
    draw_caco_mouth(img)
    draw_caco_horns(img)
    add_dither_noise(img, 5)
    img.save(f"{ASSETS}/caco_alive.png")
    print("  caco_alive.png")


def generate_caco_dead():
    img = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 0))

    # Deflated/collapsed sphere
    ccx, ccy = 32, 40
    for py in range(max(0, ccy - 12), min(SIZE, ccy + 10)):
        for px in range(max(0, ccx - 22), min(SIZE, ccx + 22)):
            d = ellipse_dist(px, py, ccx, ccy, 22, 10)
            if d <= 1.0:
                light = 0.6 - d * 0.2
                # Darker, dead coloring
                r = clamp(int(110 * light))
                g = clamp(int(18 * light))
                b = clamp(int(15 * light))
                # Deflation wrinkles
                wrinkle = math.sin(px * 0.8 + py * 0.3) * 0.1
                light += wrinkle
                img.putpixel((px, py), noisy_color(r, g, b, 255, 12))

    # Dead eye (rolled back / white)
    ecx, ecy = 26, 35
    for py in range(ecy - 4, ecy + 4):
        for px in range(ecx - 5, ecx + 5):
            if 0 <= px < SIZE and 0 <= py < SIZE:
                d = ellipse_dist(px, py, ecx, ecy, 5, 3)
                if d <= 1.0:
                    img.putpixel((px, py), noisy_color(130, 130, 120, 255, 10))

    # Mouth slack, teeth visible
    for py in range(42, 48):
        for px in range(22, 40):
            if 0 <= px < SIZE and 0 <= py < SIZE:
                d = ellipse_dist(px, py, 30, 45, 9, 3)
                if d <= 1.0:
                    img.putpixel((px, py), noisy_color(20, 5, 5, 255, 6))
    # Some teeth still showing
    for i in range(6):
        tx = 24 + i * 2
        if 0 <= tx < SIZE:
            img.putpixel((tx, 43), noisy_color(170, 160, 130, 255, 8))

    # Blood pool beneath
    for py in range(48, 58):
        for px in range(14, 50):
            d = ellipse_dist(px, py, 32, 53, 17, 5)
            if d <= 1.0:
                dark = 0.8 - d * 0.4
                img.putpixel((px, py), noisy_color(
                    clamp(int(100 * dark)), clamp(int(8 * dark)),
                    clamp(int(5 * dark)), 255, 12))

    # Gore: leaking fluid
    draw_blood_drip(img, 30, 48, 8)
    draw_blood_drip(img, 35, 47, 6)

    add_dither_noise(img, 7)
    img.save(f"{ASSETS}/caco_dead.png")
    print("  caco_dead.png")


def generate_caco_attack():
    img = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 0))
    draw_caco_body(img)
    draw_caco_eye(img, wide=True)
    draw_caco_mouth(img, open_wide=True)
    draw_caco_horns(img)

    # Green energy gathering in mouth
    ecx, ecy = 30, 38
    for r_dist in range(7):
        for angle_step in range(max(4, r_dist * 4)):
            angle = angle_step / max(4, r_dist * 4) * 2 * math.pi
            fx = ecx + math.cos(angle) * r_dist * 0.9
            fy = ecy + math.sin(angle) * r_dist * 0.7 + 2
            if 0 <= int(fx) < SIZE and 0 <= int(fy) < SIZE:
                intensity = 1.0 - r_dist / 7.0
                gr = clamp(int(40 * intensity))
                gg = clamp(int(220 * intensity))
                gb = clamp(int(60 * intensity))
                ga = clamp(int(220 * intensity))
                existing = img.getpixel((int(fx), int(fy)))
                # Blend with existing
                if existing[3] > 0:
                    blend = intensity * 0.7
                    nr = clamp(int(existing[0] * (1 - blend) + gr * blend))
                    ng = clamp(int(existing[1] * (1 - blend) + gg * blend))
                    nb = clamp(int(existing[2] * (1 - blend) + gb * blend))
                    img.putpixel((int(fx), int(fy)), (nr, ng, nb, 255))
                else:
                    img.putpixel((int(fx), int(fy)), (gr, gg, gb, ga))

    # Bright green core
    for dy in range(-2, 3):
        for dx in range(-2, 3):
            px, py = ecx + dx, ecy + 2 + dy
            if 0 <= px < SIZE and 0 <= py < SIZE and abs(dx) + abs(dy) <= 2:
                img.putpixel((px, py), noisy_color(100, 255, 120, 255, 15))

    add_dither_noise(img, 5)
    img.save(f"{ASSETS}/caco_attack.png")
    print("  caco_attack.png")


# ============================================================
# PINKY DEMON SPRITES
# ============================================================

def draw_pinky_body(img, offset_x=0, offset_y=0, lunge=False):
    """Draw the massive muscular pinky body."""
    bcx = 32 + offset_x + (-3 if lunge else 0)
    bcy = 38 + offset_y

    # Main body - wide and low
    body_rx, body_ry = 20, 12
    for py in range(max(0, bcy - body_ry - 1), min(SIZE, bcy + body_ry + 2)):
        for px in range(max(0, bcx - body_rx - 1), min(SIZE, bcx + body_rx + 2)):
            d = ellipse_dist(px, py, bcx, bcy, body_rx, body_ry)
            if d <= 1.0:
                # Pinkish-brown raw meat color with 3D shading
                lx = (px - bcx) / body_rx
                ly = (py - bcy) / body_ry
                nz = math.sqrt(max(0, 1.0 - lx * lx - ly * ly))
                light = (-0.2 * lx + -0.35 * ly + 0.85 * nz)
                light = max(0.3, min(1.2, light))

                # Muscle fiber texture
                fiber = math.sin(px * 1.8 + py * 0.4) * 0.08
                fiber += math.sin(px * 0.5 + py * 2.1) * 0.05
                light += fiber

                # Raw meat coloring
                r = clamp(int(165 * light))
                g = clamp(int(85 * light))
                b = clamp(int(75 * light))

                # Visible muscle fibers (streaks)
                muscle = math.sin(px * 2.5 + py * 0.3) * math.sin(px * 0.3 + py * 1.8)
                if abs(muscle) > 0.7:
                    r = clamp(int(r * 0.85))
                    g = clamp(int(g * 0.7))
                    b = clamp(int(b * 0.7))

                img.putpixel((px, py), noisy_color(r, g, b, 255, 10))

    # Muscle definition ridges
    for ridge_y in [bcy - 6, bcy - 2, bcy + 3]:
        for px in range(bcx - 15, bcx + 15):
            if 0 <= px < SIZE and 0 <= ridge_y < SIZE:
                existing = img.getpixel((px, ridge_y))
                if existing[3] > 0:
                    img.putpixel((px, ridge_y), (
                        clamp(existing[0] - 15),
                        clamp(existing[1] - 10),
                        clamp(existing[2] - 8),
                        255))


def draw_pinky_head(img, offset_x=0, offset_y=0, jaw_open=False):
    """Draw the pinky's massive jaw head."""
    hcx = 14 + offset_x
    hcy = 30 + offset_y

    # Head is mostly jaw - wide
    head_rx, head_ry = 10, 8
    for py in range(max(0, hcy - head_ry - 1), min(SIZE, hcy + head_ry + 2)):
        for px in range(max(0, hcx - head_rx - 1), min(SIZE, hcx + head_rx + 2)):
            d = ellipse_dist(px, py, hcx, hcy, head_rx, head_ry)
            if d <= 1.0:
                light = 1.0 - d * 0.25 + (hcx - px) * 0.02 + (hcy - py) * 0.025
                light = max(0.4, min(1.15, light))
                r = clamp(int(155 * light))
                g = clamp(int(80 * light))
                b = clamp(int(70 * light))
                img.putpixel((px, py), noisy_color(r, g, b, 255, 10))

    # Heavy brow ridge
    for px in range(hcx - 7, hcx + 4):
        for py in range(hcy - 7, hcy - 4):
            if 0 <= px < SIZE and 0 <= py < SIZE:
                d = ellipse_dist(px, py, hcx - 2, hcy - 5, 6, 2)
                if d <= 1.0:
                    img.putpixel((px, py), noisy_color(130, 60, 52, 255, 8))

    # Small angry eyes, barely visible under brow
    for ey_off in [-2, 2]:
        ex = hcx - 2 + ey_off
        ey = hcy - 4
        if 0 <= ex < SIZE and 0 <= ey < SIZE:
            img.putpixel((ex, ey), noisy_color(180, 50, 20, 255, 10))

    jaw_drop = 4 if jaw_open else 0

    # Upper jaw with huge overbite
    for py in range(hcy - 1, hcy + 3):
        for px in range(hcx - 9, hcx + 2):
            if 0 <= px < SIZE and 0 <= py < SIZE:
                img.putpixel((px, py), noisy_color(140, 65, 55, 255, 8))

    # Mouth opening
    mouth_top = hcy + 1
    mouth_bot = hcy + 3 + jaw_drop
    for py in range(mouth_top, mouth_bot):
        for px in range(hcx - 8, hcx + 1):
            if 0 <= px < SIZE and 0 <= py < SIZE:
                img.putpixel((px, py), noisy_color(30, 8, 10, 255, 6))

    if jaw_open:
        # Show throat - dark red interior
        for py in range(hcy + 3, hcy + 6):
            for px in range(hcx - 6, hcx - 1):
                if 0 <= px < SIZE and 0 <= py < SIZE:
                    img.putpixel((px, py), noisy_color(80, 15, 12, 255, 8))

    # Large irregular teeth - top row
    for i in range(7):
        tx = hcx - 8 + i * 1.3
        ty = mouth_top
        tlen = random.randint(2, 4) if jaw_open else random.randint(1, 2)
        if 0 <= int(tx) < SIZE:
            for tl in range(tlen):
                tpy = int(ty + tl)
                if 0 <= tpy < SIZE:
                    bright = 1.0 - tl * 0.15
                    img.putpixel((int(tx), tpy), noisy_color(
                        clamp(int(200 * bright)),
                        clamp(int(190 * bright)),
                        clamp(int(150 * bright)), 255, 10))

    # Bottom teeth
    for i in range(5):
        tx = hcx - 7 + i * 1.5
        ty = mouth_bot - 1
        tlen = random.randint(1, 3) if jaw_open else 1
        if 0 <= int(tx) < SIZE:
            for tl in range(tlen):
                tpy = int(ty - tl)
                if 0 <= tpy < SIZE:
                    bright = 1.0 - tl * 0.15
                    img.putpixel((int(tx), tpy), noisy_color(
                        clamp(int(195 * bright)),
                        clamp(int(185 * bright)),
                        clamp(int(148 * bright)), 255, 10))

    # Lower jaw
    for py in range(mouth_bot, mouth_bot + 2):
        for px in range(hcx - 8, hcx + 1):
            if 0 <= px < SIZE and 0 <= py < SIZE:
                img.putpixel((px, py), noisy_color(145, 70, 60, 255, 8))


def draw_pinky_legs(img, offset_x=0, offset_y=0, lunge=False):
    """Draw stubby powerful legs."""
    bcx = 32 + offset_x + (-3 if lunge else 0)

    # Four legs (quadruped) - 2 visible from side view
    leg_positions = [
        (bcx - 12, 48 + offset_y),  # Front left
        (bcx + 10, 48 + offset_y),  # Back left
    ]

    if lunge:
        # Front legs reaching forward
        leg_positions[0] = (bcx - 16, 46 + offset_y)

    for lx, ly in leg_positions:
        # Thick thigh
        for py in range(int(ly) - 2, min(SIZE, int(ly) + 8)):
            for px in range(int(lx) - 3, min(SIZE, int(lx) + 4)):
                if 0 <= px < SIZE and 0 <= py < SIZE:
                    d = ellipse_dist(px, py, lx, ly + 3, 3.5, 5)
                    if d <= 1.0:
                        light = 1.0 - d * 0.3
                        img.putpixel((px, py), noisy_color(
                            clamp(int(150 * light)),
                            clamp(int(75 * light)),
                            clamp(int(65 * light)), 255, 10))

        # Hoof/foot
        foot_y = ly + 8
        if foot_y + 3 < SIZE:
            draw_filled_ellipse(img, lx, foot_y + 1, 4, 2, 90, 70, 55, 0.5, 8)

    # Visible second pair of legs (slightly behind/above)
    for lx_off, ly_off in [(bcx - 10, 47 + offset_y), (bcx + 12, 47 + offset_y)]:
        if lunge:
            lx_off -= 2
        for py in range(int(ly_off), min(SIZE, int(ly_off) + 6)):
            for px in range(int(lx_off) - 2, min(SIZE, int(lx_off) + 3)):
                if 0 <= px < SIZE and 0 <= py < SIZE:
                    d = ellipse_dist(px, py, lx_off, ly_off + 3, 2.5, 3)
                    if d <= 1.0:
                        light = 0.7 - d * 0.2  # Darker (behind)
                        img.putpixel((px, py), noisy_color(
                            clamp(int(135 * light)),
                            clamp(int(68 * light)),
                            clamp(int(58 * light)), 255, 10))


def generate_pinky_alive():
    img = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 0))
    draw_pinky_body(img)
    draw_pinky_head(img)
    draw_pinky_legs(img)

    # Add flayed skin texture - random darker patches
    for _ in range(15):
        wx = random.randint(15, 50)
        wy = random.randint(28, 48)
        if 0 <= wx < SIZE and 0 <= wy < SIZE:
            existing = img.getpixel((wx, wy))
            if existing[3] > 0:
                draw_gore_wound(img, wx, wy, random.randint(1, 2), 1)

    add_dither_noise(img, 6)
    img.save(f"{ASSETS}/pinky_alive.png")
    print("  pinky_alive.png")


def generate_pinky_dead():
    img = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 0))

    # Collapsed on side
    # Body
    for py in range(30, 52):
        for px in range(8, 56):
            d = ellipse_dist(px, py, 32, 42, 22, 10)
            if d <= 1.0:
                light = 0.55 - d * 0.2
                r = clamp(int(140 * light))
                g = clamp(int(65 * light))
                b = clamp(int(58 * light))
                img.putpixel((px, py), noisy_color(r, g, b, 255, 12))

    # Head tilted, jaw slack
    for py in range(28, 42):
        for px in range(4, 18):
            d = ellipse_dist(px, py, 11, 35, 8, 6)
            if d <= 1.0:
                light = 0.5 - d * 0.15
                img.putpixel((px, py), noisy_color(
                    clamp(int(130 * light)),
                    clamp(int(60 * light)),
                    clamp(int(52 * light)), 255, 10))

    # Slack jaw
    for py in range(36, 42):
        for px in range(4, 14):
            d = ellipse_dist(px, py, 9, 39, 5, 3)
            if d <= 1.0:
                img.putpixel((px, py), noisy_color(25, 6, 8, 255, 6))

    # Dead eyes
    img.putpixel((9, 32), noisy_color(60, 55, 50, 255, 8))

    # Massive wounds
    draw_gore_wound(img, 30, 40, 6, 4)
    draw_gore_wound(img, 40, 38, 4, 3)

    # Exposed muscle/bone
    for px in range(28, 36):
        py = 38
        if 0 <= px < SIZE and 0 <= py < SIZE:
            img.putpixel((px, py), noisy_color(180, 170, 140, 255, 8))  # Bone

    # Large blood pool
    for py in range(48, 60):
        for px in range(10, 54):
            d = ellipse_dist(px, py, 32, 54, 20, 6)
            if d <= 1.0:
                dark = 0.85 - d * 0.4
                img.putpixel((px, py), noisy_color(
                    clamp(int(105 * dark)), clamp(int(8 * dark)),
                    clamp(int(5 * dark)), 255, 14))

    # Limp legs
    draw_line_thick(img, 20, 48, 16, 56, 3, 120, 55, 48, 10)
    draw_line_thick(img, 42, 48, 48, 56, 3, 120, 55, 48, 10)

    # Blood drips from wounds
    draw_blood_drip(img, 30, 44, 10)
    draw_blood_drip(img, 38, 42, 12)
    draw_blood_drip(img, 12, 40, 8)

    add_dither_noise(img, 8)
    img.save(f"{ASSETS}/pinky_dead.png")
    print("  pinky_dead.png")


def generate_pinky_attack():
    img = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 0))
    draw_pinky_body(img, lunge=True)
    draw_pinky_head(img, jaw_open=True)
    draw_pinky_legs(img, lunge=True)

    # Motion blur effect - trailing pixels behind
    for py in range(30, 50):
        px = 52
        if 0 <= px < SIZE and 0 <= py < SIZE:
            existing = img.getpixel((px, py))
            if existing[3] == 0:
                # Add faint trailing edge
                img.putpixel((px, py), noisy_color(100, 50, 45, 60, 15))

    # Add flayed skin details
    for _ in range(10):
        wx = random.randint(12, 48)
        wy = random.randint(30, 48)
        if 0 <= wx < SIZE and 0 <= wy < SIZE:
            existing = img.getpixel((wx, wy))
            if existing[3] > 0:
                draw_gore_wound(img, wx, wy, 1, 1)

    # Brighter angry eyes
    for ey_off in [-2, 2]:
        ex = 12 + ey_off
        ey = 26
        if 0 <= ex < SIZE and 0 <= ey < SIZE:
            img.putpixel((ex, ey), (230, 70, 20, 255))

    # Saliva/drool from open jaw
    for drip_x in [7, 10]:
        for dy in range(4):
            py = 38 + dy
            if 0 <= drip_x < SIZE and 0 <= py < SIZE:
                img.putpixel((drip_x, py), noisy_color(160, 150, 130, 180, 10))

    add_dither_noise(img, 6)
    img.save(f"{ASSETS}/pinky_attack.png")
    print("  pinky_attack.png")


# ============================================================
# MAIN
# ============================================================

if __name__ == "__main__":
    print("Generating Doom-style sprites...")
    print()

    print("IMP:")
    generate_imp_alive()
    generate_imp_dead()
    generate_imp_attack()

    print("ZOMBIE SHOTGUNNER:")
    generate_zombie_alive()
    generate_zombie_dead()
    generate_zombie_attack()

    print("CACODEMON:")
    generate_caco_alive()
    generate_caco_dead()
    generate_caco_attack()

    print("PINKY DEMON:")
    generate_pinky_alive()
    generate_pinky_dead()
    generate_pinky_attack()

    print()
    print(f"All 12 sprites saved to {ASSETS}/")
