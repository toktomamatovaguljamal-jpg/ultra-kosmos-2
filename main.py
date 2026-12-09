import pygame
import random
import json
import math
from array import array

pygame.init()

# ҮН
sound_on = True
try:
    pygame.mixer.init(frequency=22050, size=-16, channels=1)
except Exception:
    sound_on = False


def make_sound(freq, duration=0.12, volume=0.3, end_freq=None):
    if not sound_on:
        return None
    try:
        samples = array('h')
        rate = 22050
        if end_freq is None:
            end_freq = freq

        total = max(1, int(rate * duration))

        for i in range(total):
            t = i / rate
            progress = i / max(1, total)
            fade = max(0.0, 1.0 - progress) ** 1.5
            current_freq = freq + (end_freq - freq) * progress

            wave = (
                math.sin(2 * math.pi * current_freq * t) * 0.75
                + math.sin(2 * math.pi * current_freq * 2 * t) * 0.18
            )

            samples.append(int(32767 * volume * fade * wave))

        return pygame.mixer.Sound(buffer=samples.tobytes())
    except Exception:
        return None


sounds = {
    "shoot": make_sound(1100, 0.09, 0.17, 480),
    "boom": make_sound(150, 0.30, 0.40, 45),
    "coin": make_sound(650, 0.16, 0.25, 1450),
    "boss": make_sound(100, 0.65, 0.30, 260),
    "hit": make_sound(260, 0.20, 0.28, 80),
    "bonus": make_sound(500, 0.25, 0.25, 1500),
}


def play_sound(name):
    if not sound_on:
        return
    try:
        if sounds.get(name):
            sounds[name].play()
    except Exception:
        pass


info = pygame.display.Info()
W = info.current_w if info.current_w > 0 else 720
H = info.current_h if info.current_h > 0 else 1280

try:
    screen = pygame.display.set_mode((W, H), pygame.FULLSCREEN)
except Exception:
    screen = pygame.display.set_mode((W, H))

pygame.display.set_caption("УЛЬТРА КОСМОС 2.0")
clock = pygame.time.Clock()

WHITE = (255, 255, 255)
BLUE = (35, 170, 255)
CYAN = (70, 235, 255)
RED = (255, 65, 65)
GREEN = (50, 240, 120)
YELLOW = (255, 220, 40)
GOLD = (255, 200, 50)
PURPLE = (180, 80, 255)
DARK = (5, 8, 28)
SILVER = (175, 190, 210)
ORANGE = (255, 140, 30)
AMBER = (245, 165, 25)
CORAL = (245, 75, 130)
COBALT = (30, 125, 245)


def get_font(size, bold=True, italic=False):
    for name in ["arialblack", "dejavusans", "freesans", "sans"]:
        try:
            f = pygame.font.SysFont(name, int(size), bold=bold, italic=italic)
            if f is not None:
                return f
        except Exception:
            pass
    return pygame.font.Font(None, int(size) + 12)


font = get_font(48, True, False)
small = get_font(36, True, False)
big = get_font(min(94, max(54, int(W * 0.132))), True, True)
over_stat_font = get_font(min(62, max(38, int(W * 0.088))), True, True)
over_sub_font = get_font(min(44, max(28, int(W * 0.062))), True, False)
title_font = get_font(min(92, max(44, int(W * 0.132))), True, True)
brand_font = get_font(min(84, max(40, int(W * 0.12))), True, True)
menu_font = get_font(min(64, max(38, int(W * 0.092))), True, True)
hud_font = get_font(40, True, False)
profile_big = get_font(min(68, max(42, int(W * 0.098))), True, True)
profile_med = get_font(min(44, max(28, int(W * 0.062))), True, False)
logo_font_lg = get_font(min(96, max(52, int(W * 0.134))), True, True)
logo_font_md = get_font(min(68, max(38, int(W * 0.095))), True, True)

# СКИНДЕР (7 СКИН)
ship_colors = [
    (40, 190, 255),
    (255, 70, 70),
    (180, 80, 255),
    (255, 190, 40),
    (50, 255, 150),
    (255, 95, 185),
    (90, 235, 255),
]

ship_names = [
    "БАШТАЛГЫЧ",
    "ОТ КЕМЕ",
    "КӨК КЕМЕ",
    "АЛТЫН КЕМЕ",
    "УЛЬТРА КЕМЕ",
    "ПЛАЗМА КЕМЕ",
    "ГАЛАКТИКА КЕМЕ",
]

ship_prices = [0, 30, 60, 100, 200, 320, 500]
NUM_SHIPS = len(ship_names)

# САКТОО
SAVE_FILE = "space_save.json"

data = {
    "coins": 0,
    "ship": 0,
    "unlocked": [0],
    "upgrade": 1,
    "level": 1,
}

try:
    with open(SAVE_FILE, "r", encoding="utf-8") as f:
        loaded = json.load(f)
        if isinstance(loaded, dict):
            data.update(loaded)
except Exception:
    pass

data["coins"] = max(0, int(data.get("coins", 0)))
data["ship"] = max(0, min(NUM_SHIPS - 1, int(data.get("ship", 0))))
data["upgrade"] = max(1, min(5, int(data.get("upgrade", 1))))
data["level"] = max(1, int(data.get("level", 1)))
data["unlocked"] = [
    int(i) for i in data.get("unlocked", [0])
    if isinstance(i, int) and 0 <= i < NUM_SHIPS
]

if 0 not in data["unlocked"]:
    data["unlocked"].append(0)


def save():
    try:
        with open(SAVE_FILE, "w", encoding="utf-8") as f:
            json.dump(data, f)
    except Exception:
        pass


# ФОН
stars = [
    [
        random.randrange(max(1, W)),
        random.randrange(max(1, H)),
        random.randint(1, 3),
        random.randint(1, 3),
    ]
    for _ in range(130)
]

shake_timer = 0
shake_power = 0


