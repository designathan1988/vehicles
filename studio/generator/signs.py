"""Lit signs and liveries that all vehicles share, and where each one lies in its picture. python signs.py makes ../../vehicles/materials/{sign,livery}.png

In a design:
    from signs import sign_uv, mark, WHITE, quad
    u0, v0, u1, v1 = sign_uv("104 CENTRO")                 # material `sign`: a lit panel, 8 wide by 1 high
    p, n, t, uv = quad(middle, right, up, width, mark("policia"))   # material `livery`: a flat sticker, as wide as asked, its height follows
    Stripes and plain coloured areas in `livery` use the uv WHITE at every corner and take their colour from COLOR_0.
Stickers lie 1.5 mm above the paint. Their picture has holes (alpha), and COLOR_0 multiplies it: white marks take any colour."""
import paths
import numpy as np
from PIL import Image, ImageDraw, ImageFont

BOLD, SLANT = "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf", "/usr/share/fonts/truetype/liberation/LiberationSans-BoldItalic.ttf"
AMBER, COOL, GREEN = (255, 150, 20), (235, 242, 255), (70, 255, 110)
SIGNS = [("104 CENTRO", AMBER), ("215 PRAIA NORTE", AMBER), ("302 TERMINAL SUL", AMBER), ("410 AEROPORTO", AMBER), ("518 UNIVERSIDADE", AMBER), ("FORA DE SERVIÇO", AMBER), ("ESPECIAL", AMBER), ("TAXI", None),
         ("LINHA 1 VERMELHA", COOL), ("LINHA 2 AZUL", COOL), ("ESTAÇÃO CENTRAL", COOL), ("PORTO VELHO", COOL), ("EXPRESSO SERRA", AMBER), ("VLT CAIS", COOL), ("PARE", (255, 40, 25)), ("LIVRE", GREEN)]
ROWS = {name: k for k, (name, _) in enumerate(SIGNS)}
W = 2048
# name: (x, y, wide, high) in points of livery.png, filled by draw()
MARKS = {}
LINES = [  # (name, words, size, font): white words, tinted by COLOR_0
    ("policia", "POLÍCIA", 190, BOLD), ("policia_municipal", "POLÍCIA MUNICIPAL", 120, BOLD), ("190", "190", 190, BOLD),
    ("ambulancia", "AMBULÂNCIA", 170, BOLD), ("ambulancia_mirrored", "AMBULÂNCIA", 170, BOLD), ("resgate", "RESGATE", 150, BOLD), ("192", "192", 190, BOLD),
    ("bombeiros", "BOMBEIROS", 170, BOLD), ("193", "193", 190, BOLD), ("taxi", "TÁXI", 170, BOLD), ("limpeza", "CIDADE LIMPA", 130, BOLD),
    ("entregas", "Jaburu Entregas", 150, SLANT), ("viacao", "Viação Sumaúma", 150, SLANT), ("rodoviario", "Expresso Carcará", 150, SLANT), ("metro", "Metrô Maré", 150, BOLD), ("trem", "Trilhos da Serra", 150, SLANT), ("vlt", "VLT Cais", 150, BOLD),
    ("aerea", "Aracê", 260, SLANT), ("aerea_long", "Aracê Linhas Aéreas", 130, SLANT), ("balsa", "Travessia Boto", 150, SLANT), ("navio", "MARAJOARA STAR", 130, BOLD), ("carga", "TAMBAQUI LINES", 150, BOLD), ("carga_b", "Ipuã", 190, SLANT), ("carga_c", "NORTEMAR", 150, BOLD),
    ("reg_plane", "PP-ZLU", 150, BOLD), ("reg_heli", "PR-ZHB", 150, BOLD), ("frota", "0123456789", 150, BOLD)]


