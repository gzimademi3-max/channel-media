"""19.12.2026: 16 weitere eigene Motive für Pixel Cut (bei 4 Shorts/Tag wiederholt sich ein Motiv frühestens nach 8 Tagen)."""
import math
INK = (25, 22, 32)
def _sky(d, top, bottom, n=512):
    for y in range(n):
        k = y / n; d.line([(0, y), (n, y)], fill=tuple(int(top[i] + (bottom[i] - top[i]) * k) for i in range(3)))
def _c(d, x, y, r, col): d.ellipse([x - r, y - r, x + r, y + r], fill=col)
def _eyes(d, x1, x2, y, r=13):
    for x in (x1, x2): _c(d, x, y, r, INK); _c(d, x + r * .3, y - r * .35, r * .35, (255, 255, 255))
def _smile(d, x, y, w=30, col=INK): d.arc([x - w, y - w * .7, x + w, y + w * .7], 20, 160, fill=col, width=6)

def sunflower(d, r):
    _sky(d, (130, 205, 255), (215, 240, 255)); d.rectangle([0, 440, 512, 512], fill=(95, 180, 85)); d.rectangle([246, 290, 266, 470], fill=(60, 145, 65))
    d.ellipse([160, 370, 252, 412], fill=(75, 170, 75)); d.ellipse([260, 340, 352, 382], fill=(75, 170, 75))
    for i in range(14): a = i * math.tau / 14; _c(d, 256 + 108 * math.cos(a), 200 + 108 * math.sin(a), 34, (255, 200, 40))
    _c(d, 256, 200, 92, (125, 75, 40)); _eyes(d, 226, 286, 190, 12); _smile(d, 256, 215)
def turtle(d, r):
    _sky(d, (150, 225, 240), (90, 190, 215)); d.rectangle([0, 390, 512, 512], fill=(240, 215, 150))
    for x in (160, 310): d.rounded_rectangle([x, 350, x + 50, 425], 20, fill=(120, 200, 110))
    d.ellipse([355, 220, 455, 320], fill=(120, 200, 110)); d.pieslice([90, 160, 390, 520], 180, 360, fill=(60, 130, 80)); d.rounded_rectangle([85, 330, 395, 365], 16, fill=(225, 200, 120))
    for x, y in ((170, 280), (240, 220), (310, 280), (240, 300)): _c(d, x, y, 27, (95, 170, 100))
    _eyes(d, 400, 432, 258, 9); _smile(d, 416, 280, 16)
def car(d, r):
    _sky(d, (255, 205, 140), (255, 150, 120)); d.rectangle([0, 370, 512, 512], fill=(75, 80, 100))
    for x in range(20, 512, 120): d.rectangle([x, 440, x + 70, 452], fill=(250, 235, 120))
    d.polygon([(150, 260), (195, 175), (330, 175), (385, 260)], fill=(40, 150, 200)); d.polygon([(172, 255), (205, 192), (255, 192), (255, 255)], fill=(205, 240, 255)); d.polygon([(268, 255), (268, 192), (322, 192), (360, 255)], fill=(205, 240, 255))
    d.rounded_rectangle([75, 250, 445, 360], 36, fill=(50, 175, 225)); d.ellipse([410, 280, 442, 312], fill=(255, 240, 150))
    for x in (160, 360): _c(d, x, 365, 46, INK); _c(d, x, 365, 20, (205, 210, 220))
def house(d, r):
    _sky(d, (120, 200, 255), (225, 245, 255)); d.rectangle([0, 400, 512, 512], fill=(105, 190, 95)); _c(d, 430, 85, 42, (255, 225, 80))
    d.rectangle([340, 120, 375, 210], fill=(150, 80, 70)); d.rectangle([130, 220, 382, 420], fill=(255, 235, 200)); d.polygon([(95, 230), (256, 90), (417, 230)], fill=(215, 70, 65))
    d.rectangle([226, 310, 286, 420], fill=(130, 80, 50)); _c(d, 274, 368, 6, (255, 215, 80))
    for x in (155, 305): d.rectangle([x, 255, x + 52, 305], fill=(120, 200, 245)); d.line([(x + 26, 255), (x + 26, 305)], fill=(255, 255, 255), width=5); d.line([(x, 280), (x + 52, 280)], fill=(255, 255, 255), width=5)
