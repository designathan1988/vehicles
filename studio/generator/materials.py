"""The shared textures and materials.json. python materials.py OUT_DIR"""
import paths
import json, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

SRC = paths.SOURCES + "acg/"
BOLD, SANS, MONO = ("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf")
font = lambda f, s: ImageFont.truetype(f, s)

# name of the piece while it is built -> (material of the contract, linear colour, roughness share)
MAP = dict(
    paint=("paint", (1, 1, 1)), glass_front=("glass_front", (1, 1, 1)), glass_side=("glass_side", (1, 1, 1)), glass_lamp=("glass_lamp", (1, 1, 1)), gloss_black=("gloss_black", (.010, .010, .011)),
    chrome=("chrome", (.78, .79, .80)), plastic=("plastic", (.022, .022, .023)), rubber=("rubber", (.018, .018, .018)), tyre=("tyre", (.020, .020, .021)), rim=("rim", (1, 1, 1)), brake=("brake", (.42, .41, .40)),
    metal=("metal", (.40, .40, .41)), fabric=("fabric", (1, 1, 1)), leather=("leather", (1, 1, 1)), carpet=("carpet", (.026, .026, .028)), dash=("dash", (1, 1, 1)), screen=("screen", (1, 1, 1)), mirror=("mirror", (.86, .88, .90)), plate=("plate", (1, 1, 1)),
    metal_dark=("metal", (.050, .052, .055)), bottle=("plastic", (.62, .61, .55)), lamp_turn_none=("plastic", (.72, .46, .02)), lamp_brake_none=("plastic", (.45, .015, .012)), lamp_blue_none=("plastic", (.015, .10, .45)),
    dash_pad=("plastic", (.019, .019, .020)), headliner=("plastic", (.42, .41, .39)), trim_light=("plastic", (.36, .35, .335)), belt=("rubber", (.022, .022, .023)), mat=("carpet", (.016, .016, .017)), mesh=("plastic", (.008, .008, .008)), brake_paint=("gloss_black", (.36, .020, .016)))

LAMP = dict(lamp_low=((1.0, .96, .90), 40), lamp_high=((1.0, .97, .92), 60), lamp_drl=((.93, .97, 1.0), 12), lamp_position=((1.0, .95, .88), 4), lamp_tail=((1.0, .020, .012), 5), lamp_brake=((1.0, .025, .015), 16), lamp_turn_l=((1.0, .36, .02), 14), lamp_turn_r=((1.0, .36, .02), 14),
            lamp_reverse=((1.0, .97, .92), 10), lamp_fog=((1.0, .022, .014), 18), lamp_plate=((1.0, .95, .86), 3), lamp_cabin=((1.0, .88, .70), 6), lamp_beacon=((.05, .18, 1.0), 40))
LENS = dict(lamp_low=(.72, .75, .78), lamp_high=(.72, .75, .78), lamp_drl=(.80, .82, .84), lamp_position=(.8, .8, .8), lamp_tail=(.30, .006, .006), lamp_brake=(.36, .008, .008), lamp_turn_l=(.75, .22, .012), lamp_turn_r=(.75, .22, .012), lamp_reverse=(.78, .78, .78), lamp_fog=(.36, .008, .008), lamp_plate=(.8, .8, .8), lamp_cabin=(.75, .74, .70), lamp_beacon=(.03, .08, .45))

TABLE = dict(paint=dict(roughness=.34, metallic=.0, coat=1.0, coat_roughness=.03), paint_roof=dict(roughness=.34, metallic=.0, coat=1.0, coat_roughness=.03), glass_front=dict(tint=(.86, .92, .90), through=.72, roughness=.02), glass_side=dict(tint=(.62, .68, .66), through=.42, roughness=.02),
             glass_lamp=dict(tint=(.96, .98, 1.0), through=.90, roughness=.02), gloss_black=dict(roughness=.12, metallic=0, coat=.6, coat_roughness=.03), chrome=dict(roughness=.07, metallic=1), plastic=dict(roughness=.62, metallic=0, detail="plastic", tile=.16), rubber=dict(roughness=.78, metallic=0, detail="rubber", tile=.20),
             tyre=dict(roughness=.88, metallic=0, normal="tyre_normal.png", mask="tyre_mask.png"), rim=dict(roughness=.24, metallic=1, coat=.5), brake=dict(roughness=.32, metallic=1), metal=dict(roughness=.42, metallic=1, detail="metal", tile=.30), fabric=dict(roughness=.92, metallic=0, detail="fabric", tile=.18, color=(.060, .062, .068)),
             leather=dict(roughness=.46, metallic=0, detail="leather", tile=.28, color=(.026, .025, .026), thread=(.34, .33, .31)), carpet=dict(roughness=.97, metallic=0, detail="carpet", tile=.22), dash=dict(roughness=.10, metallic=0, picture="dash.png", glow=1.6), screen=dict(roughness=.08, metallic=0, picture="screen.png", glow=1.8),
             mirror=dict(roughness=.02, metallic=1), plate=dict(roughness=.35, metallic=0, picture="plate.png"), sign=dict(roughness=.2, metallic=0, picture="sign.png", glow=2.5), livery=dict(roughness=.35, metallic=0, picture="livery.png"))


