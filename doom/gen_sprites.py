"""Generate 8-directional enemy sprites for HELLCAST.
Each enemy: 8 dirs (0=front..7=front-left) + dead + attack = 10 PNGs.
Dirs 5,6,7 are horizontal mirrors of 3,2,1.
"""
import os, math, random
from PIL import Image, ImageDraw

OUT = '/home/kali/btc/doom/assets'
S = 64  # sprite size

def noise(base, amp=20):
    return max(0, min(255, int(base + random.uniform(-amp, amp))))

def nc(r,g,b, amp=15):
    return (noise(r,amp), noise(g,amp), noise(b,amp), 255)

def save(img, name):
    img.save(os.path.join(OUT, name))

def make_base(skin, dark_skin, eye_col):
    """Create a base body template that can be varied per direction."""
    return {'skin': skin, 'dark': dark_skin, 'eye': eye_col}

# ═══════════════════════════════════════════════════
# DRAWING HELPERS
# ═══════════════════════════════════════════════════
def filled_ellipse(d, cx, cy, rx, ry, color, amp=12):
    """Draw a noisy filled ellipse."""
    for y in range(max(0, cy-ry), min(S, cy+ry+1)):
        for x in range(max(0, cx-rx), min(S, cx+rx+1)):
            dx = (x - cx) / max(rx, 1)
            dy = (y - cy) / max(ry, 1)
            if dx*dx + dy*dy <= 1:
                shade = 1.0 - 0.3 * (dx*dx + dy*dy)  # center brighter
                r, g, b = color
                d.point((x, y), nc(r*shade, g*shade, b*shade, amp))

def filled_rect(d, x0, y0, x1, y1, color, amp=12):
    for y in range(max(0,y0), min(S,y1)):
        for x in range(max(0,x0), min(S,x1)):
            r,g,b = color
            d.point((x,y), nc(r,g,b,amp))

def draw_teeth(d, x0, y0, w, h, count=5):
    gap = w / count
    for i in range(count):
        tx = int(x0 + i * gap)
        for dy in range(h):
            for dx in range(max(1, int(gap*0.6))):
                if 0 <= tx+dx < S and 0 <= y0+dy < S:
                    d.point((tx+dx, y0+dy), nc(210, 200, 190, 10))

# ═══════════════════════════════════════════════════
# IMP — hunched demon
# ═══════════════════════════════════════════════════
def draw_imp(direction):
    """direction: 0=front, 1=FR, 2=right, 3=BR, 4=back"""
    img = Image.new('RGBA', (S, S), (0,0,0,0))
    d = ImageDraw.Draw(img)
    px = img.load()
    skin = (90, 45, 15)
    dark = (55, 25, 8)

    random.seed(42 + direction)

    # Legs
    if direction <= 1 or direction == 4:
        filled_rect(d, 22, 48, 30, 64, dark)
        filled_rect(d, 35, 48, 43, 64, dark)
    elif direction == 2:
        filled_rect(d, 28, 48, 38, 64, dark)
        filled_rect(d, 22, 50, 30, 64, (40,20,5))
    else:
        filled_rect(d, 25, 48, 35, 64, dark)

    # Body
    filled_ellipse(d, 32, 36, 14, 12, skin)
    # Spine bumps (back views)
    if direction >= 3:
        for i in range(5):
            filled_rect(d, 29, 26+i*4, 35, 28+i*4, (70,35,12))

    # Arms
    if direction == 0:  # front: both arms visible
        filled_rect(d, 8, 28, 18, 48, skin)
        filled_rect(d, 46, 28, 56, 48, skin)
        # claws
        for cx in [8,12,16]:
            d.line([(cx,48),(cx-2,54)], fill=nc(40,20,5,5), width=2)
        for cx in [48,52,56]:
            d.line([(cx,48),(cx+2,54)], fill=nc(40,20,5,5), width=2)
    elif direction == 1:
        filled_rect(d, 10, 28, 20, 48, skin)
        filled_rect(d, 44, 30, 54, 46, dark)
    elif direction == 2:  # side
        filled_rect(d, 20, 28, 30, 48, skin)
        d.line([(22,48),(18,55)], fill=nc(40,20,5,5), width=2)
    elif direction == 3:
        filled_rect(d, 12, 30, 22, 46, dark)
        filled_rect(d, 42, 28, 52, 48, skin)
    else:  # back
        filled_rect(d, 10, 28, 20, 48, dark)
        filled_rect(d, 44, 28, 54, 48, dark)

    # Head
    filled_ellipse(d, 32, 18, 12, 11, skin)

    # Horns
    d.line([(22,10),(16,0)], fill=nc(35,15,5,5), width=3)
    d.line([(42,10),(48,0)], fill=nc(35,15,5,5), width=3)

    if direction <= 1:  # face visible
        # Eye sockets
        filled_ellipse(d, 25, 16, 5, 4, (10,2,0))
        filled_ellipse(d, 39, 16, 5, 4, (10,2,0))
        # Eyes glow
        filled_ellipse(d, 25, 16, 3, 2, (255,50,0), 5)
        filled_ellipse(d, 39, 16, 3, 2, (255,50,0), 5)
        # Mouth
        filled_rect(d, 23, 23, 41, 28, (60,5,5))
        draw_teeth(d, 24, 23, 16, 3, 5)
    elif direction == 2:  # side profile
        filled_ellipse(d, 28, 16, 4, 3, (10,2,0))
        filled_ellipse(d, 28, 16, 2, 1, (255,50,0), 5)
        filled_rect(d, 20, 23, 32, 27, (60,5,5))
        draw_teeth(d, 21, 23, 10, 3, 3)
    elif direction >= 3:  # back of head
        filled_ellipse(d, 32, 18, 11, 10, dark)  # darker back of skull

    return img