def mushroom(d, r):
    _sky(d, (70, 120, 90), (130, 185, 110)); d.rectangle([0, 430, 512, 512], fill=(80, 120, 55)); d.rounded_rectangle([190, 250, 322, 450], 50, fill=(250, 235, 210))
    d.pieslice([80, 90, 432, 470], 180, 360, fill=(220, 50, 55)); d.ellipse([80, 255, 432, 305], fill=(190, 40, 50))
    for x, y, q in ((170, 200, 24), (256, 145, 28), (345, 205, 24), (256, 225, 17)): _c(d, x, y, q, (255, 250, 240))
    _eyes(d, 232, 280, 345, 11); _smile(d, 256, 370, 20)
def octopus(d, r):
    _sky(d, (30, 110, 170), (10, 45, 100))
    for i in range(10): x, y = r.randint(20, 480), r.randint(20, 480); d.ellipse([x, y, x + 16, y + 16], outline=(150, 210, 240), width=3)
    for i in range(8): x = 116 + i * 40; d.line([(256 + (x - 256) * .6, 290), (x, 360), (x + (18 if i % 2 else -18), 430)], fill=(225, 95, 135), width=28, joint="curve"); _c(d, x + (18 if i % 2 else -18), 430, 14, (225, 95, 135))
    d.ellipse([136, 90, 376, 340], fill=(245, 115, 150)); _c(d, 210, 215, 28, (255, 255, 255)); _c(d, 302, 215, 28, (255, 255, 255)); _eyes(d, 214, 298, 219, 14); _smile(d, 256, 265, 28)
def watermelon(d, r):
    _sky(d, (255, 240, 190), (255, 215, 165)); d.pieslice([50, 10, 462, 422], 0, 180, fill=(45, 140, 70)); d.pieslice([70, 30, 442, 402], 0, 180, fill=(215, 245, 190)); d.pieslice([86, 46, 426, 386], 0, 180, fill=(245, 75, 90))
    for x, y in ((150, 250), (205, 285), (256, 335), (307, 285), (362, 250), (180, 320), (332, 320)): d.ellipse([x - 7, y - 12, x + 7, y + 12], fill=INK)
    _eyes(d, 226, 286, 250, 12); _smile(d, 256, 275, 24)
def butterfly(d, r):
    _sky(d, (200, 240, 205), (240, 250, 215))
    for s in (-1, 1):
        d.ellipse([256 + s * 100 - 88, 110, 256 + s * 100 + 88, 290], fill=(90, 110, 230)); d.ellipse([256 + s * 80 - 65, 255, 256 + s * 80 + 65, 400], fill=(250, 150, 60)); _c(d, 256 + s * 110, 200, 40, (170, 215, 255)); _c(d, 256 + s * 85, 325, 26, (255, 220, 120))
        d.line([(256, 150), (256 + s * 45, 80)], fill=INK, width=6); _c(d, 256 + s * 45, 80, 9, INK)
    d.rounded_rectangle([240, 140, 272, 390], 16, fill=(60, 45, 60))
def sailboat(d, r):
    _sky(d, (255, 190, 140), (255, 230, 180)); _c(d, 390, 250, 60, (255, 120, 80)); d.rectangle([0, 360, 512, 512], fill=(35, 115, 165))
    d.rectangle([250, 80, 260, 350], fill=(110, 75, 50)); d.polygon([(265, 90), (265, 320), (405, 320)], fill=(255, 255, 250)); d.polygon([(244, 120), (244, 320), (140, 320)], fill=(230, 75, 80)); d.polygon([(110, 340), (410, 340), (355, 415), (165, 415)], fill=(130, 70, 45))
    for x in range(0, 512, 70): d.arc([x, 415, x + 70, 450], 0, 180, fill=(150, 210, 235), width=6)