def _signs():
    im = Image.new("RGB", (1024, 2048), (4, 4, 5))
    for k, (words, colour) in enumerate(SIGNS):
        if colour is None:  # a white lit box with black words
            d = ImageDraw.Draw(im)
            d.rectangle([0, k * 128, 1023, k * 128 + 127], fill=(255, 236, 190))
            d.text((512, k * 128 + 66), words, font=ImageFont.truetype(BOLD, 116), fill=(12, 12, 14), anchor="mm")
            continue
        small = Image.new("L", (128, 16), 0)
        size = 15
        while ImageFont.truetype(BOLD, size).getlength(words) > 124:
            size -= 1
        ImageDraw.Draw(small).text((64, 8.5), words, font=ImageFont.truetype(BOLD, size), fill=255, anchor="mm")
        on = np.asarray(small, float) / 255
        dots = np.kron(np.clip(on * 1.5 - .25, 0, 1), np.ones((8, 8)))
        yy, xx = np.mgrid[0:128, 0:1024] % 8 - 3.5
        dot = np.clip(3.9 - np.hypot(xx, yy), 0, 1)
        row = (dots * dot)[..., None] * np.array(colour) + (dot * 7)[..., None] + 3
        im.paste(Image.fromarray(np.uint8(np.clip(row, 0, 255))), (0, k * 128))
    return im