def height_to_normal(h, strength):
    dx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * strength
    dy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * strength
    n = np.stack([-dx, dy, np.ones_like(h)], 2)  # OpenGL: green up
    n /= np.linalg.norm(n, axis=2, keepdims=True)
    return Image.fromarray(np.uint8(np.clip(n * 127.5 + 127.5, 0, 255)))


def details(out):
    """Tiles: red = colour around a middle of one half, green = roughness around one half. The normal goes in its own file."""
    for name, src, contrast in (("leather", "Leather037", 1.0), ("fabric", "Fabric061", 1.0), ("carpet", "Carpet012", 1.0), ("plastic", "Plastic012A", 1.0), ("rubber", "Rubber004", 1.0), ("metal", "Metal009", .8)):
        base = SRC + f"{src}/{src}_1K-JPG_"
        col = np.asarray(Image.open(base + "Color.jpg").convert("L"), float) / 255
        rough = np.asarray(Image.open(base + "Roughness.jpg").convert("L"), float) / 255
        d = np.clip(.5 * (1 + contrast * (col / max(col.mean(), 1e-3) - 1)), 0, 1)
        g = np.clip(.5 * rough / max(rough.mean(), 1e-3), 0, 1)
        Image.fromarray(np.uint8(np.stack([d, g, np.full_like(d, .5)], 2) * 255)).resize((1024, 1024)).save(f"{out}/{name}_detail.jpg", quality=92)
        Image.open(base + "NormalGL.jpg").convert("RGB").resize((1024, 1024)).save(f"{out}/{name}_normal.jpg", quality=94)


def tyre(out):
    """Two turns of this picture go around the tyre; from top to bottom it runs from the outer bead over the tread to the inner bead."""
    from wheels import tyre as build
    p, n, t, uv = build(.3184, .205, .2159, 8, 3)
    r, x = np.hypot(p[:, 1], p[:, 2]), p[:, 0]
    edge = lambda sign: uv[(r > .3184 - .0125) & (x * sign > 0), 1]
    v0, v1 = edge(1).min(), edge(-1).max()
    W, H = 2048, 1024
    im = Image.new("L", (W, H), 90)
    d = ImageDraw.Draw(im)
    y0, y1 = v0 * H, v1 * H
    # tread: slanted sipes and shoulder blocks, 26 to the picture
    d.rectangle([0, y0, W, y1], fill=150)
    pitch, mid = W / 26, (y0 + y1) / 2
    for k in range(-1, 27):
        x0 = k * pitch
        for side in (1, -1):
            a, b = (y0, y0 + (y1 - y0) * .22) if side > 0 else (y1, y1 - (y1 - y0) * .22)
            d.line([(x0, a), (x0 + pitch * .28, b)], fill=20, width=9)
            d.line([(x0 + pitch * .5, a), (x0 + pitch * .66, a + (b - a) * .7)], fill=70, width=4)
            c0, c1 = mid + side * (y1 - y0) * .03, mid + side * (y1 - y0) * .22
            d.line([(x0 + pitch * .15, c0), (x0 + pitch * .55, c1)], fill=30, width=7)
            d.line([(x0 + pitch * .62, c0), (x0 + pitch * .92, c1)], fill=80, width=3)
    # sidewalls: rings, fine ribs and the maker's words
    for lo, hi, flip in ((0, y0, False), (y1, H, True)):
        band = Image.new("L", (W, int(hi - lo) + 1), 90)
        b = ImageDraw.Draw(band)
        h = band.height
        for q, w, c in ((.10, 6, 140), (.26, 3, 120), (.80, 4, 130), (.93, 5, 60)):
            b.line([(0, q * h), (W, q * h)], fill=c, width=w)
        for k in range(0, W, 9):
            b.line([(k, h * .82), (k, h * .91)], fill=115, width=3)
        words = Image.new("L", (W, int(h * .50)), 0)
        w = ImageDraw.Draw(words)
        s = int(h * .30)
        w.text((W * .05, h * .08), "CAURÉ  ROTA 17", font=font(BOLD, s), fill=255)
        w.text((W * .60, h * .13), "205/50 R17 93V", font=font(BOLD, int(s * .66)), fill=255)
        words = words.transpose(Image.FLIP_LEFT_RIGHT).transpose(Image.FLIP_TOP_BOTTOM)
        band.paste(165, (0, int(h * .29)), words)
        im.paste(band.transpose(Image.FLIP_TOP_BOTTOM) if flip else band, (0, int(lo)))
    hmap = np.asarray(im.filter(ImageFilter.GaussianBlur(1.3)), float) / 255
    height_to_normal(hmap, 5.0).save(f"{out}/tyre_normal.png")
    dark = np.clip(.35 + hmap * 1.1, 0, 1)
    Image.fromarray(np.uint8(np.stack([dark, np.where((np.arange(H)[:, None] > y0) & (np.arange(H)[:, None] < y1), 1.0, 0.0) * np.ones((H, W)), dark], 2) * 255)).resize((1024, 512)).save(f"{out}/tyre_mask.png")