def umbrella(d, r):
    _sky(d, (95, 115, 145), (150, 170, 190))
    for i in range(45): x, y = r.randint(0, 512), r.randint(0, 500); d.line([(x, y), (x - 6, y + 20)], fill=(190, 215, 240), width=4)
    d.rectangle([250, 230, 262, 420], fill=(95, 60, 40)); d.arc([206, 385, 262, 445], 0, 180, fill=(95, 60, 40), width=12)
    for i, c in enumerate([(240, 80, 80), (255, 205, 70), (70, 175, 230), (110, 205, 120)]): d.pieslice([86, 90, 426, 430], 180 + i * 45, 225 + i * 45, fill=c)
    for i in range(4): d.ellipse([90 + i * 84, 240, 170 + i * 84, 280], fill=(122, 142, 167))
def owl(d, r):
    _sky(d, (20, 25, 65), (60, 50, 110)); _c(d, 410, 95, 48, (255, 245, 200)); d.rounded_rectangle([40, 410, 472, 445], 16, fill=(95, 60, 40))
    d.polygon([(165, 170), (170, 85), (235, 135)], fill=(150, 100, 65)); d.polygon([(347, 170), (342, 85), (277, 135)], fill=(150, 100, 65)); d.ellipse([146, 115, 366, 420], fill=(150, 100, 65)); d.ellipse([190, 250, 322, 410], fill=(225, 190, 140))
    for x in (212, 300): _c(d, x, 200, 46, (255, 250, 235)); _c(d, x, 200, 33, (255, 180, 50)); _c(d, x, 200, 19, INK)
    d.polygon([(240, 228), (272, 228), (256, 262)], fill=(245, 150, 40)); d.ellipse([205, 400, 245, 425], fill=(245, 150, 40)); d.ellipse([267, 400, 307, 425], fill=(245, 150, 40))
def guitar(d, r):
    _sky(d, (80, 35, 70), (170, 70, 80)); d.rectangle([240, 50, 272, 290], fill=(95, 60, 40)); d.rounded_rectangle([228, 25, 284, 85], 10, fill=(60, 38, 28))
    d.ellipse([176, 215, 336, 345], fill=(235, 160, 75)); d.ellipse([146, 295, 366, 480], fill=(235, 160, 75)); _c(d, 256, 320, 34, (70, 40, 30)); d.rectangle([216, 410, 296, 424], fill=(70, 40, 30))
    for x in (246, 253, 260, 267): d.line([(x, 60), (x, 415)], fill=(250, 240, 220), width=2)
def alarm_clock(d, r):
    _sky(d, (190, 225, 250), (250, 225, 235)); d.line([(170, 400), (140, 455)], fill=(70, 75, 95), width=22); d.line([(342, 400), (372, 455)], fill=(70, 75, 95), width=22)
    _c(d, 160, 125, 48, (240, 90, 85)); _c(d, 352, 125, 48, (240, 90, 85)); _c(d, 256, 270, 160, (240, 90, 85)); _c(d, 256, 270, 130, (255, 252, 240))
    for i in range(12): a = i * math.tau / 12; _c(d, 256 + 108 * math.cos(a), 270 + 108 * math.sin(a), 8, (70, 75, 95))
    d.line([(256, 270), (256, 185)], fill=INK, width=12); d.line([(256, 270), (315, 300)], fill=INK, width=12); _c(d, 256, 270, 13, (240, 90, 85))
def train(d, r):
    _sky(d, (150, 215, 240), (235, 245, 220)); d.rectangle([0, 410, 512, 512], fill=(130, 175, 95)); d.rectangle([0, 415, 512, 427], fill=(95, 85, 85))
    for x, y, q in ((360, 85, 28), (315, 60, 22), (405, 55, 34)): _c(d, x, y, q, (250, 250, 250))
    d.rectangle([340, 130, 380, 220], fill=(55, 60, 80)); d.rounded_rectangle([210, 210, 440, 350], 30, fill=(45, 135, 95)); d.rectangle([80, 130, 230, 350], fill=(215, 65, 60)); d.rectangle([65, 112, 245, 138], fill=(55, 60, 80)); d.rectangle([110, 165, 200, 235], fill=(205, 240, 255)); d.polygon([(430, 350), (490, 405), (410, 405)], fill=(240, 185, 60))
    for x, q in ((135, 46), (265, 32), (355, 32)): _c(d, x, 412 - q, q, INK); _c(d, x, 412 - q, q * .45, (240, 185, 60))