def draw_imp_attack():
    img = draw_imp(0)
    d = ImageDraw.Draw(img)
    # Arms thrust forward with fireball
    filled_rect(d, 4, 26, 16, 36, (90,45,15))
    filled_rect(d, 48, 26, 60, 36, (90,45,15))
    # Fireball
    filled_ellipse(d, 32, 34, 8, 7, (255,160,20), 5)
    filled_ellipse(d, 32, 33, 5, 4, (255,240,100), 3)
    filled_ellipse(d, 32, 32, 2, 2, (255,255,255), 2)
    return img

def draw_imp_dead():
    img = Image.new('RGBA', (S, S), (0,0,0,0))
    d = ImageDraw.Draw(img)
    random.seed(142)
    filled_ellipse(d, 32, 56, 24, 8, (60,5,5))
    filled_ellipse(d, 30, 52, 16, 7, (90,15,8))
    filled_ellipse(d, 32, 46, 12, 10, (70,35,12))
    # gore
    for _ in range(8):
        x,y = random.randint(20,44), random.randint(44,60)
        filled_rect(d, x, y, x+3, y+3, (120,10,5))
    return img

# ═══════════════════════════════════════════════════
# ZOMBIE SHOTGUNNER
# ═══════════════════════════════════════════════════
def draw_zombie(direction):
    img = Image.new('RGBA', (S, S), (0,0,0,0))
    d = ImageDraw.Draw(img)
    random.seed(100 + direction)
    uniform = (60, 75, 45)
    skin = (100, 115, 85)

    # Boots
    filled_rect(d, 22, 56, 30, 64, (40,40,25))
    filled_rect(d, 36, 56, 44, 64, (40,40,25))
    # Pants
    filled_rect(d, 22, 42, 30, 58, uniform)
    filled_rect(d, 36, 42, 44, 58, uniform)
    # Torso
    filled_rect(d, 18, 22, 46, 44, uniform)
    # Wound on chest (front/front-side)
    if direction <= 2:
        filled_ellipse(d, 36, 32, 5, 4, (100,20,15))
        filled_ellipse(d, 36, 32, 3, 2, (140,30,20))

    # Arms
    if direction == 0:
        filled_rect(d, 8, 24, 18, 42, uniform)
        filled_rect(d, 46, 24, 56, 42, uniform)
    elif direction == 1:
        filled_rect(d, 10, 24, 20, 42, uniform)
        filled_rect(d, 44, 26, 54, 40, (50,60,35))
    elif direction == 2:
        filled_rect(d, 16, 24, 26, 42, uniform)
    elif direction == 3:
        filled_rect(d, 40, 24, 50, 42, (50,60,35))
    else:
        filled_rect(d, 10, 24, 20, 42, (50,60,35))
        filled_rect(d, 44, 24, 54, 42, (50,60,35))

    # Shotgun (visible from most angles)
    if direction <= 2:
        # held at side
        filled_rect(d, 50, 18, 54, 46, (50,50,50))  # barrel
        filled_rect(d, 48, 40, 56, 48, (80,50,20))   # stock
    elif direction == 3:
        filled_rect(d, 42, 20, 46, 46, (50,50,50))
    elif direction == 4:
        filled_rect(d, 46, 20, 50, 44, (50,50,50))

    # Head
    filled_ellipse(d, 32, 14, 10, 10, skin)
    # Helmet
    filled_rect(d, 22, 4, 42, 10, (50,60,35))

    if direction <= 1:
        # Face: dead eyes, exposed jaw
        filled_ellipse(d, 26, 13, 3, 3, (20,20,15))
        filled_ellipse(d, 38, 13, 3, 3, (20,20,15))
        filled_ellipse(d, 26, 13, 2, 2, (200,200,190), 5)
        filled_ellipse(d, 38, 13, 2, 2, (200,200,190), 5)
        # red pupils
        d.point((27,13), nc(180,20,20,5))
        d.point((39,13), nc(180,20,20,5))
        filled_rect(d, 26, 19, 38, 24, (80,90,65))
        draw_teeth(d, 27, 19, 10, 2, 3)
        # blood drip
        filled_rect(d, 30, 23, 33, 27, (120,15,10))
    elif direction == 2:
        filled_ellipse(d, 30, 13, 3, 3, (20,20,15))
        filled_ellipse(d, 30, 13, 2, 2, (200,200,190), 5)
        filled_rect(d, 24, 19, 34, 23, (80,90,65))
    elif direction >= 3:
        filled_ellipse(d, 32, 14, 9, 9, (80,95,65))

    return img