def dash(out):
    W, H = 1500, 560
    im = Image.new("RGB", (W, H), (5, 7, 10))
    d = ImageDraw.Draw(im)
    def dial(cx, cy, r, top, step, labels, unit_, red=None):
        d.ellipse([cx - r - 14, cy - r - 14, cx + r + 14, cy + r + 14], outline=(28, 60, 84), width=3)
        for a in np.arange(-125, 125.1, 250 / (labels[-1] / step)):
            v = (a + 125) / 250 * labels[-1]
            big = any(abs(v - q) < 1e-6 for q in labels)
            t = np.radians(a)
            r0 = r * (.86 if big else .92)
            c = (235, 60, 40) if red and v >= red - 1e-6 else (230, 238, 245) if big else (120, 140, 155)
            d.line([(cx + r0 * np.sin(t), cy - r0 * np.cos(t)), (cx + r * np.sin(t), cy - r * np.cos(t))], fill=c, width=6 if big else 3)
        for q in labels:
            t = np.radians(q / labels[-1] * 250 - 125)
            d.text((cx + r * .70 * np.sin(t), cy - r * .70 * np.cos(t)), str(q), font=font(BOLD, 30), fill=(225, 233, 240), anchor="mm")
        d.text((cx, cy + r * .56), unit_, font=font(SANS, 26), fill=(130, 150, 165), anchor="mm")
    cy = H * (.5 + .004 / .112)
    dial(W * .2, cy, 205, 200, 5, [0, 20, 40, 60, 80, 100, 120, 140, 160, 180, 200], "km/h")
    dial(W * .8, cy, 205, 8, .25, [0, 1, 2, 3, 4, 5, 6, 7, 8], "x1000 rpm", 6.5)
    d.rounded_rectangle([W * .37, 70, W * .63, H - 60], 26, outline=(30, 66, 92), width=3)
    d.text((W * .5, 130), "14:32", font=font(BOLD, 52), fill=(230, 238, 245), anchor="mm")
    d.text((W * .5, 200), "24 °C", font=font(SANS, 34), fill=(140, 165, 185), anchor="mm")
    car = [(-70, 26), (-66, 4), (-34, -4), (-14, -26), (32, -26), (56, -4), (72, 2), (72, 26)]
    d.line([(W * .5 + x, 290 + y) for x, y in car + car[:1]], fill=(60, 170, 225), width=5, joint="curve")
    d.text((W * .5, 368), "012 847 km", font=font(BOLD, 32), fill=(215, 225, 232), anchor="mm")
    for k in range(8):
        d.rounded_rectangle([W * .5 - 118 + k * 30, 420, W * .5 - 94 + k * 30, 446], 5, fill=(60, 190, 130) if k < 5 else (26, 44, 40))
    d.rectangle([W * .5 - 30, H - 18, W * .5 + 30, H], fill=(255, 46, 24))
    im.save(f"{out}/dash.png")


