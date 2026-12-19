"""Pixel Cut: a knife slices one blurry pixel into thousands until an original illustration is revealed."""
import math, random
import numpy as np
from PIL import Image, ImageDraw
import common as C

W, H, FPS = C.W, C.H, C.FPS
S = 880                      # image square size
X0, Y0 = (W - S) // 2, 430   # image position
T_START, CUT_DT = 0.35, 0.95
N_CUTS = 14                  # 1x1 -> 128x128 (16,384 pixels)
T_REVEAL = T_START + N_CUTS * CUT_DT + 0.3
DUR = T_REVEAL + 3.4

# ---------------------------------------------------------------- original artwork (flat style, drawn in code)
def _sky(d, top, bottom, n=512):
    for y in range(n):
        k = y / n
        d.line([(0, y), (n, y)], fill=tuple(int(top[i] + (bottom[i] - top[i]) * k) for i in range(3)))

def cat_beach(d, r):
    _sky(d, (255, 160, 90), (255, 210, 150)); d.ellipse([350, 60, 450, 160], fill=(255, 235, 90))
    d.rectangle([0, 330, 512, 400], fill=(40, 130, 210)); d.polygon([(0, 400), (512, 360), (512, 512), (0, 512)], fill=(245, 215, 150))
    d.polygon([(150, 170), (175, 90), (215, 160)], fill=(255, 140, 30)); d.polygon([(300, 160), (340, 90), (362, 170)], fill=(255, 140, 30))
    d.ellipse([140, 130, 372, 360], fill=(255, 145, 35)); d.ellipse([200, 250, 312, 350], fill=(255, 235, 210))
    d.rounded_rectangle([170, 200, 245, 240], 12, fill=(20, 20, 30)); d.rounded_rectangle([265, 200, 340, 240], 12, fill=(20, 20, 30)); d.line([(245, 215), (265, 215)], fill=(20, 20, 30), width=6)
    d.polygon([(246, 268), (266, 268), (256, 280)], fill=(255, 120, 150)); d.arc([226, 270, 256, 300], 0, 180, fill=(60, 40, 30), width=4); d.arc([256, 270, 286, 300], 0, 180, fill=(60, 40, 30), width=4)

def dog_party(d, r):
    _sky(d, (120, 200, 255), (200, 235, 255))
    for i in range(40): x, y = r.randint(0, 512), r.randint(0, 300); d.rectangle([x, y, x + 10, y + 18], fill=r.choice([(255, 80, 120), (255, 210, 40), (80, 200, 120), (120, 120, 255)]))
    d.ellipse([120, 160, 392, 440], fill=(200, 140, 80)); d.ellipse([90, 200, 170, 360], fill=(150, 95, 50)); d.ellipse([342, 200, 422, 360], fill=(150, 95, 50))
    d.ellipse([190, 250, 230, 290], fill=(30, 30, 30)); d.ellipse([282, 250, 322, 290], fill=(30, 30, 30)); d.ellipse([226, 320, 286, 360], fill=(40, 30, 30))
    d.rounded_rectangle([236, 360, 276, 420], 14, fill=(255, 110, 130)); d.polygon([(256, 40), (200, 175), (312, 175)], fill=(160, 90, 230)); d.ellipse([242, 26, 270, 54], fill=(255, 220, 60))

def pizza(d, r):
    _sky(d, (255, 230, 200), (255, 200, 160))
    d.polygon([(256, 470), (80, 110), (432, 110)], fill=(255, 205, 90)); d.rounded_rectangle([60, 70, 452, 130], 30, fill=(200, 120, 50))
    for x, y in [(200, 180), (300, 190), (250, 280), (230, 380), (290, 330)]: d.ellipse([x - 28, y - 28, x + 28, y + 28], fill=(200, 50, 50))
    d.ellipse([170, 210, 200, 240], fill=(255, 255, 255)); d.ellipse([290, 230, 320, 260], fill=(255, 255, 255))
    d.ellipse([182, 220, 196, 234], fill=(20, 20, 20)); d.ellipse([302, 240, 316, 254], fill=(20, 20, 20)); d.arc([210, 250, 290, 310], 10, 170, fill=(90, 40, 20), width=6)

