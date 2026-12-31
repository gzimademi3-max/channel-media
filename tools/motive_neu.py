"""12 neue eigene Motive fuer Pixel Cut (und Brain Weather / teil_passt.py).

Stil und Funktionssignatur exakt wie tools/pixelcut_scenes2.py:
- Jede Zeichenfunktion hat die Signatur fn(d, r) mit 512x512-Koordinaten.
- Kompatibel mit ImageDraw.Draw (pixelcut.py) und pixelcut_glow.Smooth (4-fach vergroessert).
- Kein numpy noetig, nur Standardbibliothek math/random + Pillow.
- Keine bekannten Figuren, Marken, Logos oder echte Personen.
- Alle 12 Motive sind bewusst links/rechts asymmetrisch, damit sie auch in teil_passt.py funktionieren.
"""
import math

INK = (25, 22, 32)


def _sky(d, top, bottom, n=512):
    for y in range(n):
        k = y / n
        d.line(
            [(0, y), (n, y)],
            fill=tuple(int(top[i] + (bottom[i] - top[i]) * k) for i in range(3)),
            width=1,
        )


def _c(d, x, y, r, col):
    d.ellipse([x - r, y - r, x + r, y + r], fill=col)


def _eyes(d, x1, x2, y, r=13):
    for x in (x1, x2):
        _c(d, x, y, r, INK)
        _c(d, x + r * 0.3, y - r * 0.35, r * 0.35, (255, 255, 255))


def _smile(d, x, y, w=28, col=INK):
    d.arc([x - w, y - w * 0.7, x + w, y + w * 0.7], 20, 160, fill=col, width=6)


def _thick_poly_curve(d, pts, width, col):
    """Zeichnet eine glatte dicke Linie mit runden Enden (ohne Joint-Artefakte bei Smooth)."""
    for i in range(len(pts) - 1):
        d.line([pts[i], pts[i + 1]], fill=col, width=width)
    r = width / 2.0
    for x, y in pts:
        _c(d, x, y, r, col)


# 1. Peeled Banana (food / fruit) - tilted diagonally, flared yellow peel flaps, deep plum bg
def banana(d, r):
    _sky(d, (88, 56, 152), (154, 96, 198))
    # Subtle warm tabletop curve at bottom for grounding
    d.ellipse([-60, 398, 572, 560], fill=(116, 68, 162))
    # Soft diagonal light discs in background
    _c(d, 96, 118, 42, (118, 80, 178))
    _c(d, 412, 330, 56, (168, 114, 212))

    # Inner creamy banana flesh (tilted up-right)
    flesh_pts = [
        (178, 226), (222, 162), (272, 112), (324, 82),
        (364, 104), (344, 150), (308, 200), (260, 260),
    ]
    d.polygon(flesh_pts, fill=(255, 246, 200))
    # Soft cream shadow along right side of flesh
    d.polygon([(272, 112), (324, 82), (364, 104), (344, 150), (308, 200), (290, 178), (322, 130)], fill=(242, 224, 156))
    # Rounded top of banana flesh
    _c(d, 342, 96, 24, (255, 246, 200))
    _c(d, 354, 89, 7, (128, 90, 56))  # tiny dark tip

    # Back peel flap (smoothly tucked behind flesh)
    _thick_poly_curve(d, [(212, 226), (206, 176), (226, 138)], 32, (226, 178, 26))

    # Unpeeled bottom body (curved thick golden cylinder going down-left)
    body_pts = [
        (178, 222), (274, 272), (224, 368), (154, 424),
        (106, 404), (118, 348), (144, 286),
    ]
    d.polygon(body_pts, fill=(255, 212, 42))
    # Shade band on bottom-right side of body
    d.polygon([(230, 250), (274, 272), (224, 368), (154, 424), (132, 412), (192, 344)], fill=(236, 184, 24))
    # Highlight stripe on body
    _thick_poly_curve(d, [(172, 266), (154, 316), (134, 368)], 12, (255, 238, 118))

    # Left curled peel flap (smooth sweeping curve left and down)
    _thick_poly_curve(d, [(186, 248), (134, 226), (86, 238), (58, 278)], 36, (255, 216, 48))
    _thick_poly_curve(d, [(180, 234), (130, 220), (88, 236), (68, 266)], 18, (255, 244, 188))
    _c(d, 56, 284, 9, (128, 90, 48))

    # Right curled peel flap (smooth sweeping curve right and down)
    _thick_poly_curve(d, [(258, 290), (318, 262), (378, 274), (416, 316)], 38, (248, 198, 34))
    _thick_poly_curve(d, [(262, 278), (318, 256), (372, 270), (402, 304)], 18, (255, 242, 182))
    _c(d, 422, 322, 10, (128, 90, 48))

    # Dark woody base stem bottom-left
    d.polygon([(104, 398), (150, 426), (128, 464), (92, 444)], fill=(116, 74, 42))
    _c(d, 108, 456, 12, (94, 58, 32))