def cupcake(d, r):
    _sky(d, (215, 205, 255), (255, 225, 240)); d.polygon([(140, 290), (372, 290), (335, 460), (177, 460)], fill=(95, 160, 225))
    for i in range(5): x = 165 + i * 45; d.line([(x, 292), (256 + (x - 256) * .7, 458)], fill=(70, 130, 195), width=8)
    d.ellipse([115, 210, 397, 320], fill=(255, 245, 225)); d.ellipse([150, 145, 362, 255], fill=(255, 235, 205)); d.ellipse([195, 85, 317, 185], fill=(255, 245, 225)); _c(d, 256, 78, 26, (220, 35, 60))
    for i in range(22): x, y = r.randint(160, 350), r.randint(150, 300); d.line([(x, y), (x + 12, y + 5)], fill=r.choice([(240, 90, 120), (80, 185, 230), (120, 205, 110), (255, 190, 50)]), width=6)
def bee(d, r):
    _sky(d, (165, 225, 255), (235, 250, 225)); _c(d, 90, 440, 60, (250, 130, 170)); _c(d, 90, 440, 24, (255, 220, 90))
    d.ellipse([190, 75, 290, 235], fill=(235, 248, 255)); d.ellipse([270, 85, 370, 240], fill=(215, 238, 250)); d.polygon([(405, 265), (455, 285), (405, 305)], fill=INK); d.ellipse([130, 190, 415, 385], fill=(255, 205, 50))
    for x in (250, 310, 365): h = 92 * math.sqrt(max(0, 1 - ((x - 272) / 143) ** 2)); d.rectangle([x - 15, 287 - h, x + 15, 287 + h], fill=(50, 40, 40))
    _eyes(d, 168, 212, 270, 12); _smile(d, 190, 300, 20); d.line([(170, 205), (140, 145)], fill=INK, width=6); d.line([(205, 195), (190, 135)], fill=INK, width=6); _c(d, 140, 145, 9, INK); _c(d, 190, 135, 9, INK)

SCENES2 = [
    ("sunflower", sunflower, ["Me when the sun finally comes out", "Always facing the bright side"], "a plant"),
    ("turtle", turtle, ["Me on my way to Monday", "Slow progress is still progress"], "an animal"),
    ("car", car, ["Me leaving work at 17:00", "Road trip mode: on"], "a vehicle"),
    ("watermelon", watermelon, ["Summer in one picture", "Me at every barbecue"], "food"),
    ("owl", owl, ["Me at 2 AM: just one more video", "Who said it was bedtime?"], "an animal"),
    ("house", house, ["Best place after a long day", "Home sweet home"], "a building"),
    ("octopus", octopus, ["Me doing 8 things at once", "When everyone needs help at the same time"], "an animal"),
    ("guitar", guitar, ["Me after learning one chord", "The neighbors love me (not)"], "a musical instrument"),
    ("cupcake", cupcake, ["I only came for the cake", "One bite, I promised"], "a sweet treat"),
    ("sailboat", sailboat, ["Me ignoring my inbox", "Current mood: floating"], "a vehicle"),
    ("bee", bee, ["Me being busy all day", "Working hard, looking cute"], "an animal"),
    ("mushroom", mushroom, ["The fun guy at the party", "Me after one day of rain"], "something from the forest"),
    ("alarm_clock", alarm_clock, ["Nobody's favorite sound", "Me: 5 more minutes"], "a household item"),
    ("butterfly", butterfly, ["Me after a good nap", "New week, new me"], "an insect"),
    ("train", train, ["Me catching the last one home", "Next stop: weekend"], "a vehicle"),
    ("umbrella", umbrella, ["Forgot it again, of course", "Me on the one day I didn't check the weather"], "a household item"),
]