def rocket(d, r):
    _sky(d, (10, 10, 40), (40, 20, 90))
    for i in range(80): x, y = r.randint(0, 512), r.randint(0, 512); d.ellipse([x, y, x + 3, y + 3], fill=(255, 255, 255))
    d.ellipse([360, 330, 500, 470], fill=(230, 120, 80)); d.ellipse([390, 360, 430, 400], fill=(200, 90, 60))
    d.polygon([(256, 60), (206, 200), (306, 200)], fill=(255, 70, 80)); d.rectangle([206, 200, 306, 360], fill=(235, 235, 245))
    d.ellipse([228, 230, 284, 286], fill=(80, 180, 255)); d.polygon([(206, 300), (160, 380), (206, 360)], fill=(255, 70, 80)); d.polygon([(306, 300), (352, 380), (306, 360)], fill=(255, 70, 80))
    d.polygon([(220, 360), (292, 360), (256, 470)], fill=(255, 190, 40)); d.polygon([(236, 360), (276, 360), (256, 420)], fill=(255, 90, 30))

def frog(d, r):
    _sky(d, (150, 220, 255), (60, 160, 200)); d.ellipse([40, 330, 472, 470], fill=(60, 170, 90)); d.pieslice([40, 330, 472, 470], 280, 300, fill=(60, 160, 200))
    d.ellipse([140, 200, 372, 400], fill=(110, 210, 90)); d.ellipse([150, 150, 240, 240], fill=(110, 210, 90)); d.ellipse([272, 150, 362, 240], fill=(110, 210, 90))
    d.ellipse([170, 170, 220, 220], fill=(255, 255, 255)); d.ellipse([292, 170, 342, 220], fill=(255, 255, 255)); d.ellipse([186, 182, 210, 206], fill=(20, 20, 20)); d.ellipse([308, 182, 332, 206], fill=(20, 20, 20))
    d.arc([190, 260, 322, 340], 10, 170, fill=(30, 90, 30), width=7); d.polygon([(220, 150), (256, 90), (292, 150)], fill=(255, 210, 40))

def coffee(d, r):
    _sky(d, (250, 235, 215), (230, 200, 170)); d.ellipse([90, 400, 422, 470], fill=(200, 170, 140))
    d.rounded_rectangle([140, 200, 360, 430], 40, fill=(255, 255, 255)); d.ellipse([330, 250, 420, 350], outline=(255, 255, 255), width=24); d.ellipse([150, 190, 350, 240], fill=(110, 60, 30))
    for x in (200, 256, 312): d.arc([x - 20, 90, x + 20, 190], 90, 270, fill=(200, 200, 200), width=6)
    d.line([(195, 300), (225, 300)], fill=(30, 30, 30), width=8); d.line([(275, 300), (305, 300)], fill=(30, 30, 30), width=8); d.arc([220, 330, 280, 370], 200, 340, fill=(30, 30, 30), width=6)

def ghost(d, r):
    _sky(d, (30, 20, 60), (80, 40, 110)); d.ellipse([360, 50, 460, 150], fill=(255, 250, 210))
    d.pieslice([150, 120, 362, 330], 180, 360, fill=(250, 250, 255)); d.rectangle([150, 225, 362, 400], fill=(250, 250, 255))
    for i in range(4): d.ellipse([150 + i * 53, 375, 203 + i * 53, 425], fill=(250, 250, 255))
    d.ellipse([205, 220, 235, 260], fill=(20, 20, 40)); d.ellipse([277, 220, 307, 260], fill=(20, 20, 40)); d.ellipse([240, 280, 272, 320], fill=(20, 20, 40))
    d.ellipse([175, 265, 205, 285], fill=(255, 170, 200)); d.ellipse([307, 265, 337, 285], fill=(255, 170, 200))