# 2. Duck swimming (animal) - warm sunny sky, deep cobalt pond, bright yellow duck facing right
def duck(d, r):
    _sky(d, (255, 222, 188), (255, 246, 222))
    # Soft sun upper-left (keeps sky asymmetric)
    _c(d, 108, 108, 52, (255, 200, 96))
    _c(d, 108, 108, 38, (255, 238, 148))
    # Far-left cattail reeds
    for x, top_y in ((52, 220), (84, 255)):
        d.line([(x, 385), (x + 6, top_y)], fill=(64, 138, 72), width=8)
        d.rounded_rectangle([x - 7, top_y - 2, x + 15, top_y + 44], 10, fill=(118, 72, 42))
    # Water pond
    d.rectangle([0, 355, 512, 512], fill=(34, 122, 198))
    d.rectangle([0, 355, 512, 378], fill=(66, 158, 224))
    # Soft water highlight ripples
    for x, y, w in ((44, 412, 92), (195, 444, 140), (355, 408, 110), (112, 476, 120)):
        d.line([(x, y), (x + w, y)], fill=(156, 218, 250), width=7)

    # Tail pointing up-left
    d.polygon([(148, 305), (96, 256), (118, 352), (196, 352)], fill=(255, 210, 36))
    # Plump body sitting on water
    d.ellipse([112, 246, 372, 392], fill=(255, 216, 42))
    # Belly shading right at waterline
    d.chord([112, 252, 372, 392], 12, 168, fill=(238, 182, 22))
    # Re-draw crisp flat waterline over bottom edge of duck
    d.rectangle([0, 368, 512, 396], fill=(34, 122, 198))
    d.line([(106, 368), (382, 368)], fill=(185, 232, 255), width=7)

    # Neck & round head on the right side
    d.polygon([(264, 214), (356, 214), (364, 290), (254, 286)], fill=(255, 216, 42))
    _c(d, 326, 186, 68, (255, 222, 52))
    # Cute tuft on top of head
    d.polygon([(296, 124), (282, 92), (324, 122)], fill=(255, 216, 42))
    d.polygon([(318, 122), (324, 96), (344, 126)], fill=(255, 216, 42))

    # Orange beak facing right
    d.polygon([(380, 174), (458, 186), (446, 212), (378, 214)], fill=(248, 122, 32))
    d.polygon([(380, 194), (448, 200), (438, 214), (378, 214)], fill=(224, 92, 24))
    _c(d, 444, 196, 12, (248, 122, 32))

    # Wing sculpted on the left-center of body
    d.pieslice([154, 262, 308, 364], 10, 215, fill=(244, 186, 26))
    d.arc([164, 270, 302, 358], 20, 185, fill=(208, 146, 18), width=7)

    # Eye + rosy cheek
    _c(d, 344, 172, 13, INK)
    _c(d, 348, 167, 4.5, (255, 255, 255))
    _c(d, 322, 205, 13, (255, 146, 138))

    # Floating lily pad far right
    d.ellipse([392, 420, 488, 456], fill=(64, 178, 86))
    d.polygon([(440, 438), (492, 424), (492, 448)], fill=(34, 122, 198))


# 3. Teapot (household item) - crimson polka-dot teapot, S-spout left, big handle right, mint bg
def teapot(d, r):
    _sky(d, (138, 216, 186), (200, 240, 222))
    # Warm wooden kitchen table
    d.rectangle([0, 392, 512, 512], fill=(168, 112, 68))
    d.rectangle([0, 392, 512, 412], fill=(198, 140, 90))
    # Subtle soft shadow under pot
    d.ellipse([118, 396, 392, 432], fill=(122, 76, 44))

    # Curling steam puffs rising from spout tip on upper-left
    for cx, cy, rad in ((68, 170, 20), (88, 136, 24), (72, 98, 18), (112, 86, 14)):
        _c(d, cx, cy, rad, (246, 252, 250))

    # Big curved handle on the right
    d.arc([314, 196, 466, 368], 255, 110, fill=(214, 52, 62), width=32)
    d.arc([314, 196, 466, 368], 265, 95, fill=(240, 88, 94), width=10)

    # Classic curved pouring spout on the left
    spout_pts = [
        (146, 338), (94, 304), (62, 246), (52, 200),
        (86, 194), (104, 238), (138, 266), (176, 272),
    ]
    d.polygon(spout_pts, fill=(214, 52, 62))
    d.line([(62, 246), (52, 200)], fill=(178, 36, 46), width=5)
    # Rounded spout lip
    d.ellipse([48, 188, 90, 206], fill=(238, 78, 86))
    d.ellipse([54, 192, 84, 202], fill=(120, 22, 28))

    # Base foot ring
    d.rounded_rectangle([172, 382, 336, 416], 14, fill=(178, 36, 46))

    # Round belly of the teapot
    d.ellipse([126, 186, 384, 404], fill=(224, 58, 66))
    # Darker right crescent shade
    d.chord([140, 188, 384, 404], 290, 95, fill=(188, 38, 48))
    # Cream decorative stripe & polka dots across middle (inset so it wraps smoothly)
    d.rounded_rectangle([134, 276, 376, 324], 16, fill=(255, 244, 224))
    for dx in (166, 212, 258, 304, 348):
        _c(d, dx, 300, 10, (224, 58, 66))
    # Glossy white curved highlight on upper-left belly
    d.arc([152, 214, 240, 294], 150, 235, fill=(255, 196, 196), width=14)

    # Golden collar rim & domed lid
    d.rounded_rectangle([168, 180, 342, 206], 10, fill=(250, 206, 86))
    d.pieslice([178, 134, 332, 250], 180, 360, fill=(224, 58, 66))
    d.ellipse([178, 178, 332, 202], fill=(250, 206, 86))
    # Knob on top
    d.rectangle([244, 118, 266, 144], fill=(188, 38, 48))
    _c(d, 255, 110, 22, (250, 206, 86))
    _c(d, 248, 103, 7, (255, 242, 186))