def _shapes(d, S):
    """Marks that are drawn: (name, draws into a box of 200 points)."""
    out = {}
    def put(name, k, f):
        x, y = 10 + (k % 9) * 224, W - 460 + (k // 9) * 224
        f(lambda *q: [(x + a, y + b) for a, b in q], x, y)
        out[name] = (x, y, 200, 200)
    put("shield", 0, lambda P, x, y: (d.polygon(P((100, 4), (186, 34), (180, 118), (100, 196), (20, 118), (14, 34)), fill=(16, 34, 84, 255)), d.polygon(P((100, 22), (168, 46), (163, 110), (100, 172), (37, 110), (32, 46)), fill=(226, 180, 62, 255)),
                                     d.polygon(P((100, 40), (118, 84), (150, 86), (124, 108), (134, 142), (100, 122), (66, 142), (76, 108), (50, 86), (82, 84)), fill=(16, 34, 84, 255))))
    put("heartbeat", 1, lambda P, x, y: (d.ellipse([x + 4, y + 4, x + 196, y + 196], fill=(255, 255, 255, 255)), d.line(P((18, 108), (66, 108), (84, 52), (110, 160), (130, 88), (142, 108), (184, 108)), fill=(0, 0, 0, 0), width=17, joint="curve")))
    put("flame", 2, lambda P, x, y: (d.polygon(P((100, 2), (136, 62), (150, 44), (172, 116), (150, 172), (100, 198), (50, 172), (28, 116), (58, 74), (74, 94)), fill=(230, 60, 20, 255)), d.polygon(P((104, 84), (128, 128), (118, 172), (100, 186), (76, 170), (72, 132)), fill=(255, 196, 60, 255))))
    put("wing", 3, lambda P, x, y: (d.polygon(P((4, 150), (196, 30), (120, 150)), fill=(255, 255, 255, 255)), d.polygon(P((40, 176), (150, 160), (112, 186)), fill=(255, 255, 255, 255))))
    put("leaf", 4, lambda P, x, y: (d.pieslice([x + 10, y - 60, x + 250, y + 190], 90, 180, fill=(255, 255, 255, 255)), d.pieslice([x - 60, y + 10, x + 190, y + 250], 270, 360, fill=(255, 255, 255, 255))))
    put("wave", 5, lambda P, x, y: [d.line([(x + a, y + 60 + k * 44 + 16 * np.sin(a / 200 * 4 * np.pi)) for a in range(6, 196, 4)], fill=(255, 255, 255, 255), width=20, joint="curve") for k in range(3)])
    put("arrow", 6, lambda P, x, y: d.polygon(P((10, 60), (110, 60), (110, 14), (192, 100), (110, 186), (110, 140), (10, 140)), fill=(255, 255, 255, 255)))
    def check(P, x, y):
        for a in range(8):
            for b in range(2):
                if (a + b) % 2 == 0:
                    d.rectangle([x + a * 25, y + 75 + b * 25, x + a * 25 + 24, y + 99 + b * 25], fill=(255, 255, 255, 255))
    put("checker", 7, check)
    out["checker"] = (out["checker"][0], out["checker"][1] + 75, 200, 50)
    def hazard(P, x, y):
        for a in range(-2, 8):
            d.polygon([(min(max(x + a * 40 + q, x), x + 200), y + 70 + r) for q, r in ((0, 60), (20, 60), (50, 0), (30, 0))], fill=(255, 255, 255, 255))
    put("hazard", 8, hazard)
    out["hazard"] = (out["hazard"][0], out["hazard"][1] + 70, 200, 60)
    put("wheelchair", 9, lambda P, x, y: (d.rectangle([x, y, x + 200, y + 200], fill=(20, 80, 170, 255)), d.ellipse([x + 76, y + 18, x + 106, y + 48], fill=(255, 255, 255, 255)), d.line(P((92, 56), (96, 112), (138, 112), (158, 160)), fill=(255, 255, 255, 255), width=16, joint="curve"), d.arc([x + 48, y + 88, x + 134, y + 176], 40, 250, fill=(255, 255, 255, 255), width=13)))
    put("no_smoking", 10, lambda P, x, y: (d.ellipse([x + 6, y + 6, x + 194, y + 194], fill=(255, 255, 255, 255), outline=(200, 20, 20, 255), width=20), d.rectangle([x + 46, y + 92, x + 150, y + 110], fill=(20, 20, 22, 255)), d.line(P((42, 42), (158, 158)), fill=(200, 20, 20, 255), width=16)))
    put("exit", 11, lambda P, x, y: (d.rectangle([x, y + 50, x + 200, y + 150], fill=(0, 130, 60, 255)), d.text((x + 100, y + 101), "SAÍDA", font=ImageFont.truetype(BOLD, 58), fill=(255, 255, 255, 255), anchor="mm")))
    out["exit"] = (out["exit"][0], out["exit"][1] + 50, 200, 100)
    return out


def draw():
    im = Image.new("RGBA", (W, W), (255, 255, 255, 0))
    d = ImageDraw.Draw(im)
    x, y, high = 10, 10, 0
    for name, words, size, face in LINES:
        f = ImageFont.truetype(face, int(size * .76))
        a = f.getbbox(words)
        w, h = a[2] - a[0] + 12, a[3] - a[1] + 12
        if x + w > W - 10:
            x, y, high = 10, y + high + 12, 0
        t = Image.new("RGBA", (w, h), (255, 255, 255, 0))
        ImageDraw.Draw(t).text((6 - a[0], 6 - a[1]), words, font=f, fill=(255, 255, 255, 255))
        im.paste(t.transpose(Image.FLIP_LEFT_RIGHT) if name.endswith("mirrored") else t, (x, y))
        MARKS[name] = (x, y, w, h)
        x, high = x + w + 14, max(high, h)
    assert y + high < W - 470, "the words run into the drawn marks"
    MARKS.update(_shapes(d, 200))
    d.rectangle([W - 60, W - 60, W - 1, W - 1], fill=(255, 255, 255, 255))
    return im


WHITE = (1 - 30 / W, 1 - 30 / W)
_picture = draw()


def sign_uv(name):
    k = ROWS[name]
    return 0.0, k / 16 + .0006, 1.0, (k + 1) / 16 - .0006


def mark(name):
    x, y, w, h = MARKS[name]
    return x / W, y / W, (x + w) / W, (y + h) / W


def quad(middle, right, up, width, box, height=None, across=1, along=1):
    """A flat piece with its picture upright. right: towards the end of the word, up: towards its top; both are made unit. across, along: cells."""
    c, r, u = (np.asarray(v, float) for v in (middle, right, up))
    r, u = r / np.linalg.norm(r), u / np.linalg.norm(u)
    u0, v0, u1, v1 = box
    height = height or width * (v1 - v0) / (u1 - u0) * (.5 if box[0] == 0 and box[2] == 1 else 1)
    s, q = np.meshgrid(np.linspace(0, 1, across + 1), np.linspace(0, 1, along + 1))
    s, q = s.ravel(), q.ravel()
    p = c + r * ((s - .5) * width)[:, None] + u * ((.5 - q) * height)[:, None]
    n = np.tile(np.cross(r, u), (len(p), 1))
    i = np.arange(len(p)).reshape(along + 1, across + 1)
    a, b, e, f = i[:-1, :-1].ravel(), i[:-1, 1:].ravel(), i[1:, 1:].ravel(), i[1:, :-1].ravel()
    return p, n, np.concatenate([np.stack([a, f, e], 1), np.stack([a, e, b], 1)]), np.stack([u0 + (u1 - u0) * s, v0 + (v1 - v0) * q], 1)


if __name__ == "__main__":
    out = paths.VEHICLES + "materials/"
    _signs().save(out + "sign.png")
    _picture.save(out + "livery.png", optimize=True)
    print(sorted(MARKS))