def snowman(d, r):
    _sky(d, (140, 190, 255), (220, 235, 255)); d.rectangle([0, 400, 512, 512], fill=(250, 250, 255))
    for i in range(50): x, y = r.randint(0, 512), r.randint(0, 400); d.ellipse([x, y, x + 6, y + 6], fill=(255, 255, 255))
    d.ellipse([156, 290, 356, 480], fill=(255, 255, 255)); d.ellipse([186, 150, 326, 290], fill=(255, 255, 255))
    d.rectangle([200, 70, 312, 150], fill=(30, 30, 40)); d.rectangle([180, 140, 332, 160], fill=(30, 30, 40))
    d.ellipse([220, 195, 240, 215], fill=(20, 20, 20)); d.ellipse([272, 195, 292, 215], fill=(20, 20, 20)); d.polygon([(256, 220), (256, 240), (320, 232)], fill=(255, 140, 30))
    d.rectangle([186, 275, 326, 300], fill=(220, 40, 60))

def whale(d, r):
    _sky(d, (90, 180, 240), (20, 80, 160))
    for i in range(12): x, y = r.randint(0, 512), r.randint(250, 512); d.ellipse([x, y, x + 14, y + 14], outline=(200, 230, 255), width=3)
    d.ellipse([90, 200, 400, 400], fill=(60, 110, 200)); d.polygon([(390, 300), (480, 230), (470, 330)], fill=(60, 110, 200)); d.chord([110, 290, 380, 400], 0, 180, fill=(220, 235, 255))
    d.ellipse([170, 260, 195, 285], fill=(20, 20, 40)); d.arc([150, 290, 230, 330], 20, 160, fill=(20, 20, 40), width=5)
    for x in (230, 256, 282): d.line([(256, 200), (x, 130)], fill=(200, 230, 255), width=8)

def cactus(d, r):
    _sky(d, (255, 190, 120), (255, 120, 90)); d.ellipse([60, 80, 180, 200], fill=(255, 235, 120)); d.rectangle([0, 420, 512, 512], fill=(230, 180, 110))
    d.rounded_rectangle([206, 150, 306, 440], 50, fill=(70, 170, 90)); d.rounded_rectangle([130, 230, 190, 330], 30, fill=(70, 170, 90)); d.rectangle([180, 290, 210, 320], fill=(70, 170, 90))
    d.rounded_rectangle([322, 200, 382, 300], 30, fill=(70, 170, 90)); d.rectangle([300, 260, 330, 290], fill=(70, 170, 90))
    d.rounded_rectangle([210, 220, 252, 250], 10, fill=(20, 20, 30)); d.rounded_rectangle([260, 220, 302, 250], 10, fill=(20, 20, 30)); d.arc([226, 260, 286, 300], 20, 160, fill=(20, 60, 20), width=6)
    d.ellipse([240, 130, 272, 162], fill=(255, 100, 160))


# 13.12.: 6 new original motifs (space, food, animal, building, dessert, sky)
def saturn(d, r):
    _sky(d, (8, 6, 30), (30, 16, 70))
    for i in range(90): x, y = r.randint(0, 512), r.randint(0, 512); d.ellipse([x, y, x + 3, y + 3], fill=(255, 255, 255))
    d.ellipse([40, 215, 472, 315], outline=(230, 200, 140), width=18)
    d.ellipse([150, 150, 362, 362], fill=(240, 190, 110)); d.chord([150, 150, 362, 362], 200, 340, fill=(220, 160, 90)); d.rectangle([160, 245, 352, 262], fill=(250, 215, 150))
    d.arc([40, 215, 472, 315], 0, 180, fill=(230, 200, 140), width=18)
    d.ellipse([205, 250, 225, 270], fill=(30, 20, 20)); d.ellipse([287, 250, 307, 270], fill=(30, 20, 20)); d.arc([226, 270, 286, 310], 20, 160, fill=(120, 60, 30), width=6)