# 4. Helicopter (vehicle) - orange-red helicopter facing LEFT, sunny blue sky
def helicopter(d, r):
    _sky(d, (72, 168, 242), (190, 234, 255))
    # Asymmetric fluffy white clouds
    for cx, cy, rx in ((88, 106, 34), (124, 102, 42), (160, 110, 30)):
        _c(d, cx, cy, rx, (250, 252, 255))
    for cx, cy, rx in ((390, 392, 32), (424, 386, 40), (458, 394, 28)):
        _c(d, cx, cy, rx, (250, 252, 255))

    # Landing skids below
    d.line([(160, 342), (144, 392)], fill=(58, 66, 82), width=12)
    d.line([(260, 342), (274, 392)], fill=(58, 66, 82), width=12)
    d.line([(86, 392), (318, 392)], fill=(42, 48, 62), width=16)
    d.arc([62, 356, 114, 394], 95, 210, fill=(42, 48, 62), width=14)

    # Tail boom extending far to the right
    d.polygon([(270, 246), (446, 224), (452, 254), (278, 302)], fill=(232, 86, 40))
    # Yellow stripe on tail boom
    d.polygon([(296, 266), (444, 238), (448, 248), (298, 282)], fill=(255, 212, 58))
    # Vertical tail fin
    d.polygon([(420, 228), (452, 168), (476, 174), (458, 260), (428, 256)], fill=(232, 86, 40))
    # Tail rotor cross
    _c(d, 456, 212, 26, (215, 228, 242))
    d.line([(456, 176), (456, 248)], fill=(38, 44, 58), width=9)
    d.line([(422, 212), (490, 212)], fill=(38, 44, 58), width=9)
    _c(d, 456, 212, 9, (255, 212, 58))

    # Main top rotor mast & blades
    d.rectangle([200, 152, 224, 198], fill=(58, 66, 82))
    # Motion blur discs behind blades
    d.ellipse([36, 134, 392, 164], fill=(224, 242, 255))
    d.rounded_rectangle([32, 138, 396, 156], 8, fill=(40, 46, 60))
    _c(d, 212, 146, 16, (255, 212, 58))

    # Plump rounded cabin body
    d.ellipse([78, 184, 312, 352], fill=(242, 98, 44))
    # Bottom darker orange shadow
    d.chord([80, 214, 310, 352], 18, 162, fill=(208, 66, 28))
    # Yellow accent stripe horizontally across body
    d.polygon([(82, 276), (308, 276), (298, 304), (92, 304)], fill=(255, 212, 58))
    # Big smooth glossy blue cockpit window on the left half
    d.pieslice([86, 192, 244, 336], 180, 270, fill=(102, 200, 248))
    d.rounded_rectangle([162, 192, 208, 270], 10, fill=(102, 200, 248))
    d.rectangle([162, 192, 208, 270], fill=(102, 200, 248))
    d.rectangle([86, 250, 208, 270], fill=(102, 200, 248))
    d.line([(122, 216), (170, 204)], fill=(225, 248, 255), width=9)
    # Small passenger window behind cockpit
    d.rounded_rectangle([222, 218, 272, 268], 12, fill=(102, 200, 248))
    # Subtle cabin door outline (generic, no cross emblem)
    d.rounded_rectangle([216, 212, 278, 326], 16, outline=(176, 52, 24), width=5)