def draw_zombie_attack():
    img = draw_zombie(0)
    d = ImageDraw.Draw(img)
    # Shotgun raised horizontal
    filled_rect(d, 8, 26, 56, 30, (50,50,50))
    filled_rect(d, 10, 27, 52, 29, (65,65,65))
    # Muzzle flash
    filled_ellipse(d, 6, 28, 6, 5, (255,240,150), 5)
    filled_ellipse(d, 6, 28, 3, 3, (255,255,255), 2)
    return img

def draw_zombie_dead():
    img = Image.new('RGBA', (S, S), (0,0,0,0))
    d = ImageDraw.Draw(img)
    random.seed(200)
    filled_ellipse(d, 32, 56, 22, 7, (40,40,25))
    filled_ellipse(d, 30, 50, 16, 8, (60,75,45))
    filled_ellipse(d, 34, 44, 10, 8, (100,115,85))
    # dropped shotgun
    filled_rect(d, 42, 55, 58, 58, (50,50,50))
    filled_rect(d, 44, 57, 54, 60, (80,50,20))
    # blood pool
    filled_ellipse(d, 28, 56, 14, 5, (80,10,5))
    return img

# ═══════════════════════════════════════════════════
# CACODEMON — floating sphere
# ═══════════════════════════════════════════════════
def draw_caco(direction):
    img = Image.new('RGBA', (S, S), (0,0,0,0))
    d = ImageDraw.Draw(img)
    px = img.load()
    random.seed(300 + direction)

    # Main body sphere with 3D shading
    cx, cy, r = 32, 32, 24
    for y in range(max(0,cy-r), min(S,cy+r+1)):
        for x in range(max(0,cx-r), min(S,cx+r+1)):
            dx = (x-cx)/r
            dy = (y-cy)/r
            if dx*dx+dy*dy > 1: continue
            # 3D sphere shading (light from top-left)
            shade = 0.5 + 0.5 * max(0, -dx*0.4 - dy*0.6 + 0.3)
            shade = min(1.2, shade)
            n = random.uniform(-12, 12)
            rv = min(255, max(0, int(130 * shade + n)))
            gv = min(255, max(0, int(25 * shade + n*0.5)))
            bv = min(255, max(0, int(25 * shade + n*0.5)))
            # veins
            if random.random() < 0.03:
                rv = min(255, rv + 40)
            # pustules
            if random.random() < 0.01:
                rv = min(255, rv + 20)
                gv = min(255, gv + 15)
            px[x, y] = (rv, gv, bv, 255)

    # Eye position shifts with direction
    eye_x = 32 + (direction - 2) * 3 if direction <= 4 else 32
    eye_y = 24

    if direction <= 2 or direction == 4:
        # Eye
        filled_ellipse(d, eye_x, eye_y, 9, 8, (0,30,0))
        filled_ellipse(d, eye_x, eye_y, 7, 6, (0,160,0))
        filled_ellipse(d, eye_x, eye_y-1, 4, 3, (0,230,40))
        filled_ellipse(d, eye_x+1, eye_y-2, 2, 1, (180,255,180), 3)
        # Slit pupil
        filled_rect(d, eye_x-1, eye_y-3, eye_x+1, eye_y+3, (0,0,0))
    elif direction == 3:
        # Eye partially visible
        filled_ellipse(d, 38, eye_y, 6, 6, (0,30,0))
        filled_ellipse(d, 38, eye_y, 4, 4, (0,160,0))

    # Mouth (front-facing views)
    if direction <= 1:
        filled_ellipse(d, 32, 42, 14, 7, (50,5,5))
        draw_teeth(d, 20, 37, 24, 3, 7)
        draw_teeth(d, 22, 45, 20, 3, 5)
    elif direction == 2:
        filled_ellipse(d, 26, 42, 10, 6, (50,5,5))
        draw_teeth(d, 18, 38, 16, 3, 4)

    # Small horns
    d.line([(22,10),(18,3)], fill=(80,15,15,255), width=2)
    d.line([(42,10),(46,3)], fill=(80,15,15,255), width=2)

    return img