def donut(d, r):
    _sky(d, (255, 200, 230), (255, 160, 200)); d.ellipse([80, 380, 432, 470], fill=(230, 140, 180))
    d.ellipse([96, 106, 416, 426], fill=(225, 160, 90)); d.ellipse([110, 110, 402, 390], fill=(250, 110, 170)); d.ellipse([206, 206, 306, 306], fill=(255, 180, 215))
    for i in range(36):
        a = r.uniform(0, 6.283); rr = r.uniform(80, 130); x, y = 256 + rr * np.cos(a), 250 + rr * np.sin(a)
        d.line([(x, y), (x + 12, y + 6)], fill=r.choice([(255, 255, 255), (90, 200, 255), (255, 230, 60), (120, 230, 120)]), width=6)
    d.ellipse([170, 170, 194, 194], fill=(30, 20, 30)); d.ellipse([318, 170, 342, 194], fill=(30, 20, 30))

def penguin(d, r):
    _sky(d, (170, 220, 255), (225, 240, 255)); d.rectangle([0, 410, 512, 512], fill=(245, 250, 255)); d.polygon([(0, 410), (120, 330), (230, 410)], fill=(215, 230, 250))
    d.ellipse([146, 110, 366, 450], fill=(30, 35, 50)); d.ellipse([186, 190, 326, 440], fill=(250, 250, 250))
    d.ellipse([196, 160, 236, 200], fill=(255, 255, 255)); d.ellipse([276, 160, 316, 200], fill=(255, 255, 255)); d.ellipse([210, 172, 228, 190], fill=(20, 20, 20)); d.ellipse([290, 172, 308, 190], fill=(20, 20, 20))
    d.polygon([(236, 205), (276, 205), (256, 235)], fill=(255, 160, 40)); d.ellipse([186, 430, 246, 460], fill=(255, 160, 40)); d.ellipse([266, 430, 326, 460], fill=(255, 160, 40))
    d.rectangle([150, 250, 362, 275], fill=(230, 50, 70))

def lighthouse(d, r):
    _sky(d, (20, 40, 90), (240, 140, 110)); d.rectangle([0, 400, 512, 512], fill=(40, 90, 160))
    d.polygon([(256, 100), (60, 40), (60, 70)], fill=(255, 240, 160)); d.polygon([(256, 100), (452, 40), (452, 70)], fill=(255, 240, 160))
    d.polygon([(206, 430), (226, 140), (286, 140), (306, 430)], fill=(250, 250, 250))
    for y in (190, 290, 380): d.polygon([(226 - (y - 140) * 0.07, y), (286 + (y - 140) * 0.07, y), (290 + (y - 110) * 0.07, y + 40), (222 - (y - 110) * 0.07, y + 40)], fill=(220, 50, 60))
    d.rectangle([216, 80, 296, 140], fill=(255, 230, 120)); d.polygon([(206, 80), (256, 30), (306, 80)], fill=(200, 40, 50)); d.ellipse([140, 420, 372, 500], fill=(90, 80, 70))

def ice_cream(d, r):
    _sky(d, (190, 240, 230), (120, 210, 200))
    d.polygon([(186, 280), (326, 280), (256, 490)], fill=(225, 170, 90))
    for y in (320, 365, 410, 450): hw = 70 * (490 - y) / 210; d.line([(256 - hw, y), (256 + hw, y)], fill=(200, 140, 70), width=4)
    d.ellipse([166, 180, 346, 320], fill=(255, 180, 200)); d.ellipse([186, 90, 326, 220], fill=(255, 245, 220)); d.ellipse([226, 50, 266, 90], fill=(220, 30, 60))
    d.ellipse([220, 140, 238, 158], fill=(40, 30, 30)); d.ellipse([274, 140, 292, 158], fill=(40, 30, 30)); d.arc([230, 160, 282, 196], 20, 160, fill=(120, 60, 40), width=5)