# 5. Flamingo (animal) - iconic asymmetric S-neck & bent 1-leg pose against tropical sunset
def flamingo(d, r):
    _sky(d, (88, 198, 220), (255, 208, 162))
    # Warm tropical sun positioned high upper-left, clearly separated from pink body
    _c(d, 92, 148, 52, (255, 234, 148))
    # Shallow lagoon water
    d.rectangle([0, 398, 512, 512], fill=(36, 152, 168))
    d.rectangle([0, 398, 512, 418], fill=(92, 202, 206))
    for x, y, w in ((60, 446, 120), (288, 468, 140), (140, 488, 96)):
        d.line([(x, y), (x + w, y)], fill=(158, 232, 232), width=6)

    # Standing straight leg
    d.line([(218, 318), (218, 468)], fill=(238, 108, 148), width=11)
    d.ellipse([196, 462, 238, 476], fill=(238, 108, 148))
    # Bent 4-shape leg on the left-back (meets standing leg cleanly)
    d.line([(204, 314), (166, 374)], fill=(224, 86, 128), width=10)
    d.line([(166, 374), (214, 402)], fill=(224, 86, 128), width=10)
    _c(d, 166, 374, 8, (238, 108, 148))

    # Tail feathers sloping down-left
    d.polygon([(148, 266), (86, 304), (124, 336), (206, 316)], fill=(255, 92, 142))
    # Plump oval pink body
    d.ellipse([128, 224, 296, 334], fill=(255, 112, 160))
    # Deep coral-magenta folded wing curve
    d.chord([132, 234, 266, 324], 340, 175, fill=(234, 62, 118))
    d.arc([144, 246, 258, 318], 10, 160, fill=(255, 162, 194), width=8)

    # Iconic S-curved long neck sweeping right & up
    neck_pts = [
        (264, 276), (308, 260), (344, 224),
        (348, 176), (318, 134), (326, 94), (366, 86),
    ]
    _thick_poly_curve(d, neck_pts, 32, (255, 112, 160))
    # Subtle lighter highlight along neck
    _thick_poly_curve(d, [(282, 268), (328, 226), (336, 180), (316, 138)], 8, (255, 174, 202))

    # Head
    _c(d, 366, 92, 34, (255, 112, 160))
    # Downward-hooked iconic two-tone beak (white/pink base + black hooked tip)
    d.polygon([(392, 80), (438, 92), (446, 126), (392, 108)], fill=(255, 244, 236))
    d.polygon([(422, 92), (446, 108), (448, 148), (420, 126)], fill=INK)
    # Sharp eye
    _c(d, 372, 84, 8, INK)
    _c(d, 374, 81, 2.8, (255, 255, 255))

    # Tiny ripple ring around standing leg in water
    d.ellipse([180, 456, 258, 480], outline=(196, 246, 246), width=5)


# 6. Camera (household item) - generic retro camera, off-center lens left, amber-gold bg
def camera(d, r):
    _sky(d, (255, 206, 86), (242, 142, 58))
    # Soft table shelf underneath
    d.rectangle([0, 396, 512, 512], fill=(116, 68, 48))
    d.ellipse([66, 386, 446, 424], fill=(82, 46, 32))

    # Protruding chunky shutter button on top-left
    d.rounded_rectangle([96, 118, 164, 160], 10, fill=(224, 68, 62))
    d.rectangle([108, 142, 152, 166], fill=(208, 214, 224))
    # Raised central-right viewfinder hump + flash housing
    d.polygon([(228, 160), (254, 108), (376, 108), (402, 160)], fill=(214, 220, 230))
    d.rounded_rectangle([326, 120, 380, 150], 6, fill=(255, 240, 138), outline=(72, 82, 106), width=4)  # warm flash lamp
    d.rounded_rectangle([264, 122, 312, 148], 6, fill=(44, 58, 86))     # dark viewfinder

    # Main camera body
    d.rounded_rectangle([62, 156, 450, 398], 34, fill=(42, 54, 80))
    # Brushed silver top band
    d.rounded_rectangle([62, 156, 450, 228], 30, fill=(214, 220, 230))
    d.rectangle([62, 198, 450, 232], fill=(214, 220, 230))
    # Mint leather grip strip on far right
    d.rounded_rectangle([374, 232, 450, 398], 26, fill=(68, 188, 164))
    d.rectangle([374, 232, 404, 398], fill=(68, 188, 164))
    for gy in (254, 286, 318, 350):
        d.line([(394, gy), (432, gy)], fill=(44, 146, 126), width=5)

    # Off-center LARGE glossy glass lens (shifted left to cx=216 for strong asymmetry)
    lx, ly = 216, 294
    _c(d, lx, ly, 108, (226, 232, 242))   # silver outer barrel
    _c(d, lx, ly, 92, (28, 36, 54))       # dark lens ring
    _c(d, lx, ly, 76, (62, 74, 98))       # inner machined ring
    _c(d, lx, ly, 58, (24, 92, 148))      # deep blue glass
    _c(d, lx, ly, 38, (18, 42, 82))       # dark pupil/aperture
    # Glossy crescent reflections inside glass
    _c(d, lx - 22, ly - 22, 16, (152, 226, 255))
    _c(d, lx + 18, ly + 22, 9, (98, 182, 232))

    # Closed hanging wrist strap loop attached to left eyelet
    d.ellipse([20, 264, 58, 368], outline=(255, 244, 212), width=11)
    d.ellipse([52, 250, 72, 274], fill=(214, 220, 230))
    # Cute indicator light top-right (yellow, generic)
    _c(d, 356, 252, 11, (255, 206, 72))