def draw_caco_attack():
    img = draw_caco(0)
    d = ImageDraw.Draw(img)
    # Mouth wide open with green energy
    filled_ellipse(d, 32, 42, 16, 10, (30,5,5))
    draw_teeth(d, 18, 34, 28, 4, 8)
    draw_teeth(d, 20, 48, 24, 4, 6)
    # Green energy ball
    filled_ellipse(d, 32, 42, 9, 8, (20,200,40), 5)
    filled_ellipse(d, 32, 41, 5, 4, (100,255,120), 3)
    filled_ellipse(d, 32, 40, 2, 2, (255,255,255), 2)
    return img

def draw_caco_dead():
    img = Image.new('RGBA', (S, S), (0,0,0,0))
    d = ImageDraw.Draw(img)
    random.seed(400)
    filled_ellipse(d, 32, 50, 22, 14, (70,12,12))
    filled_ellipse(d, 32, 44, 18, 12, (100,20,20))
    # dead eye
    filled_ellipse(d, 32, 38, 6, 5, (0,20,0))
    filled_ellipse(d, 32, 38, 3, 3, (0,60,0))
    filled_ellipse(d, 28, 54, 10, 4, (80,5,5))
    return img

# ═══════════════════════════════════════════════════
# PINKY DEMON — bull quadruped
# ═══════════════════════════════════════════════════
def draw_pinky(direction):
    img = Image.new('RGBA', (S, S), (0,0,0,0))
    d = ImageDraw.Draw(img)
    random.seed(500 + direction)
    skin = (150, 75, 75)
    dark = (100, 45, 45)

    # Body — massive low ellipse
    filled_ellipse(d, 32, 38, 22, 14, skin)
    filled_ellipse(d, 32, 32, 20, 10, dark)  # darker top

    # Spine ridges (back views)
    if direction >= 2:
        for i in range(5):
            filled_rect(d, 25+i*3, 24, 27+i*3, 30, (80,35,35))

    # Legs
    if direction == 0 or direction == 4:
        filled_rect(d, 14, 44, 22, 62, skin)
        filled_rect(d, 42, 44, 50, 62, skin)
        filled_rect(d, 18, 38, 26, 52, dark)
        filled_rect(d, 38, 38, 46, 52, dark)
    elif direction == 2:
        # side: 2 legs visible
        filled_rect(d, 18, 44, 28, 62, skin)
        filled_rect(d, 36, 42, 46, 62, skin)
    else:
        filled_rect(d, 16, 44, 24, 62, skin)
        filled_rect(d, 40, 44, 48, 62, skin)

    # Hooves
    filled_rect(d, 12, 58, 24, 64, (60,30,30))
    filled_rect(d, 40, 58, 52, 64, (60,30,30))

    # Head
    filled_ellipse(d, 32, 20, 16, 12, skin)
    filled_rect(d, 16, 10, 48, 16, (80,35,35))  # heavy brow

    if direction <= 1:
        # Small angry eyes
        filled_ellipse(d, 24, 14, 3, 2, (20,10,0))
        filled_ellipse(d, 40, 14, 3, 2, (20,10,0))
        d.point((24,14), nc(220,200,0,5))
        d.point((40,14), nc(220,200,0,5))
        # MASSIVE jaw
        filled_rect(d, 16, 24, 48, 36, (60,20,20))
        draw_teeth(d, 17, 24, 30, 5, 8)
        draw_teeth(d, 19, 34, 26, 4, 6)
        # drool
        d.line([(26,36),(24,42)], fill=nc(170,140,130,5), width=1)
        d.line([(38,36),(40,41)], fill=nc(170,140,130,5), width=1)
    elif direction == 2:
        filled_ellipse(d, 28, 14, 3, 2, (20,10,0))
        d.point((28,14), nc(220,200,0,5))
        filled_rect(d, 18, 24, 38, 34, (60,20,20))
        draw_teeth(d, 19, 24, 18, 4, 5)
    elif direction >= 3:
        filled_ellipse(d, 32, 20, 14, 11, dark)
        # back of head

    # Nostrils (front)
    if direction <= 1:
        d.point((29,20), nc(50,15,15,5))
        d.point((35,20), nc(50,15,15,5))

    return img