def trigger_shake(power=8, frames=10):
    global shake_timer, shake_power
    shake_power = max(shake_power, power)
    shake_timer = max(shake_timer, frames)


def background():
    screen.fill(DARK)

    for s in stars:
        s[1] += s[3]

        if s[1] > H:
            s[1] = 0
            s[0] = random.randrange(max(1, W))

        pygame.draw.circle(
            screen, (100, 130, 190),
            (int(s[0]), int(s[1])), s[2]
        )

    pygame.draw.circle(screen, (20, 45, 100), (W - 55, 160), 40)
    pygame.draw.circle(screen, (60, 120, 180), (W - 55, 160), 40, 3)


def text(msg, x, y, color=WHITE, f=font):
    img = f.render(str(msg), True, color)
    screen.blit(img, (int(x), int(y)))


def center(msg, x, y, color=WHITE, f=font):
    img = f.render(str(msg), True, color)
    screen.blit(img, img.get_rect(center=(int(x), int(y))))


def styled_center(msg, x, y, color=WHITE, f=profile_med, shadow=(0, 0, 0)):
    for dx, dy in [(-2, 0), (2, 0), (0, -2), (0, 2), (3, 4), (5, 6)]:
        img_s = f.render(str(msg), True, shadow)
        screen.blit(img_s, img_s.get_rect(center=(int(x) + dx, int(y) + dy)))
    img = f.render(str(msg), True, color)
    screen.blit(img, img.get_rect(center=(int(x), int(y))))


# ТАЗА МЕТАЛЛ ГРАДИЕНТ ЖАНА ТАК КОНТУРЛУУ ТАМГАЛАР
def space_logo_text(
    msg,
    x,
    y,
    f=logo_font_lg,
    top_color=(85, 118, 162),
    mid_color=(250, 252, 255),
    bot_color=(190, 206, 226),
    streak_color=(140, 185, 235),
):
    s_str = str(msg)
    cx, cy = int(x), int(y)
    base_rect = f.render(s_str, True, WHITE).get_rect(center=(cx, cy))

    for dx, dy in [(-2, 0), (2, 0), (0, -2), (0, 2), (3, 4), (6, 8)]:
        sh = f.render(s_str, True, (3, 7, 18))
        screen.blit(sh, sh.get_rect(center=(cx + dx, cy + dy)))

    glow_w = max(40, base_rect.width + 64)
    glow_h = max(14, int(base_rect.height * 0.58))
    glow_surf = pygame.Surface((glow_w, glow_h), pygame.SRCALPHA)
    pygame.draw.ellipse(
        glow_surf,
        (streak_color[0], streak_color[1], streak_color[2], 24),
        (0, 0, glow_w, glow_h),
    )
    screen.blit(glow_surf, glow_surf.get_rect(center=(cx, cy)))

    streak_surf = pygame.Surface((glow_w + 24, base_rect.height + 12), pygame.SRCALPHA)
    sw, sh_total = streak_surf.get_size()
    line_positions = [
        (0.24, 1, 28),
        (0.52, 2, 36),
        (0.80, 1, 28),
    ]
    for ratio, thickness, alpha in line_positions:
        ly = int(sh_total * ratio)
        pygame.draw.line(
            streak_surf,
            (streak_color[0], streak_color[1], streak_color[2], alpha),
            (16, ly),
            (sw - 16, ly),
            thickness,
        )
    screen.blit(streak_surf, streak_surf.get_rect(center=(cx, cy)))

    fg_img = f.render(s_str, True, WHITE).convert_alpha()
    w_img, h_img = fg_img.get_size()
    if w_img > 0 and h_img > 0:
        grad = pygame.Surface((w_img, h_img), pygame.SRCALPHA)
        for yy in range(h_img):
            t = yy / max(1, h_img - 1)
            if t < 0.48:
                k = t / 0.48
                r = int(top_color[0] + (mid_color[0] - top_color[0]) * k)
                g = int(top_color[1] + (mid_color[1] - top_color[1]) * k)
                b = int(top_color[2] + (mid_color[2] - top_color[2]) * k)
            else:
                k = (t - 0.48) / 0.52
                r = int(mid_color[0] + (bot_color[0] - mid_color[0]) * k)
                g = int(mid_color[1] + (bot_color[1] - mid_color[1]) * k)
                b = int(mid_color[2] + (bot_color[2] - mid_color[2]) * k)
            pygame.draw.line(grad, (r, g, b, 255), (0, yy), (w_img, yy))
        fg_img.blit(grad, (0, 0), special_flags=pygame.BLEND_RGBA_MULT)

    screen.blit(fg_img, base_rect)


def button(msg, rect, color=BLUE, f=menu_font):
    r = pygame.Rect(rect)
    shadow_r = pygame.Rect(r.x, r.y + 5, r.width, r.height)
    pygame.draw.rect(screen, (6, 12, 32), shadow_r, border_radius=20)
    pygame.draw.rect(screen, color, r, border_radius=20)
    pygame.draw.rect(screen, WHITE, r, 3, border_radius=20)
    styled_center(msg, r.centerx, r.centery, WHITE, f)


# ОЮН
player_x = W // 2
player_y = H * 0.78
target_x = player_x
target_y = player_y

hp = 5
score = 0
level = data["level"]
level_up_banner = 0

bullets = []
enemy_bullets = []
enemies = []
coins = []
bonuses = []
particles = []
flames = []

boss = None
boss_hp = 0
boss_max = 0
boss_pause = 0
boss_phase = 1

BOSS_LEVEL_STEP = 5
next_boss_level = BOSS_LEVEL_STEP
MAX_ENEMIES = 9

fire_timer = 0
enemy_timer = 0
shield_timer = 0
triple_timer = 0
glow_timer = 0

state = "menu"
finger = False

TOUCH_OFFSET = 150


def set_target(x, y):
    global target_x, target_y
    target_x = x
    target_y = y - TOUCH_OFFSET