# 7. Avocado (food) - tilted half avocado with glossy pit + small leaf + coral-salmon bg
def avocado(d, r):
    _sky(d, (255, 148, 128), (255, 206, 182))
    # Soft curved plate/table shadow
    d.ellipse([76, 408, 436, 468], fill=(230, 124, 108))

    # Little green stem & tilted leaf on top-right
    d.line([(260, 116), (268, 62)], fill=(116, 72, 42), width=16)
    leaf = [(270, 86), (344, 52), (398, 92), (344, 126)]
    d.polygon(leaf, fill=(68, 168, 76))
    d.line([(272, 86), (382, 92)], fill=(44, 124, 54), width=5)

    # Smooth pear silhouette built from overlapping rounded curves (no shoulder crease)
    def pear(pad, col):
        d.ellipse([104 + pad, 186 + pad, 376 - pad, 450 - pad], fill=col)
        d.ellipse([158 + pad, 82 + pad, 344 - pad, 294 - pad], fill=col)
        d.polygon([(168 + pad, 174 + pad * 0.3), (334 - pad, 174 + pad * 0.3),
                   (370 - pad, 296), (112 + pad, 296)], fill=col)

    pear(0, (38, 96, 52))       # outer dark-green bumpy skin
    pear(22, (138, 206, 72))    # bright lime outer flesh
    pear(42, (228, 238, 134))   # creamy butter-yellow inner flesh

    # Big glossy round brown pit slightly down-left
    px, py = 236, 318
    _c(d, px + 6, py + 8, 72, (192, 198, 92))  # recessed shadow ring
    _c(d, px, py, 70, (132, 74, 40))
    d.chord([px - 70, py - 70, px + 70, py + 70], 305, 135, fill=(98, 52, 26))
    # Glossy crescent shine on pit
    _c(d, px - 24, py - 24, 18, (186, 124, 78))
    _c(d, px - 36, py - 6, 8, (186, 124, 78))

    # Crisp sliced avocado wedge resting at lower-right for extra asymmetry
    d.pieslice([286, 304, 474, 476], 20, 165, fill=(38, 96, 52))
    d.pieslice([300, 316, 460, 462], 22, 163, fill=(144, 210, 74))
    d.pieslice([314, 326, 446, 446], 24, 161, fill=(230, 238, 140))


# 8. Elephant (animal) - blue-gray elephant facing LEFT, curved trunk spraying water, bright savanna sky
def elephant(d, r):
    _sky(d, (118, 204, 246), (222, 244, 248))
    # Golden savanna ground
    d.rectangle([0, 388, 512, 512], fill=(232, 192, 92))
    d.rectangle([0, 388, 512, 406], fill=(168, 196, 90))
    # Crisp playful water spray droplets arcing out from trunk tip (upper-left)
    for x, y, rad, col in (
        (68, 158, 11, (255, 255, 255)),
        (60, 128, 12, (110, 212, 255)),
        (88, 102, 14, (255, 255, 255)),
        (124, 88, 11, (110, 212, 255)),
        (158, 94, 8, (255, 255, 255)),
        (98, 142, 10, (110, 212, 255)),
        (126, 124, 7, (255, 255, 255)),
    ):
        _c(d, x, y, rad, col)

    # Back legs (slightly darker)
    d.rounded_rectangle([244, 318, 294, 434], 14, fill=(96, 110, 134))
    d.rounded_rectangle([358, 318, 408, 434], 14, fill=(96, 110, 134))
    # Little tail on the right
    d.line([(432, 286), (464, 356)], fill=(116, 132, 158), width=10)
    _c(d, 466, 362, 12, (82, 96, 118))

    # Plump large body on right-center
    d.ellipse([196, 204, 444, 376], fill=(128, 144, 170))
    # Front legs
    d.rounded_rectangle([210, 322, 264, 444], 14, fill=(128, 144, 170))
    d.rounded_rectangle([332, 322, 386, 444], 14, fill=(128, 144, 170))
    # Cute pale toenails
    for lx in (216, 234, 338, 356):
        d.pieslice([lx, 424, lx + 20, 448], 180, 360, fill=(238, 240, 246))

    # Head on left side of body
    _c(d, 194, 232, 78, (128, 144, 170))

    # Long curved trunk reaching far left & curving up!
    trunk_pts = [(134, 242), (96, 278), (66, 272), (56, 234), (76, 196)]
    _thick_poly_curve(d, trunk_pts, 40, (128, 144, 170))
    # Trunk crease lines
    for tx, ty in ((98, 262), (76, 250)):
        d.line([(tx - 10, ty - 8), (tx + 10, ty + 8)], fill=(96, 110, 134), width=5)

    # Cream white tusk peeking below cheek
    d.polygon([(136, 264), (104, 298), (156, 292)], fill=(252, 248, 232))

    # Big iconic floppy ear (with pink inner ear)
    d.ellipse([204, 162, 316, 304], fill=(110, 126, 152))
    d.ellipse([226, 184, 302, 282], fill=(242, 166, 182))

    # Eye + gentle brow
    _c(d, 162, 214, 11, INK)
    _c(d, 165, 210, 4, (255, 255, 255))
    d.arc([148, 192, 182, 218], 200, 340, fill=(76, 88, 110), width=5)