def draw_pinky_attack():
    img = draw_pinky(0)
    d = ImageDraw.Draw(img)
    # Jaw wide open, lunging
    filled_rect(d, 12, 22, 52, 40, (50,12,12))
    draw_teeth(d, 14, 22, 36, 6, 9)
    draw_teeth(d, 16, 38, 32, 5, 7)
    # blood on teeth
    filled_rect(d, 22, 26, 26, 30, (160,10,5))
    filled_rect(d, 38, 28, 42, 32, (160,10,5))
    return img

def draw_pinky_dead():
    img = Image.new('RGBA', (S, S), (0,0,0,0))
    d = ImageDraw.Draw(img)
    random.seed(600)
    filled_ellipse(d, 32, 54, 26, 10, (60,20,20))
    filled_ellipse(d, 30, 48, 20, 10, (100,45,45))
    filled_ellipse(d, 34, 42, 14, 8, (150,75,75))
    # teeth scattered
    for _ in range(4):
        x = random.randint(24, 42)
        d.point((x, random.randint(48,56)), nc(200,190,180,5))
    filled_ellipse(d, 26, 56, 12, 5, (90,10,5))
    return img

# ═══════════════════════════════════════════════════
# GENERATE ALL
# ═══════════════════════════════════════════════════
os.makedirs(OUT, exist_ok=True)

enemies = [
    ('imp', draw_imp, draw_imp_attack, draw_imp_dead),
    ('zombie', draw_zombie, draw_zombie_attack, draw_zombie_dead),
    ('caco', draw_caco, draw_caco_attack, draw_caco_dead),
    ('pinky', draw_pinky, draw_pinky_attack, draw_pinky_dead),
]

for name, draw_dir, draw_atk, draw_dead in enemies:
    # 5 unique directions: 0=front, 1=front-right, 2=right, 3=back-right, 4=back
    for d in range(5):
        img = draw_dir(d)
        save(img, f'{name}_{d}.png')
        print(f'  {name}_{d}.png')

    # Mirror: 5=back-left(mirror of 3), 6=left(mirror of 2), 7=front-left(mirror of 1)
    for src, dst in [(3,5), (2,6), (1,7)]:
        img = draw_dir(src).transpose(Image.FLIP_LEFT_RIGHT)
        save(img, f'{name}_{dst}.png')
        print(f'  {name}_{dst}.png (mirrored from {src})')

    # Attack + Dead
    save(draw_atk(), f'{name}_attack.png')
    print(f'  {name}_attack.png')
    save(draw_dead(), f'{name}_dead.png')
    print(f'  {name}_dead.png')

print(f'\nDone! {len(enemies) * 10} sprites generated.')