def reset_game():
    global player_x, player_y, target_x, target_y
    global hp, score, level, level_up_banner
    global bullets, enemy_bullets, enemies, coins, bonuses
    global particles, flames, boss, boss_hp, boss_max, boss_pause, boss_phase
    global next_boss_level
    global fire_timer, enemy_timer, shield_timer, triple_timer, glow_timer
    global shake_timer, shake_power

    player_x = W // 2
    player_y = H * 0.78
    target_x = player_x
    target_y = player_y

    hp = 5
    score = 0
    level = 1
    level_up_banner = 0
    data["level"] = 1
    save()

    bullets = []
    enemy_bullets = []
    enemies = []
    coins = []
    bonuses = []
    particles = []
    flames = []

    boss = None
    boss_hp = 0
    boss_max = 0
    boss_pause = 0
    boss_phase = 1
    next_boss_level = BOSS_LEVEL_STEP

    fire_timer = 0
    enemy_timer = 0
    shield_timer = 0
    triple_timer = 0
    glow_timer = 0
    shake_timer = 0
    shake_power = 0


# ЖАЛЫН
def add_flame():
    flames.append([
        player_x + random.randint(-18, 18),
        player_y + 46,
        random.randint(6, 13),
        random.randint(10, 20),
    ])


def draw_flames():
    for f in flames[:]:
        f[1] += random.randint(3, 7)
        f[3] -= 1

        pygame.draw.circle(
            screen, ORANGE,
            (int(f[0]), int(f[1])), max(2, f[2] + 2)
        )
        pygame.draw.circle(
            screen, YELLOW,
            (int(f[0]), int(f[1])), max(1, f[2])
        )

        if f[3] <= 0 or f[1] > H:
            flames.remove(f)