# 9. Bicycle (vehicle) - bold red city bike facing RIGHT, wicker basket with flowers, spring sky
def bicycle(d, r):
    _sky(d, (218, 240, 172), (166, 222, 166))
    # Crisp sunny cloud upper-left
    for cx, cy, rad in ((92, 108, 30), (126, 100, 38), (162, 112, 28)):
        _c(d, cx, cy, rad, (252, 255, 244))
    # Ground path
    d.rectangle([0, 396, 512, 512], fill=(114, 122, 136))
    d.rectangle([0, 396, 512, 412], fill=(144, 152, 164))
    for dx in range(20, 512, 110):
        d.rectangle([dx, 462, dx + 56, 472], fill=(244, 244, 228))

    # Wheels (thick chunky dark tires so clearly visible at small phone size)
    for wx in (132, 378):
        wy = 338
        # Flat tire ground shadow right underneath wheel
        d.ellipse([wx - 66, 416, wx + 66, 434], fill=(80, 86, 98))
        # Spokes
        for i in range(6):
            a = i * math.tau / 6.0
            d.line(
                [(wx + 68 * math.cos(a), wy + 68 * math.sin(a)),
                 (wx - 68 * math.cos(a), wy - 68 * math.sin(a))],
                fill=(228, 232, 238),
                width=5,
            )
        # Rim & thick tire
        d.ellipse([wx - 74, wy - 74, wx + 74, wy + 74], outline=(238, 242, 248), width=10)
        d.ellipse([wx - 86, wy - 86, wx + 86, wy + 86], outline=(38, 42, 54), width=20)
        _c(d, wx, wy, 16, (214, 220, 230))

    # Wicker front basket with bright flowers (above right front wheel, lowered slightly for handlebar clearance)
    _c(d, 408, 186, 19, (255, 112, 156))
    _c(d, 408, 186, 7.5, (255, 226, 78))
    _c(d, 438, 196, 16, (255, 214, 58))
    _c(d, 438, 196, 5.5, (242, 128, 40))
    _c(d, 386, 198, 14, (112, 188, 250))
    d.polygon([(366, 202), (458, 202), (446, 264), (378, 264)], fill=(198, 146, 82))
    for bx in (384, 404, 424, 442):
        d.line([(bx, 204), (bx + (412 - bx) * 0.2, 262)], fill=(154, 108, 52), width=5)
    d.line([(372, 234), (452, 234)], fill=(154, 108, 52), width=5)

    # Bold crimson diamond bike frame
    red = (224, 52, 62)
    d.line([(132, 338), (244, 338)], fill=red, width=16)  # chainstay
    d.line([(132, 338), (194, 222)], fill=red, width=16)  # seatstay
    d.line([(244, 338), (194, 222)], fill=red, width=16)  # seat tube
    d.line([(244, 338), (344, 226)], fill=red, width=18)  # down tube
    d.line([(194, 222), (344, 226)], fill=red, width=16)  # top tube
    d.line([(378, 338), (336, 192)], fill=red, width=18)  # fork + head tube

    # Silver seatpost + brown leather saddle (left)
    d.line([(194, 222), (182, 186)], fill=(214, 220, 230), width=12)
    d.rounded_rectangle([140, 166, 224, 196], 14, fill=(116, 66, 38))
    # Swept handlebar stem + grip (right, clearly above flowers)
    d.line([(336, 192), (326, 146)], fill=(214, 220, 230), width=12)
    d.line([(326, 146), (362, 138)], fill=(214, 220, 230), width=12)
    d.rounded_rectangle([350, 126, 384, 150], 10, fill=(116, 66, 38))

    # Pedal crank
    _c(d, 244, 338, 24, (58, 64, 78))
    _c(d, 244, 338, 12, (214, 220, 230))
    d.line([(244, 338), (264, 376)], fill=(58, 64, 78), width=10)
    d.rounded_rectangle([248, 370, 286, 384], 5, fill=INK)


# 10. Saxophone (musical instrument) - golden J-curve horn + notes on deep indigo jazz bg
def saxophone(d, r):
    _sky(d, (26, 32, 88), (82, 42, 132))
    # Warm spotlight glow circle off-center
    _c(d, 274, 274, 198, (54, 42, 114))
    _c(d, 288, 286, 144, (74, 48, 132))

    # Musical notes floating upper-left (keeps background lively & asymmetric)
    for nx, ny, col in ((88, 156, (124, 226, 255)), (142, 214, (255, 138, 182)), (92, 316, (255, 222, 92))):
        d.ellipse([nx - 16, ny - 12, nx + 16, ny + 12], fill=col)
        d.rectangle([nx + 8, ny - 64, nx + 16, ny], fill=col)
        d.polygon([(nx + 8, ny - 64), (nx + 42, ny - 52), (nx + 42, ny - 36), (nx + 8, ny - 48)], fill=col)

    # Dark mouthpiece & neck sweeping left from top
    neck_pts = [(196, 84), (240, 88), (258, 126)]
    _thick_poly_curve(d, neck_pts, 20, (242, 188, 42))
    d.polygon([(142, 74), (206, 70), (206, 98), (150, 96)], fill=INK)

    # Main golden body tube descending diagonally and curving sharply up into big bell
    body_pts = [
        (258, 126), (266, 210), (274, 300), (288, 378),
        (332, 412), (382, 392), (396, 330), (390, 272),
    ]
    _thick_poly_curve(d, body_pts, 46, (248, 192, 40))
    # Darker warm amber shading along outer curve
    shade_pts = [(244, 150), (252, 232), (262, 318), (280, 392), (332, 426), (392, 402)]
    _thick_poly_curve(d, shade_pts, 18, (206, 134, 22))
    # Seamless tapered flare leading up to bell opening
    d.polygon([(344, 358), (424, 350), (464, 228), (332, 240)], fill=(248, 192, 40))
    d.polygon([(392, 340), (424, 350), (464, 228), (426, 234)], fill=(214, 144, 24))

    # Wide upturned bell opening (tilted oval)
    d.ellipse([322, 208, 468, 266], fill=(255, 224, 96))
    d.ellipse([334, 218, 456, 258], fill=(138, 72, 18))

    # Highlight strip down the front of the saxophone
    _thick_poly_curve(d, [(274, 158), (282, 246), (294, 332), (316, 384)], 10, (255, 240, 154))

    # Crisp pearl-white finger keys along main tube
    for ky in (176, 218, 260, 302, 342):
        kx = 248 + (ky - 176) * 0.12
        _c(d, kx, ky, 15, (196, 128, 20))
        _c(d, kx - 4, ky - 2, 12, (252, 248, 236))