def screen(out):
    W, H = 1240, 720
    im = Image.new("RGB", (W, H), (12, 16, 22))
    d = ImageDraw.Draw(im)
    d.rectangle([110, 0, 820, H], fill=(24, 32, 42))
    rng = np.random.default_rng(4)
    for k in range(9):
        y = 40 + k * 84 + rng.integers(-14, 14)
        d.line([(110, y), (820, y + rng.integers(-60, 60))], fill=(46, 58, 72), width=int(rng.choice([6, 10, 16])))
    for k in range(9):
        x = 130 + k * 84 + rng.integers(-14, 14)
        d.line([(x, 0), (x + rng.integers(-90, 90), H)], fill=(46, 58, 72), width=int(rng.choice([6, 10])))
    d.polygon([(560, 0), (820, 0), (820, 210), (700, 170)], fill=(22, 52, 44))
    d.polygon([(110, 520), (330, 600), (420, 720), (110, 720)], fill=(18, 44, 66))
    way = [(420, 720), (440, 560), (470, 430), (590, 360), (610, 220), (700, 90), (740, 0)]
    from forms import curve
    w = [tuple(p) for p in curve(way, 12)]
    d.line(w, fill=(20, 90, 170), width=26, joint="curve")
    d.line(w, fill=(70, 170, 255), width=16, joint="curve")
    d.polygon([(470, 396), (500, 470), (470, 452), (440, 470)], fill=(250, 252, 255))
    for k, c in enumerate(((66, 170, 255), (90, 205, 130), (250, 170, 60), (150, 165, 180), (150, 165, 180))):
        d.rounded_rectangle([26, 40 + k * 132, 86, 100 + k * 132], 16, fill=c if k == 0 else (28, 36, 46), outline=c, width=3)
    d.rounded_rectangle([850, 30, W - 30, 330], 22, fill=(22, 29, 38))
    d.text((880, 60), "Rota do Cais", font=font(BOLD, 34), fill=(235, 242, 248))
    d.text((880, 112), "12 min  ·  6,4 km", font=font(SANS, 28), fill=(150, 170, 188))
    d.line([(890, 210), (890, 280)], fill=(70, 170, 255), width=12)
    d.polygon([(890, 175), (868, 214), (912, 214)], fill=(70, 170, 255))
    d.text((940, 200), "350 m", font=font(BOLD, 44), fill=(235, 242, 248))
    d.text((940, 262), "Av. das Palmeiras", font=font(SANS, 24), fill=(150, 170, 188))
    d.rounded_rectangle([850, 360, W - 30, 690], 22, fill=(22, 29, 38))
    for k in range(5):
        d.ellipse([880 + k * 13, 392 + k * 10, 1010 - k * 13, 522 - k * 10], fill=(40 + k * 36, 70 + k * 18, 130 + k * 10))
    d.text((1036, 400), "Rádio Maré", font=font(BOLD, 28), fill=(235, 242, 248))
    d.text((1036, 446), "98,3 FM", font=font(SANS, 26), fill=(150, 170, 188))
    d.line([(880, 566), (W - 60, 566)], fill=(52, 64, 78), width=8)
    d.line([(880, 566), (1040, 566)], fill=(70, 170, 255), width=8)
    for x, s in ((940, -1), (1030, 0), (1120, 1)):
        d.polygon([(x - 14, 610), (x - 14, 654), (x + 20, 632)] if s >= 0 else [(x + 14, 610), (x + 14, 654), (x - 20, 632)], fill=(225, 233, 240))
    im.save(f"{out}/screen.png")