# ӨТӨ КООЗДОНГОН РАКЕТА
def draw_player():
    x = int(player_x)
    y = int(player_y)
    c = ship_colors[data["ship"]]
    aura = (
        max(0, min(255, c[0] // 3 + 15)),
        max(0, min(255, c[1] // 3 + 35)),
        max(0, min(255, c[2] // 3 + 65)),
    )

    pygame.draw.circle(screen, aura, (x, y), 64, 2)

    if glow_timer > 0:
        pygame.draw.circle(screen, (30, 100, 180), (x, y), 78, 4)
        pygame.draw.circle(screen, (50, 180, 255), (x, y), 67, 2)

    pygame.draw.polygon(screen, c, [
        (x - 16, y + 14),
        (x - 42, y + 48),
        (x - 12, y + 36),
    ])
    pygame.draw.polygon(screen, c, [
        (x + 16, y + 14),
        (x + 42, y + 48),
        (x + 12, y + 36),
    ])

    pygame.draw.polygon(screen, SILVER, [
        (x, y - 74),
        (x - 66, y + 44),
        (x - 22, y + 25),
        (x, y + 42),
        (x + 22, y + 25),
        (x + 66, y + 44),
    ])

    pygame.draw.polygon(screen, c, [
        (x, y - 70),
        (x - 52, y + 38),
        (x - 18, y + 22),
        (x, y + 38),
        (x + 18, y + 22),
        (x + 52, y + 38),
    ])

    pygame.draw.line(screen, WHITE, (x - 18, y - 10), (x - 50, y + 34), 3)
    pygame.draw.line(screen, WHITE, (x + 18, y - 10), (x + 50, y + 34), 3)
    pygame.draw.circle(screen, CYAN, (x - 56, y + 38), 4)
    pygame.draw.circle(screen, CYAN, (x + 56, y + 38), 4)

    pygame.draw.polygon(screen, WHITE, [
        (x, y - 58),
        (x - 18, y + 35),
        (x, y + 23),
        (x + 18, y + 35),
    ])

    pygame.draw.polygon(screen, c, [
        (x, y - 45),
        (x - 10, y + 18),
        (x + 10, y + 18),
    ])

    pygame.draw.circle(screen, WHITE, (x, y - 62), 4)

    pygame.draw.ellipse(screen, (15, 35, 70), (x - 15, y - 30, 30, 40))
    pygame.draw.ellipse(screen, BLUE, (x - 12, y - 27, 24, 35))
    pygame.draw.ellipse(screen, WHITE, (x - 6, y - 23, 8, 15))
    pygame.draw.circle(screen, CYAN, (x + 4, y - 6), 3)

    pygame.draw.rect(screen, RED, (x - 28, y + 26, 12, 24), border_radius=5)
    pygame.draw.rect(screen, RED, (x + 16, y + 26, 12, 24), border_radius=5)
    pygame.draw.rect(screen, SILVER, (x - 27, y + 26, 10, 8), border_radius=3)
    pygame.draw.rect(screen, SILVER, (x + 17, y + 26, 10, 8), border_radius=3)

    if shield_timer > 0:
        pygame.draw.circle(screen, BLUE, (x, y), 74, 5)


# ЧОҢОЙТУЛГАН НЛО ДУШМАН (1.45x + АЗАЙТЫЛГАН САНЫ ЖАНА ОГУ)
ENEMY_SCALE = 1.45


def create_enemy():
    ship_idx = data["ship"]
    n = random.randint(2, 5) + level // 2 + ship_idx * 12 + (ship_idx ** 2)
    can_shoot = random.random() < min(0.85, 0.35 + ship_idx * 0.08)

    enemies.append({
        "x": random.randint(105, max(110, W - 105)),
        "y": -120,
        "hp": n,
        "max": n,
        "speed": random.uniform(4.8, 7.4) + level * 0.35 + ship_idx * 1.25,
        "type": random.randint(0, 2),
        "phase": random.random() * 6,
        "can_shoot": can_shoot,
        "shoot_timer": random.randint(max(42, 80 - ship_idx * 4), max(80, 145 - ship_idx * 7)),
    })


def draw_enemy(e):
    x = int(e["x"])
    y = int(e["y"])
    s = ENEMY_SCALE

    def sx(dx):
        return int(x + dx * s)

    def sy(dy):
        return int(y + dy * s)

    def sw(w):
        return max(1, int(w * s))

    colors = [
        (80, 220, 255),
        (180, 80, 255),
        (255, 110, 60),
    ]

    c = colors[e["type"]]

    pygame.draw.ellipse(screen, (30, 45, 75), (sx(-62), sy(-18), sw(124), sw(45)))
    pygame.draw.ellipse(screen, c, (sx(-30), sy(-35), sw(60), sw(42)))
    pygame.draw.ellipse(screen, (180, 230, 255), (sx(-19), sy(-29), sw(38), sw(25)))
    pygame.draw.ellipse(screen, SILVER, (sx(-65), sy(-12), sw(130), sw(38)))
    pygame.draw.ellipse(screen, c, (sx(-65), sy(2), sw(130), sw(22)))

    for dx in [-42, -21, 0, 21, 42]:
        pygame.draw.circle(screen, YELLOW, (sx(dx), sy(13)), max(2, int(5 * s)))

    pygame.draw.ellipse(screen, WHITE, (sx(-55), sy(-4), sw(110), sw(9)), 2)

    if e["can_shoot"]:
        pygame.draw.circle(screen, RED, (x, sy(-43)), max(3, int(6 * s)))

    pygame.draw.rect(screen, (50, 50, 60), (sx(-42), sy(-52), sw(84), sw(9)))
    pygame.draw.rect(screen, GREEN, (
        sx(-42), sy(-52),
        max(0, int(sw(84) * e["hp"] / e["max"])), sw(9)
    ))


# БАШКЫ БОСС (ФАЗАЛАР МЕНЕН ӨЗГӨРҮҮЧҮ ЖАНА КҮЧӨӨЧҮ)
def create_boss():
    global boss, boss_hp, boss_max, boss_phase

    ship_idx = data["ship"]
    boss_hp = 70 + level * 18 + ship_idx * 55 + (ship_idx ** 2) * 14
    boss_max = boss_hp
    boss_phase = 1

    boss = {
        "x": W // 2,
        "y": 145,
        "dir": 1,
        "shoot": 0,
    }

    play_sound("boss")


def draw_boss():
    if boss is None:
        return

    x = int(boss["x"])
    y = int(boss["y"])
    enraged = boss_phase >= 2

    hull_dark = (110, 12, 35) if enraged else (80, 10, 50)
    hull_main = (255, 45, 55) if enraged else (220, 40, 80)
    dome_color = (255, 165, 50) if enraged else (255, 120, 150)
    trim_color = ORANGE if enraged else YELLOW

    pygame.draw.ellipse(screen, hull_dark, (x - 125, y - 25, 250, 95))
    pygame.draw.ellipse(screen, hull_main, (x - 115, y - 15, 230, 70))
    pygame.draw.ellipse(screen, dome_color, (x - 55, y - 75, 110, 100))
    pygame.draw.ellipse(screen, (255, 220, 150), (x - 35, y - 58, 70, 55))
    pygame.draw.ellipse(screen, trim_color, (x - 125, y + 5, 250, 35))

    if enraged:
        pygame.draw.circle(screen, YELLOW, (x, y - 5), 118, 3)

    pygame.draw.circle(screen, RED, (x - 32, y - 35), 13)
    pygame.draw.circle(screen, RED, (x + 32, y - 35), 13)

    pygame.draw.circle(screen, WHITE, (x - 32, y - 35), 5)
    pygame.draw.circle(screen, WHITE, (x + 32, y - 35), 5)

    for dx in [-90, -60, -30, 0, 30, 60, 90]:
        pygame.draw.circle(screen, trim_color, (x + dx, y + 25), 6)

    pygame.draw.rect(screen, (70, 20, 20), (20, 35, W - 40, 22))
    bar_col = ORANGE if enraged else RED
    pygame.draw.rect(screen, bar_col, (
        20, 35, max(0, int((W - 40) * boss_hp / boss_max)), 22
    ))

    label = "БАШКЫ БОСС (2-ФАЗА!)" if enraged else "БАШКЫ БОСС"
    center(label, W // 2, 18, ORANGE if enraged else RED, small)


# ЖАРЫЛУУ
def explosion(x, y, c=YELLOW, shake_amt=6):
    play_sound("boom")
    trigger_shake(shake_amt, 8)

    for _ in range(25):
        particles.append([
            x, y,
            random.uniform(-6, 6),
            random.uniform(-6, 6),
            30, c
        ])


def update_particles():
    for p in particles[:]:
        p[0] += p[2]
        p[1] += p[3]
        p[4] -= 1

        pygame.draw.circle(
            screen, p[5],
            (int(p[0]), int(p[1])),
            max(2, p[4] // 5)
        )

        if p[4] <= 0:
            particles.remove(p)


# ОК АТУУ
def fire():
    global fire_timer

    if fire_timer > 0:
        return

    ship_idx = data["ship"]
    if triple_timer > 0 or ship_idx >= 4:
        offsets = [-42, -21, 0, 21, 42]
    elif ship_idx == 3 or data["upgrade"] >= 4:
        offsets = [-28, 0, 28]
    elif ship_idx == 2 or data["upgrade"] >= 3:
        offsets = [-16, 16]
    else:
        offsets = [0]

    for dx in offsets:
        bullets.append([player_x + dx, player_y - 55])

    play_sound("shoot")
    fire_timer = max(2, 11 - ship_idx * 2 - (data["upgrade"] - 1))


# ДҮКӨН (7 СКИНГЕ ЫЛАЙЫКТАШТЫРЫЛГАН)
def get_shop_layout():
    top = int(H * 0.16)
    gap = int(H * 0.088)
    height = int(H * 0.076)
    return top, gap, height


def draw_shop():
    screen.fill((5, 8, 28))

    space_logo_text("КЕМЕЛЕР ДҮКӨНҮ", W // 2, H * 0.055, f=logo_font_md)
    styled_center("МОНЕТА: " + str(data["coins"]), W // 2, H * 0.115, GREEN, font)

    top, gap, height = get_shop_layout()

    for i in range(NUM_SHIPS):
        y = top + i * gap

        pygame.draw.rect(
            screen, (25, 35, 65),
            (12, y, W - 24, height), border_radius=16
        )

        cx = 58
        cy = y + height // 2

        pygame.draw.polygon(screen, ship_colors[i], [
            (cx, cy - 22), (cx - 20, cy + 18),
            (cx, cy + 8), (cx + 20, cy + 18)
        ])

        text(ship_names[i], 95, cy - 13, WHITE, small)

        if i in data["unlocked"]:
            label = "ТАНДАЛДЫ" if data["ship"] == i else "ТАНДОО"
            color = GREEN if data["ship"] == i else BLUE
        else:
            label = str(ship_prices[i]) + " М"
            color = YELLOW

        button(label, (W - 165, cy - 22, 150, 44), color, small)

    styled_center("КУРАЛ ДЕҢГЭЭЛИ: " + str(data["upgrade"]),
                  W // 2, H * 0.805, WHITE, small)

    button("КУРАЛДЫ КҮЧӨТҮҮ", (15, H * 0.835, W - 30, 56), PURPLE, small)
    button("АРТКА", (15, H * 0.915, W - 30, 52), RED, small)


def shop_touch(pos):
    global state

    _, y = pos
    top, gap, height = get_shop_layout()

    for i in range(NUM_SHIPS):
        yy = top + i * gap

        if yy <= y <= yy + height:
            if i in data["unlocked"]:
                data["ship"] = i

            elif data["coins"] >= ship_prices[i]:
                data["coins"] -= ship_prices[i]
                data["unlocked"].append(i)
                data["ship"] = i
                play_sound("coin")

            save()
            return

    if H * 0.835 <= y <= H * 0.905:
        price = data["upgrade"] * 150

        if data["coins"] >= price and data["upgrade"] < 5:
            data["coins"] -= price
            data["upgrade"] += 1
            save()
            play_sound("bonus")

    elif y >= H * 0.915:
        state = "menu"


# ПРОФИЛЬ ЭКРАНЫ
def draw_profile_card(rect, title, value, accent):
    r = pygame.Rect(rect)
    pygame.draw.rect(screen, (14, 24, 52), r, border_radius=18)
    pygame.draw.rect(screen, accent, r, 3, border_radius=18)
    pygame.draw.rect(screen, accent, (r.x, r.y, 10, r.height), border_top_left_radius=18, border_bottom_left_radius=18)
    styled_center(title, r.centerx, r.y + r.height * 0.23, SILVER, profile_med)
    space_logo_text(
        value,
        r.centerx,
        r.y + r.height * 0.68,
        f=profile_big,
        top_color=(70, 100, 145),
        mid_color=WHITE,
        bot_color=accent,
        streak_color=accent,
    )


def draw_profile():
    background()

    space_logo_text("ПРОФИЛ", W // 2, H * 0.068, f=logo_font_lg)

    top_box = pygame.Rect(int(W * 0.04), int(H * 0.125), int(W * 0.92), int(H * 0.215))
    c = ship_colors[data["ship"]]
    pygame.draw.rect(screen, (14, 24, 54), top_box, border_radius=22)
    pygame.draw.rect(screen, GOLD, top_box, 3, border_radius=22)

    cx = int(W * 0.82)
    cy = top_box.y + int(top_box.height * 0.42)
    pygame.draw.circle(screen, (24, 42, 84), (cx, cy), 44)
    pygame.draw.circle(screen, c, (cx, cy), 44, 3)
    pygame.draw.polygon(screen, c, [
        (cx, cy - 28),
        (cx - 21, cy + 19),
        (cx, cy + 9),
        (cx + 21, cy + 19),
    ])

    info_x = int(W * 0.43)
    space_logo_text(
        "ДЕҢГЭЭЛ: " + str(data["level"]),
        info_x,
        top_box.y + int(top_box.height * 0.24),
        f=logo_font_md,
        top_color=(45, 110, 95),
        mid_color=WHITE,
        bot_color=GREEN,
        streak_color=GREEN,
    )
    space_logo_text(
        ship_names[data["ship"]],
        info_x,
        top_box.y + int(top_box.height * 0.52),
        f=profile_med,
        top_color=(95, 110, 140),
        mid_color=WHITE,
        bot_color=GOLD,
        streak_color=GOLD,
    )

    bar_x = int(W * 0.08)
    bar_y = top_box.y + int(top_box.height * 0.77)
    bar_w = int(W * 0.84)
    bar_h = 20
    target_pts = max(1, data["level"] * 120)
    prog = min(1.0, score / target_pts) if state == "game" else 0.45
    pygame.draw.rect(screen, (22, 34, 62), (bar_x, bar_y, bar_w, bar_h), border_radius=10)
    if prog > 0:
        pygame.draw.rect(screen, CYAN, (bar_x, bar_y, max(14, int(bar_w * prog)), bar_h), border_radius=10)
    pygame.draw.rect(screen, GOLD, (bar_x, bar_y, bar_w, bar_h), 2, border_radius=10)

    gap_x = int(W * 0.025)
    card_w = int((W * 0.92 - gap_x) // 2)
    left_x = int(W * 0.04)
    right_x = left_x + card_w + gap_x

    row1_y = int(H * 0.355)
    row2_y = int(H * 0.485)
    card_h = int(H * 0.112)

    draw_profile_card((left_x, row1_y, card_w, card_h), "МОНЕТА", str(data["coins"]), YELLOW)
    draw_profile_card((right_x, row1_y, card_w, card_h), "КУРАЛ", str(data["upgrade"]) + "-Д", PURPLE)
    draw_profile_card((left_x, row2_y, card_w, card_h), "АЧЫЛГАН", str(len(data["unlocked"])) + "/" + str(NUM_SHIPS), CYAN)
    draw_profile_card((right_x, row2_y, card_w, card_h), "АБАЛ", "УЛЬТРА", GOLD)

    badge_panel = pygame.Rect(int(W * 0.04), int(H * 0.615), int(W * 0.92), int(H * 0.21))
    pygame.draw.rect(screen, (14, 24, 52), badge_panel, border_radius=20)
    pygame.draw.rect(screen, BLUE, badge_panel, 3, border_radius=20)
    styled_center("АЧЫЛГАН КЕМЕЛЕР", W // 2, badge_panel.y + 26, CYAN, profile_med)

    unlocked_list = sorted(data["unlocked"])
    cols = 2
    b_w = int((badge_panel.width - 36) // cols)
    b_h = 38
    start_by = badge_panel.y + 52
    for idx, s_id in enumerate(unlocked_list[:6]):
        r_idx = idx // cols
        c_idx = idx % cols
        bx = badge_panel.x + 12 + c_idx * (b_w + 12)
        by = start_by + r_idx * (b_h + 6)
        sc = ship_colors[s_id]
        pygame.draw.rect(screen, (25, 38, 74), (bx, by, b_w, b_h), border_radius=10)
        pygame.draw.rect(screen, sc, (bx, by, b_w, b_h), 2, border_radius=10)
        styled_center(ship_names[s_id], bx + b_w // 2, by + b_h // 2, sc, small)

    button("АРТКА", (W * 0.06, H * 0.865, W * 0.88, 76), RED, menu_font)


def profile_touch(pos):
    global state
    _, y = pos
    if y >= H * 0.85:
        state = "menu"


# БИРИНЧИ МЕНЮ
def draw_menu():
    background()

    space_logo_text("КОСМОС КҮРӨШҮ", W // 2, H * 0.115, f=logo_font_lg)
    styled_center("УЛЬТРА ВЕРСИЯ 2.0", W // 2, H * 0.205, YELLOW, profile_med)
    space_logo_text(
        "OMUR KG",
        W // 2,
        H * 0.285,
        f=logo_font_md,
        top_color=(85, 110, 150),
        mid_color=WHITE,
        bot_color=GOLD,
        streak_color=CYAN,
    )

    button("ПРОФИЛ",
           (W * 0.04, H * 0.375, W * 0.92, 96), AMBER, menu_font)

    button("ОЮНДУ БАШТОО",
           (W * 0.04, H * 0.505, W * 0.92, 102), COBALT, menu_font)

    button("КЕМЕЛЕР ДҮКӨНҮ",
           (W * 0.04, H * 0.635, W * 0.92, 102), CORAL, menu_font)

    styled_center("ДЕҢГЭЭЛ: " + str(data["level"]) + "  |  МОНЕТА: " + str(data["coins"]),
                  W // 2, H * 0.84, YELLOW, profile_med)


def menu_touch(pos):
    global state

    _, y = pos

    if H * 0.375 <= y <= H * 0.485:
        state = "profile"

    elif H * 0.505 <= y <= H * 0.615:
        reset_game()
        state = "game"

    elif H * 0.635 <= y <= H * 0.745:
        state = "shop"


# ОЮН БҮТТҮ ЭКРАНЫ (ЧОҢ ТАК ЖАЗУУЛАР + БАШКЫ МЕНЮГА ЧЫГУУ)
def get_over_buttons():
    retry_rect = pygame.Rect(int(W * 0.06), int(H * 0.615), int(W * 0.88), 96)
    menu_rect = pygame.Rect(int(W * 0.06), int(H * 0.745), int(W * 0.88), 96)
    return retry_rect, menu_rect


def draw_game_over():
    background()

    panel = pygame.Rect(int(W * 0.04), int(H * 0.14), int(W * 0.92), int(H * 0.74))
    pygame.draw.rect(screen, (12, 20, 46), panel, border_radius=26)
    pygame.draw.rect(screen, RED, panel, 3, border_radius=26)

    space_logo_text(
        "ОЮН БҮТТҮ",
        W // 2,
        H * 0.23,
        f=big,
        top_color=(140, 25, 35),
        mid_color=WHITE,
        bot_color=RED,
        streak_color=ORANGE,
    )

    stat_box = pygame.Rect(int(W * 0.08), int(H * 0.31), int(W * 0.84), int(H * 0.25))
    pygame.draw.rect(screen, (18, 30, 64), stat_box, border_radius=20)
    pygame.draw.rect(screen, CYAN, stat_box, 2, border_radius=20)

    space_logo_text(
        "УПАЙ: " + str(score),
        W // 2,
        H * 0.385,
        f=over_stat_font,
        top_color=(65, 110, 155),
        mid_color=WHITE,
        bot_color=CYAN,
        streak_color=CYAN,
    )

    space_logo_text(
        "МОНЕТА: " + str(data["coins"]),
        W // 2,
        H * 0.495,
        f=over_stat_font,
        top_color=(125, 95, 25),
        mid_color=WHITE,
        bot_color=YELLOW,
        streak_color=GOLD,
    )

    retry_rect, menu_rect = get_over_buttons()
    button("КАЙРА ОЙНОО", retry_rect, GREEN, menu_font)
    button("БАШКЫ МЕНЮ", menu_rect, COBALT, menu_font)

    styled_center("КАЙРА БАШТОО ЖЕ МЕНЮНУ ТАНДАҢЫЗ", W // 2, H * 0.915, SILVER, over_sub_font)


def over_touch(pos):
    global state
    retry_rect, menu_rect = get_over_buttons()
    if retry_rect.collidepoint(pos):
        reset_game()
        state = "game"
    elif menu_rect.collidepoint(pos):
        state = "menu"


def handle_game_touch(px, py):
    global state, sound_on, finger

    if W - 145 <= px <= W - 15 and 15 <= py <= 80:
        state = "shop"
    elif W - 280 <= px <= W - 155 and 15 <= py <= 80:
        sound_on = not sound_on
    else:
        finger = True
        set_target(px, py)


# НЕГИЗГИ ЦИКЛ
running = True
while running:
    clock.tick(60)

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                if state in ("profile", "shop", "over"):
                    state = "menu"
                else:
                    running = False

        elif event.type == pygame.MOUSEBUTTONDOWN:
            if state == "menu":
                menu_touch(event.pos)
            elif state == "profile":
                profile_touch(event.pos)
            elif state == "shop":
                shop_touch(event.pos)
            elif state == "game":
                handle_game_touch(*event.pos)
            elif state == "over":
                over_touch(event.pos)

        elif event.type == pygame.MOUSEBUTTONUP:
            finger = False

        elif event.type == pygame.MOUSEMOTION and finger and state == "game":
            set_target(*event.pos)

        elif event.type == pygame.FINGERDOWN:
            px, py = event.x * W, event.y * H
            if state == "menu":
                menu_touch((px, py))
            elif state == "profile":
                profile_touch((px, py))
            elif state == "shop":
                shop_touch((px, py))
            elif state == "game":
                handle_game_touch(px, py)
            elif state == "over":
                over_touch((px, py))

        elif event.type == pygame.FINGERMOTION and finger and state == "game":
            set_target(event.x * W, event.y * H)

        elif event.type == pygame.FINGERUP:
            finger = False

    if state == "menu":
        draw_menu()

    elif state == "profile":
        draw_profile()

    elif state == "shop":
        draw_shop()

    elif state == "game":
        background()

        if shake_timer > 0:
            shake_timer -= 1
            ox = random.randint(-shake_power, shake_power)
            oy = random.randint(-shake_power, shake_power)
            if shake_timer == 0:
                shake_power = 0
        else:
            ox, oy = 0, 0

        player_x += (target_x - player_x) * 0.22
        player_y += (target_y - player_y) * 0.22

        add_flame()
        draw_flames()

        if fire_timer > 0:
            fire_timer -= 1
        if shield_timer > 0:
            shield_timer -= 1
        if triple_timer > 0:
            triple_timer -= 1
        if glow_timer > 0:
            glow_timer -= 1
        if level_up_banner > 0:
            level_up_banner -= 1

        fire()

        ship_idx = data["ship"]

        if boss is None and boss_pause == 0 and len(enemies) < MAX_ENEMIES:
            enemy_timer += 1
            spawn_delay = max(24, 68 - level * 2 - ship_idx * 4)
            if enemy_timer >= spawn_delay:
                create_enemy()
                enemy_timer = 0

        if boss is None and boss_pause == 0 and level >= next_boss_level:
            create_boss()
            next_boss_level += BOSS_LEVEL_STEP

        bullet_color = ship_colors[ship_idx]
        dmg = data["upgrade"] + ship_idx // 2
        for b in bullets[:]:
            b[1] -= 16
            pygame.draw.rect(
                screen,
                bullet_color,
                (int(b[0]) - 4 + ox, int(b[1]) - 14 + oy, 8, 22),
                border_radius=4,
            )

            hit = False
            for e in enemies[:]:
                if abs(b[0] - e["x"]) < 62 * ENEMY_SCALE and abs(b[1] - e["y"]) < 35 * ENEMY_SCALE:
                    e["hp"] -= dmg
                    hit = True
                    if e["hp"] <= 0:
                        score += 30
                        explosion(e["x"], e["y"], YELLOW, 5)
                        if random.random() < 0.55:
                            coins.append([e["x"], e["y"]])
                        if random.random() < 0.16:
                            bonuses.append([e["x"], e["y"], random.choice(["shield", "life", "triple"])])
                        enemies.remove(e)
                    break

            if not hit and boss is not None:
                if abs(b[0] - boss["x"]) < 120 and abs(b[1] - boss["y"]) < 65:
                    boss_hp -= dmg
                    hit = True
                    particles.append([b[0], b[1], random.uniform(-4, 4), random.uniform(-4, 4), 15, YELLOW])
                    if boss_hp <= 0:
                        score += 180
                        data["coins"] += 15
                        save()
                        explosion(boss["x"], boss["y"], RED, 12)
                        boss = None
                        boss_phase = 1
                        boss_pause = 1

            if hit or b[1] < -30:
                bullets.remove(b)

        for e in enemies[:]:
            e["phase"] += 0.06 + ship_idx * 0.018
            e["x"] += math.sin(e["phase"]) * (2.4 + ship_idx * 0.65)
            e["y"] += e["speed"]

            if e["can_shoot"]:
                e["shoot_timer"] -= 1
                if e["shoot_timer"] <= 0:
                    bullet_spd = random.uniform(6.0, 8.8) + ship_idx * 0.75
                    enemy_bullets.append([e["x"], e["y"] + 25 * ENEMY_SCALE, bullet_spd, 0.0])
                    if ship_idx >= 5:
                        enemy_bullets.append([e["x"], e["y"] + 25 * ENEMY_SCALE, bullet_spd, -1.3])
                        enemy_bullets.append([e["x"], e["y"] + 25 * ENEMY_SCALE, bullet_spd, 1.3])
                    e["shoot_timer"] = random.randint(max(44, 82 - ship_idx * 4), max(85, 150 - ship_idx * 7))

            draw_enemy(e)

            if abs(e["x"] - player_x) < 75 * ENEMY_SCALE and abs(e["y"] - player_y) < 65 * ENEMY_SCALE:
                if shield_timer <= 0:
                    hp -= 1
                    shield_timer = 100
                    play_sound("hit")

                explosion(player_x, player_y, RED, 9)
                enemies.remove(e)
                continue

            # ДУШМАН ӨТҮП КЕТСЕ ЖАН АЗАЯТ
            if e["y"] > H + 120:
                if shield_timer <= 0:
                    hp -= 1
                    play_sound("hit")
                enemies.remove(e)

        # БОСС КЫЙМЫЛЫ ЖАНА ФАЗАЛАР БОЮНЧА ӨЗГӨРҮҮСҮ
        if boss is not None:
            if boss_hp <= boss_max * 0.5 and boss_phase == 1:
                boss_phase = 2
                play_sound("boss")
                trigger_shake(10, 12)

            phase_mult = 1.45 if boss_phase >= 2 else 1.0
            boss["x"] += boss["dir"] * (6.2 + ship_idx * 1.35) * phase_mult

            if boss["x"] > W - 130:
                boss["x"] = W - 130
                boss["dir"] *= -1
            elif boss["x"] < 130:
                boss["x"] = 130
                boss["dir"] *= -1

            boss["shoot"] += 1
            shoot_interval = max(10, int((34 - ship_idx * 2.5) / phase_mult))

            if boss["shoot"] >= shoot_interval:
                spd = (9.2 + ship_idx * 0.95) * phase_mult
                if boss_phase >= 2:
                    angles = [-3.6, -1.8, 0.0, 1.8, 3.6]
                else:
                    angles = [-1.8, 0.0, 1.8]

                for vx in angles:
                    enemy_bullets.append([
                        boss["x"],
                        boss["y"] + 50,
                        spd,
                        vx + ship_idx * 0.15 * (1 if vx >= 0 else -1),
                    ])

                boss["shoot"] = 0

            draw_boss()

        if boss_pause > 0:
            boss_pause += 1

            if boss_pause > 100:
                boss_pause = 0

        # ДУШМАНДЫН ОКТОРУ
        for b in enemy_bullets[:]:
            b[1] += b[2]
            b[0] += b[3]

            pygame.draw.circle(
                screen, RED, (int(b[0]) + ox, int(b[1]) + oy), 13
            )
            pygame.draw.circle(
                screen, YELLOW, (int(b[0]) + ox, int(b[1]) + oy), 5
            )

            if abs(b[0] - player_x) < 45 and abs(b[1] - player_y) < 55:
                if shield_timer <= 0:
                    hp -= 1
                    shield_timer = 100
                    play_sound("hit")
                    explosion(player_x, player_y, RED, 9)

                enemy_bullets.remove(b)
                continue

            if b[1] > H + 30 or b[0] < -30 or b[0] > W + 30:
                enemy_bullets.remove(b)

        # МОНЕТАЛАР
        for c in coins[:]:
            c[1] += 3

            pygame.draw.circle(
                screen, YELLOW, (int(c[0]) + ox, int(c[1]) + oy), 15
            )
            pygame.draw.circle(
                screen, WHITE, (int(c[0]) + ox, int(c[1]) + oy), 15, 3
            )

            if abs(c[0] - player_x) < 55 and abs(c[1] - player_y) < 65:
                data["coins"] += 1
                coins.remove(c)
                play_sound("coin")
                save()

            elif c[1] > H:
                coins.remove(c)

        # БОНУСТАР
        for b in bonuses[:]:
            b[1] += 3

            pygame.draw.circle(
                screen, PURPLE, (int(b[0]) + ox, int(b[1]) + oy), 23
            )

            symbol = {
                "shield": "К",
                "life": "+",
                "triple": "3",
            }[b[2]]

            center(symbol, b[0] + ox, b[1] + oy, WHITE, font)

            if abs(b[0] - player_x) < 55 and abs(b[1] - player_y) < 65:

                if b[2] == "shield":
                    shield_timer = 500
                    glow_timer = 500

                elif b[2] == "life":
                    hp = min(8, hp + 1)

                else:
                    triple_timer = 600

                play_sound("bonus")
                bonuses.remove(b)

            elif b[1] > H:
                bonuses.remove(b)

        # РАКЕТА
        draw_player()
        update_particles()

        # ДЕҢГЭЭЛ КӨТӨРҮЛҮШҮ
        if score >= level * 120 and boss is None:
            level += 1
            data["level"] = level
            level_up_banner = 90
            play_sound("bonus")
            save()

        # УПАЙ, ДЕҢГЭЭЛ, ЖАН, МОНЕТА
        def hud_text(msg, x, y, color):
            shadow = hud_font.render(str(msg), True, (0, 0, 0))
            screen.blit(shadow, (x + 3, y + 3))

            img = hud_font.render(str(msg), True, color)
            screen.blit(img, (x, y))

        hud_text("УПАЙ: " + str(score), 20, 15, YELLOW)
        hud_text("ДЕҢГЭЭЛ: " + str(level), 20, 65, BLUE)
        hud_text("ЖАН: " + str(hp), 20, 115, GREEN)
        hud_text("МОНЕТА: " + str(data["coins"]), 20, 165, YELLOW)

        button("ҮН" if sound_on else "ҮНС", (W - 280, 15, 125, 65), GREEN if sound_on else SILVER, small)
        button("ДҮКӨН", (W - 145, 15, 130, 65), PURPLE, small)

        if level_up_banner > 0:
            styled_center("ДЕҢГЭЭЛ КӨТӨРҮЛДҮ! " + str(level), W // 2, 210, GREEN, font)

        shield_y = 260 if level_up_banner > 0 else 210
        if shield_timer > 0:
            center("КАЛКАН!", W // 2, shield_y, BLUE, font)

        triple_y = shield_y + 42 if shield_timer > 0 else shield_y
        if triple_timer > 0:
            center("ҮЧ ОК!", W // 2, triple_y, PURPLE, font)

        if hp <= 0:
            finger = False
            state = "over"

    # ОЮН БҮТТҮ
    elif state == "over":
        draw_game_over()

    pygame.display.flip()

save()
pygame.quit()