# 11. Burger (food) - juicy burger with dripping cheese left, olive skewer top-right, bold teal bg
def burger(d, r):
    _sky(d, (26, 138, 146), (68, 196, 186))
    # Warm round diner plate underneath
    d.ellipse([54, 384, 458, 468], fill=(248, 248, 244))
    d.ellipse([86, 396, 426, 450], fill=(224, 230, 232))

    # Wooden skewer toothpick leaning out top-right with green stuffed olive
    d.line([(322, 178), (378, 76)], fill=(214, 168, 102), width=11)
    d.ellipse([332, 76, 388, 128], fill=(116, 166, 68))
    _c(d, 356, 98, 11, (224, 62, 66))

    # Bottom golden bun
    d.rounded_rectangle([88, 344, 424, 422], 32, fill=(230, 158, 66))
    d.rectangle([88, 344, 424, 368], fill=(242, 178, 86))

    # Thick juicy grilled patty
    d.rounded_rectangle([74, 286, 438, 356], 28, fill=(108, 56, 36))
    d.rounded_rectangle([78, 286, 434, 316], 18, fill=(134, 72, 46))

    # Melted golden cheese sheet with ONE big dramatic drip down the LEFT side
    d.polygon([
        (90, 272), (422, 272), (422, 300),
        (292, 300), (242, 326), (206, 300),
        (166, 378), (116, 304), (90, 298),
    ], fill=(255, 208, 42))
    _c(d, 166, 378, 16, (255, 208, 42))
    _c(d, 242, 326, 13, (255, 208, 42))

    # Bright red tomato slices peeking out asymmetrically (bigger on RIGHT)
    d.rounded_rectangle([94, 244, 260, 282], 14, fill=(236, 64, 58))
    d.rounded_rectangle([244, 238, 434, 280], 14, fill=(244, 78, 68))

    # Wavy crispy green lettuce peeking wide left & right
    for lx, ly, rad in (
        (88, 236, 26), (138, 240, 28), (192, 234, 26),
        (248, 242, 28), (308, 236, 26), (366, 240, 28), (422, 234, 24),
    ):
        _c(d, lx, ly, rad, (108, 208, 72))

    # Fluffy golden domed top bun
    d.pieslice([82, 102, 430, 350], 180, 360, fill=(242, 174, 72))
    # Darker toasted rim shadow aligned cleanly inside dome
    d.chord([82, 102, 430, 350], 295, 360, fill=(224, 146, 52))
    d.rounded_rectangle([82, 206, 430, 236], 14, fill=(242, 174, 72))
    # Warm glossy bun highlight top-left
    d.arc([120, 126, 266, 234], 190, 250, fill=(255, 224, 148), width=16)

    # Uneven sesame seeds on top bun
    for sx, sy in (
        (146, 178), (192, 144), (242, 162), (288, 134),
        (322, 166), (222, 194), (366, 186), (178, 200), (280, 192),
    ):
        d.ellipse([sx - 8, sy - 4, sx + 8, sy + 4], fill=(255, 244, 204))