def balloon(d, r):
    _sky(d, (120, 190, 255), (255, 220, 170))
    for i in range(5): x, y = r.randint(0, 420), r.randint(300, 440); d.ellipse([x, y, x + 110, y + 40], fill=(255, 255, 255))
    for k, col in enumerate([(255, 80, 80), (255, 200, 60), (80, 180, 255), (255, 200, 60), (255, 80, 80)]):
        d.chord([116 + k * 0, 50, 396, 330], 0, 360, fill=None)
        d.pieslice([116, 50, 396, 330], 180 + k * 36, 216 + k * 36, fill=col)
    d.chord([116, 50, 396, 330], 0, 180, fill=(255, 140, 60)); d.polygon([(150, 250), (362, 250), (290, 340), (222, 340)], fill=(255, 140, 60))
    d.line([(226, 340), (236, 400)], fill=(90, 60, 40), width=4); d.line([(286, 340), (276, 400)], fill=(90, 60, 40), width=4); d.rectangle([226, 400, 286, 450], fill=(150, 100, 60))

SCENES = [
    ("cat_beach", cat_beach, ["Me after ONE day of vacation", "Monday me pretending it's still the weekend", "My plan for this weekend"]),
    ("dog_party", dog_party, ["Me when someone says 'one more episode'", "When the food finally arrives", "Me at 18:00 on a Friday"]),
    ("pizza", pizza, ["Me looking at you eating pizza without me", "My diet seeing me on Friday", "When you hear 'pizza' from another room"]),
    ("rocket", rocket, ["Me leaving the group chat", "My motivation every Monday morning", "Me running from my responsibilities"]),
    ("frog", frog, ["Me after finishing my to-do list (1 thing)", "The king of the pond, apparently", "Me pretending I understood the meeting"]),
    ("coffee", coffee, ["Me before my first coffee", "Coffee looking at me at 7 AM", "My last braincell during exams"]),
    ("ghost", ghost, ["Me when someone asks who ate the last cookie", "Me after saying 'I'm 5 minutes away'", "Me ignoring my alarm"]),
    ("snowman", snowman, ["Me waiting for summer like…", "Me after 5 minutes outside in winter", "Christmas mode: activated"]),
    ("whale", whale, ["Me after eating at grandma's", "Me taking a deep breath before Monday", "Me in the pool on vacation"]),
    ("cactus", cactus, ["Me pretending everything is fine", "Me when someone says 'we need to talk'", "Too cool for this heat"]),
    ("saturn", saturn, ["Me showing off my one accessory", "When you finally put a ring on it", "Me orbiting the fridge at night"]),
    ("donut", donut, ["My diet starts tomorrow (again)", "Me when someone brings snacks to work", "The hole is where my willpower was"]),
    ("penguin", penguin, ["Me dressed up for the office party", "Me walking on ice like a pro", "Waiting for the bus in December"]),
    ("lighthouse", lighthouse, ["Me spotting the snacks from across the room", "Mom watching me leave at night", "Me at 3 AM, wide awake"]),
    ("ice_cream", ice_cream, ["Me in July", "When you say 'just one scoop'", "My mood when the sun comes out"]),
    ("balloon", balloon, ["Me rising above the drama", "My hopes before reading the comments", "Me after one compliment"]),
]
CATEGORY = {"cat_beach": "an animal", "dog_party": "an animal", "frog": "an animal", "whale": "an animal", "pizza": "food", "coffee": "a drink",
            "rocket": "something in space", "snowman": "something wintery", "ghost": "something spooky", "cactus": "a plant",
            "saturn": "a planet", "donut": "a sweet treat", "penguin": "an animal", "lighthouse": "a building", "ice_cream": "a dessert", "balloon": "something that flies"}
ORDER = ["saturn", "cat_beach", "donut", "lighthouse", "frog", "ice_cream", "rocket", "penguin", "pizza", "balloon", "coffee", "snowman", "whale", "cactus", "dog_party", "ghost"]
SCENES = sorted(SCENES, key=lambda sc: ORDER.index(sc[0]))
# 19.12.: 16 weitere Motive -> 32; Reihenfolge: 8 alte, 16 neue, 8 alte
from pixelcut_scenes2 import SCENES2
CATEGORY.update({x[0]: x[3] for x in SCENES2})
SCENES = SCENES[:8] + [x[:3] for x in SCENES2] + SCENES[8:]
NOUN = {"something in space": "Space Picture", "something wintery": "Winter Picture", "something spooky": "Spooky Picture", "something that flies": "Flying Object",
        "something from the forest": "Forest Picture"}  # für Titel wie "Guess The <Noun>"