def plate(out):
    """Upper half: the blank plate. Lower half: 36 signs in two rows, 18 to a row; the shader or the page lays seven of them."""
    W, H = 1440, 468
    im = Image.new("RGB", (W, H * 2), (238, 239, 238))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([5, 5, W - 6, H - 6], 34, outline=(18, 18, 20), width=9)
    d.rounded_rectangle([5, 5, W - 6, 118], 34, fill=(16, 52, 134))
    d.rectangle([5, 80, W - 6, 118], fill=(16, 52, 134))
    d.text((W / 2, 63), "BRASIL", font=font(BOLD, 74), fill=(245, 246, 248), anchor="mm")
    d.rectangle([W - 176, 26, W - 56, 102], fill=(0, 140, 62))
    d.polygon([(W - 166, 64), (W - 116, 34), (W - 66, 64), (W - 116, 94)], fill=(252, 210, 22))
    d.ellipse([W - 136, 44, W - 96, 84], fill=(18, 48, 124))
    d.rectangle([0, H, W, H * 2], fill=(238, 239, 238))
    for k, c in enumerate("ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789"):
        x, y = (k % 18 + .5) * W / 18, H + (k // 18 + .5) * H / 2
        t = Image.new("L", (300, 300), 0)
        ImageDraw.Draw(t).text((150, 150), c, font=font(MONO, 250), fill=255, anchor="mm")
        t = t.crop(t.getbbox())
        cw = min(int(t.width * 200 / t.height * .82), 72)
        t = t.resize((max(cw, 18), 200), Image.LANCZOS)
        im.paste((14, 14, 16), (int(x - t.width / 2), int(y - 100)), t)
    im.save(f"{out}/plate.png")


def noises(out):
    rng = np.random.default_rng(7)
    n = 256
    cell = rng.normal(size=(n, n, 2)) * .16
    v = np.dstack([cell, np.ones((n, n))])
    v /= np.linalg.norm(v, axis=2, keepdims=True)
    Image.fromarray(np.uint8(v * 127.5 + 127.5)).save(f"{out}/flakes_normal.png")
    # dirt: tiled cloud noise
    f = np.fft.fft2(rng.normal(size=(512, 512)))
    k = np.hypot(*np.meshgrid(np.fft.fftfreq(512) * 512, np.fft.fftfreq(512) * 512))
    c = np.real(np.fft.ifft2(f / np.maximum(k, 2) ** 1.25))
    c = (c - c.min()) / np.ptp(c)
    s = np.real(np.fft.ifft2(np.fft.fft2(rng.normal(size=(512, 512))) / np.maximum(k, 20) ** .8))
    s = (s - s.min()) / np.ptp(s)
    Image.fromarray(np.uint8(np.dstack([c, s, c * s]) * 255)).save(f"{out}/dirt.png")
    # drops: height of beads, tiled
    W = 512
    h = np.zeros((W, W))
    yy, xx = np.mgrid[0:W, 0:W]
    for _ in range(420):
        x, y, r = rng.integers(0, W), rng.integers(0, W), rng.uniform(2.5, 11) ** 1.0
        dx, dy = (xx - x + W / 2) % W - W / 2, (yy - y + W / 2) % W - W / 2
        q = 1 - (dx ** 2 + (dy * rng.uniform(.75, 1)) ** 2) / r ** 2
        h = np.maximum(h, np.sqrt(np.maximum(q, 0)) * r / 11)
    nn = np.asarray(height_to_normal(h, 5.0)).copy()
    Image.fromarray(np.dstack([nn, np.uint8(np.clip(h * 3, 0, 1) * 255)])).save(f"{out}/drops_normal.png")


def book(out):
    j = dict(units="linear colours; tile in metres", about="Every texture is shared by all vehicles. *_detail: red is colour and green is roughness, both around one half. *_normal: OpenGL.",
             vertex=dict(COLOR_0="rgb = colour of the piece, multiplied by the material's; a = ambient occlusion", TEXCOORD_0="metres (tiles), or 0 to 1 (pictures)", TEXCOORD_1="x = 1 where the ribbon is a seam of thread"), materials={}, textures=dict(flakes="flakes_normal.png", dirt="dirt.png", drops="drops_normal.png"))
    for k, v in TABLE.items():
        e = dict(v)
        if "detail" in e:
            e["normal"], e["detail"] = e["detail"] + "_normal.jpg", e["detail"] + "_detail.jpg"
        j["materials"][k] = {a: list(b) if isinstance(b, tuple) else b for a, b in e.items()}
    for k, (c, power) in LAMP.items():
        j["materials"][k] = dict(color=list(LENS[k]), emission=list(c), power=power, roughness=.12, metallic=0, coat=1.0, coat_roughness=.02)
    json.dump(j, open(f"{out}/materials.json", "w"), indent=1)


if __name__ == "__main__":
    out = sys.argv[1]
    os.makedirs(out, exist_ok=True)
    for f in (details, tyre, dash, screen, plate, noises, book):
        f(out)
    print({f: os.path.getsize(os.path.join(out, f)) // 1024 for f in sorted(os.listdir(out))})