# 12. Snail (animal) - warm orange spiral shell on left, golden body facing RIGHT on dark green leaf
def snail(d, r):
    _sky(d, (170, 156, 228), (232, 214, 248))
    # Soft sun orb upper-right
    _c(d, 424, 96, 42, (255, 238, 178))

    # Big lush curved green leaf ground (sloping gently left to right)
    d.polygon([(0, 398), (186, 384), (382, 392), (512, 424), (512, 512), (0, 512)], fill=(72, 172, 92))
    d.line([(0, 412), (484, 456)], fill=(48, 134, 68), width=9)
    # Dewdrop on leaf far right
    _c(d, 458, 414, 14, (192, 242, 255))
    _c(d, 454, 410, 4, (255, 255, 255))

    # Snail tail + soft plump golden-cream body crawling RIGHT
    body_pts = [(68, 392), (160, 384), (268, 376), (346, 356), (382, 294)]
    _thick_poly_curve(d, body_pts, 64, (250, 214, 132))
    # Tapered tail tip far left
    d.polygon([(38, 412), (98, 366), (108, 416)], fill=(250, 214, 132))
    # Underside soft belly foot
    d.rounded_rectangle([54, 386, 378, 416], 16, fill=(236, 186, 102))

    # Cute tall eye stalks reaching up-right
    d.line([(388, 272), (414, 176)], fill=(242, 198, 114), width=14)
    d.line([(368, 266), (366, 196)], fill=(242, 198, 114), width=13)
    # Shorter front feeler
    d.line([(400, 314), (444, 318)], fill=(242, 198, 114), width=9)
    _c(d, 446, 318, 8, (242, 198, 114))

    # Head circle
    _c(d, 384, 288, 44, (250, 214, 132))
    # Big cute eyes on stalks
    for ex, ey in ((416, 168), (366, 188)):
        _c(d, ex, ey, 22, (255, 255, 255))
        _c(d, ex + 4, ey, 11, INK)
        _c(d, ex + 8, ey - 5, 4, (255, 255, 255))
    # Friendly smile + rosy cheek
    d.arc([376, 290, 420, 322], 20, 155, fill=(134, 82, 42), width=6)
    _c(d, 368, 304, 10, (255, 148, 142))

    # Huge warm coral-orange spiral shell resting on left-back
    sx, sy = 200, 274
    _c(d, sx, sy, 122, (238, 112, 54))
    _c(d, sx, sy, 104, (248, 142, 72))
    # Continuous smooth Archimedean spiral (cream highlight shadow + rich terracotta spiral)
    sp_pts = []
    for i in range(44):
        th = i * 0.34
        rad = 4.0 + i * 2.15
        sp_pts.append((sx + rad * math.cos(th), sy + rad * math.sin(th)))
    _thick_poly_curve(d, sp_pts, 14, (176, 66, 32))
    _thick_poly_curve(d, [(x + 4, y - 4) for x, y in sp_pts[8:38]], 5, (255, 218, 142))
    # Glossy shell rim highlight
    d.arc([sx - 98, sy - 98, sx + 98, sy + 98], 205, 250, fill=(255, 216, 178), width=11)


# Kompatibel mit pixelcut_scenes2.SCENES2: (key, fn, jokes, category)
SCENES_NEW = [
    ("banana", banana, ["Already peeling myself out of bed", "My energy bar on Monday"], "a fruit"),
    ("duck", duck, ["Calm above water, paddling fast below", "Me gliding into the weekend"], "an animal"),
    ("teapot", teapot, ["Steaming quietly until Friday", "Spilling zero secrets today"], "a household item"),
    ("helicopter", helicopter, ["Me hovering over the snack table", "Quick exit from small talk"], "a vehicle"),
    ("flamingo", flamingo, ["Balancing my budget on one leg", "Standing tall before coffee"], "an animal"),
    ("camera", camera, ["Wait, don't blink yet", "Capturing my one good angle"], "a household item"),
    ("avocado", avocado, ["Not ripe, not ripe, too late", "Premium toast upgrade loading"], "food"),
    ("elephant", elephant, ["Cooling off after one meeting", "Remembering why I opened the fridge"], "an animal"),
    ("bicycle", bicycle, ["Pedaling straight toward the weekend", "No traffic, just flowers"], "a vehicle"),
    ("saxophone", saxophone, ["Smooth mood, loud thoughts", "Neighbors asked for an encore (maybe)"], "a musical instrument"),
    ("burger", burger, ["Diet starts right after this bite", "Stacked higher than my to-do list"], "food"),
    ("snail", snail, ["My Monday morning speed", "Slow progress still reaches the leaf"], "an animal"),
]

CATEGORY_NEW = {x[0]: x[3] for x in SCENES_NEW}

# Englische Anzeigenamen (fuer pixelcut_glow.NAME) und kurze Loesungsworte (<= 3 Woerter)
NAME_NEW = {
    "banana": "A BANANA",
    "duck": "A DUCK",
    "teapot": "A TEAPOT",
    "helicopter": "A HELICOPTER",
    "flamingo": "A FLAMINGO",
    "camera": "A CAMERA",
    "avocado": "AN AVOCADO",
    "elephant": "AN ELEPHANT",
    "bicycle": "A BICYCLE",
    "saxophone": "A SAXOPHONE",
    "burger": "A BURGER",
    "snail": "A SNAIL",
}

SOLUTION_NEW = {
    "banana": "BANANA",
    "duck": "DUCK",
    "teapot": "TEAPOT",
    "helicopter": "HELICOPTER",
    "flamingo": "FLAMINGO",
    "camera": "CAMERA",
    "avocado": "AVOCADO",
    "elephant": "ELEPHANT",
    "bicycle": "BICYCLE",
    "saxophone": "SAXOPHONE",
    "burger": "BURGER",
    "snail": "SNAIL",
}