THEMES = [((26, 18, 48), (36, 24, 70), (255, 205, 60)), ((10, 24, 40), (16, 46, 70), (120, 220, 255)), ((32, 12, 24), (60, 20, 40), (255, 140, 170)),
          ((14, 28, 18), (22, 52, 32), (170, 255, 120)), ((30, 22, 10), (58, 40, 16), (255, 190, 90))]


def tile_pattern(tw, th):
    """per-tile shading: darker edges + small highlight (like glossy candy pixels)."""
    yy, xx = np.mgrid[0:th, 0:tw].astype(np.float32)
    ex = np.minimum(xx, tw - 1 - xx) / max(1, tw * 0.5); ey = np.minimum(yy, th - 1 - yy) / max(1, th * 0.5)
    shade = 0.78 + 0.22 * np.clip(np.minimum(ex, ey) * 3, 0, 1)
    if tw >= 10:
        cx, cy, rr = tw * 0.3, th * 0.28, max(1.5, min(tw, th) * 0.12)
        shade = shade + 0.45 * np.clip(1 - np.hypot(xx - cx, yy - cy) / rr, 0, 1)
    if tw >= 4:
        shade[(xx == 0) | (yy == 0)] *= 0.7
    return shade[..., None]


class Video:
    def __init__(self, n):
        self.n = n; rng = random.Random(4000 + n)
        name, fn, jokes = SCENES[n % len(SCENES)]
        self.name, self.joke = name, jokes[(n // len(SCENES)) % len(jokes)]
        art = Image.new("RGB", (512, 512)); fn(ImageDraw.Draw(art), random.Random(n)); self.art = art.resize((S, S), Image.LANCZOS)
        self.theme = THEMES[n % len(THEMES)]
        bg = Image.new("RGB", (W, H)); d = ImageDraw.Draw(bg)
        for y in range(H):
            k = y / H; d.line([(0, y), (W, y)], fill=tuple(int(self.theme[0][i] + (self.theme[1][i] - self.theme[0][i]) * k) for i in range(3)))
        self.bg = bg.convert("RGBA")
        # cut order: alternate axis, random start axis
        first = rng.choice(["v", "h"]); self.axes = [first if i % 2 == 0 else ("h" if first == "v" else "v") for i in range(N_CUTS)]
        self.levels = [(1, 1)]
        nx = ny = 1
        for a in self.axes:
            if a == "v": nx *= 2
            else: ny *= 2
            self.levels.append((nx, ny))
        self.cache = {}
        self.sfx = [(T_START + i * CUT_DT + 0.36, 220 + 40 * (i % 6), 0.7) for i in range(N_CUTS)] + [(T_REVEAL, 784, 1.0), (T_REVEAL + .12, 1046, .9)]

    def level_img(self, k):
        if k in self.cache: return self.cache[k]
        nx, ny = self.levels[k]
        small = self.art.resize((nx, ny), Image.BOX)
        big = np.asarray(small.resize((S, S), Image.NEAREST)).astype(np.float32)
        tw, th = S / nx, S / ny
        pat = tile_pattern(max(1, int(round(tw))), max(1, int(round(th))))
        reps = (int(math.ceil(S / pat.shape[0])) + 1, int(math.ceil(S / pat.shape[1])) + 1, 1)
        tiled = np.tile(pat, reps)[:S, :S]
        img = Image.fromarray(np.clip(big * tiled, 0, 255).astype(np.uint8))
        self.cache[k] = img
        return img

    def knife(self, f, axis, p):
        """knife sweeps across the image; p in 0..1"""
        d = ImageDraw.Draw(f)
        if axis == "h":  # horizontal blade moving down
            y = Y0 - 60 + p * (S + 120)
            d.polygon([(X0 - 40, y), (X0 + S + 10, y), (X0 + S - 20, y + 44), (X0 - 10, y + 44)], fill=(210, 214, 224))
            d.line([(X0 - 40, y), (X0 + S + 10, y)], fill=(250, 250, 255), width=4)
            d.rectangle([X0 + S + 10, y + 4, X0 + S + 120, y + 40], fill=(90, 55, 30))
        else:  # vertical blade moving right
            x = X0 - 60 + p * (S + 120)
            d.polygon([(x, Y0 - 40), (x, Y0 + S + 10), (x + 44, Y0 + S - 20), (x + 44, Y0 - 10)], fill=(210, 214, 224))
            d.line([(x, Y0 - 40), (x, Y0 + S + 10)], fill=(250, 250, 255), width=4)
            d.rectangle([x + 4, Y0 + S + 10, x + 40, Y0 + S + 120], fill=(90, 55, 30))

    def frame(self, t):
        f = self.bg.copy()
        if t < T_REVEAL:
            k = 0 if t < T_START else min(N_CUTS, int((t - T_START) / CUT_DT) + (1 if (t - T_START) % CUT_DT > 0.36 else 0))
            k = max(0, min(N_CUTS, k))
            f.paste(self.level_img(k), (X0, Y0))
            C.paste(f, C.text_sprite("GUESS THE PICTURE!", C.F_BLACK, 84, self.theme[2], 3), W // 2, 230, center=True)
            C.paste(f, C.text_sprite(f"Hint: {CATEGORY[self.name]}", C.F_BOLD, 50, (255, 255, 255), 2), W // 2, 330, center=True)
            if 6 <= k <= 8:
                C.paste(f, C.text_sprite("Guess now!", C.F_BLACK, 70, (255, 255, 255), 4), W // 2, Y0 + S // 2, alpha=0.9, scale=1 + 0.06 * math.sin(t * 9), center=True)
            # knife animation during each cut
            if T_START <= t < T_START + N_CUTS * CUT_DT:
                i = int((t - T_START) / CUT_DT); ph = ((t - T_START) % CUT_DT) / 0.5
                if ph <= 1: self.knife(f, self.axes[i], C.ease_io(ph))
            nx, ny = self.levels[k]
            C.paste(f, C.text_sprite((f"CUT {k}  →  {nx * ny:,} PIECES" if k else "1 BLURRY PIXEL").replace(",", "'"), C.F_BLACK, 56, (255, 255, 255)), W // 2, Y0 + S + 70, center=True)
        else:
            a = C.ease_out((t - T_REVEAL) / 0.4)
            f.paste(self.art, (X0, Y0))
            if a < 1:  # white flash
                fl = Image.new("RGBA", (S, S), (255, 255, 255, int(200 * (1 - a)))); f.alpha_composite(fl, (X0, Y0))
            C.paste(f, C.text_sprite("FINAL IMAGE!", C.F_BLACK, 96, (90, 230, 120), 4), W // 2, 250, alpha=a, scale=.8 + .2 * a, center=True)
            C.paste(f, C.text_sprite(f"Did you guess it before cut {N_CUTS}?", C.F_BOLD, 52, (255, 255, 255)), W // 2, Y0 + S + 70, center=True)
            if t > T_REVEAL + 0.6:
                b = C.ease_out((t - T_REVEAL - 0.6) / 0.4)
                C.rrect(f, (110, Y0 + S + 130, W - 110, Y0 + S + 290), 30, fill=(255, 255, 255, int(255 * b)))
                C.paste(f, C.block_sprite(self.joke, C.F_BLACK, 800, 56, 40, (20, 20, 30), 2), W // 2, Y0 + S + 210, alpha=b, center=True)
        C.paste(f, C.text_sprite("Pixel Cut", C.F_BOLD, 34, (200, 200, 220)), W // 2, H - 150, alpha=0.7, center=True)
        return f


def make(ep, out, preview=None):
    v = Video(ep["n"])
    C.render(v.frame, DUR, out, ["playful", "tension", "nature"][ep["n"] % 3], ep["n"], preview, sfx=None if preview else v.sfx)
    # 13.12. (Fable): only concrete titles with a number or a hint (vague titles had 0-view starts)
    cat = CATEGORY[v.name].title(); noun = NOUN.get(CATEGORY[v.name], cat.split(" ", 1)[-1])
    T = ["Can You Guess It After 8 Cuts? 🔪", f"Hint: It's {cat} – Guess It 🔪", "Guess The Picture Before The Last Cut 🔪", "Can You Guess It Before Cut 10? 🔪",
         f"It's {cat}… But Which One? 🔪", "Bet You Can't Guess It By Cut 6 🔪", f"Hint: {cat} – How Many Cuts Do You Need? 🔪", "14 Cuts, 1 Picture – Guess It By Cut 7 🔪",
         f"Guess The {noun} Before Cut 9 🔪", "Can You Name It Before Cut 5? 🔪", f"Blurry {noun} – Guess It In 10 Cuts 🔪",
         "1 Pixel Becomes A Picture – Guess It By Cut 8 🔪", f"{cat}: Can You Guess It Before Cut 11? 🔪", "Name It Before Cut 6 – Comment Your Guess 🔪",
         "What Is The Knife Hiding? 🔪", "Each Cut Shows More – When Do You Know? 👀", "How Early Can You Guess This Picture? 🔪", f"Looks Like Nothing… But It's {cat} 🔪",
         "First Guess Only – What Is It? 🤔", "Guess It Before The Pixels Get Small 🔪", "Which Cut Gives It Away? 👀", f"{cat} Hidden In Pixels – Can You See It? 🔍",
         "Keep Cutting Until You See It 🔪", "Blocks First, Picture Later – Guess It 🧩", "Did You Know It Before The End? 🔪", f"Mystery {noun} – What Is It? 🔍",
         "Big Pixels, Small Clue – Guess It 🔍", "Slice By Slice: What Is This? 🔪", "Can You Solve It With Half The Cuts? 🤔", f"One Clue: {cat}. Name It! 🔪",
         "Say Your Guess Out Loud Before Cut 8 🔪", "The Colors Are The Clue – What Is It? 🎨", "Stop When You Know It 🔪", f"Spot The {noun} In The Blur 👀",
         "Would You Guess It Before Your Friends? 🔪", "From 1 Block To A Full Picture – Guess It 🧩", "What Do You See After 5 Cuts? 👀", f"Your Only Hint Is {cat} 🤔",
         "The Knife Knows – Do You? 🔪", "Guess First, Watch Later 👀", "Too Blurry? Give It 3 More Cuts 🔪", f"Pixel Puzzle: Which {noun} Is It? 🧩",
         "What Is Behind The Big Pixels? 🔍", "Can You Read This Picture Early? 👀", "Cut By Cut It Gets Clearer – Guess Now 🔪", "Comment The Cut Where You Knew It 🔪",
         "Only Colors At First – Can You Tell? 🎨", "A Sharp Knife And A Blurry Picture – Guess It 🔪", "Your Best Guess At Cut 4? 🤔", "How Sharp Are Your Eyes? Guess The Picture 👀",
         "It Was There All Along – Did You See It? 👀", "Pause At Cut 6 And Guess 🔪", "What Will The Last Cut Show? 🔪", "Guess The Hidden Picture In Time ⏱️"]
    title = T[(ep["n"] + ep.get("tshift", 0)) % len(T)] + " #shorts"
    desc = ("A knife slices one blurry pixel again and again – can you guess the picture before the last cut? Comment after which cut you knew it! 👇\n\n"
            "Original artwork made by Pixel Cut.\n\n#shorts #satisfying #pixelart #guessthepicture #waitforit")
    return {"title": title[:100], "description": desc, "tags": ["satisfying", "pixel art", "guess the picture", "wait for it", "final image", "oddly satisfying"], "kids": "no"}
