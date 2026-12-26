"""The pictures of the trucks, from the delivered files. python truck_gallery.py NAME [number ...]"""
import os, subprocess, sys
import paths

NAME = sys.argv[1]
PAINT = dict(tambure_porto=".012,.075,.24", tambure_coletor=".56,.15,.012", tambure_resgate=".42,.012,.010")[NAME]
SIZE = ["--size", "1200,720", "--n", "24"]
SUN = ["--sky", "wide_street_01_2k,340", *SIZE]
NIGHT = ["--sky", "qwantani_dusk_2,200", *SIZE, "--light", ".10", "--exposure", "1.2", "--power", ".22"]
SHOTS = {
    "01_front34": ("front34:6.5,1.7,10.4,0,1.42,.45,53", [*SUN, "--lamps", "drl"]), "02_rear34": ("rear34:6.7,2.3,-10.6,0,1.42,-.45,53", SUN), "03_profile": ("profile:24,1.7,0,0,1.52,0,88", SUN),
    "04_interior": ("interior:.02,2.10,2.52,.10,1.60,3.9,16", [*SUN, "--light", "2.0", "--exposure", "1.6", "--power", ".35", "--cabin", "Earth"]),
    "05_cab": ("cab:3.0,2.35,2.75,.25,1.62,3.45,31", [*SUN, "--open", "door_fl=1", "--exposure", ".7", "--cabin", "Earth"]),
    "06_open": ("open:7.0,3.1,-9.6,-.1,1.40,-1.1,46", [*SUN, "--open", "all=1"]),
    "07_night": ("night:6.0,1.9,-9.4,-.1,1.40,-1.2,50", [*NIGHT, "--lamps", "tail,brake,turn_l,plate,cabin,low,beacon"]),
    "08_night_front": ("nightfront:5.4,1.7,10.2,0,1.42,.9,52", [*NIGHT, "--lamps", "low,drl,position,turn_l,cabin,beacon"]),
    "09_seated": ("seated:3.3,2.35,3.9,.2,1.75,3.2,34", [*SUN, "--open", "door_fl=1", "--exposure", ".6", "--people", "driver=m,front=f"]),
}
SHOTS["02_rear34"], SHOTS["03_profile"] = ((v, SHOTS["01_front34"][1]) for v in (SHOTS["02_rear34"][0], SHOTS["03_profile"][0]))
groups = {}  # pictures in the same light share one call
if NAME == "tambure_coletor":  # the hopper goes up high
    SHOTS["06_open"] = ("open:8.2,3.4,-11.6,0,2.35,-1.7,47", SHOTS["06_open"][1])
for name in sys.argv[2:] or SHOTS:
    key = next(k for k in SHOTS if k.startswith(name[:2]))
    groups.setdefault(tuple(SHOTS[key][1]), []).append(key)
for args, keys in groups.items():
    out = f"{paths.PROJECT}pictures/{NAME}/"
    r = subprocess.run([sys.executable, "picture.py", out + keys[0][:2] + "x", *[SHOTS[k][0] for k in keys], *args, "--id", NAME, "--paint", PAINT, "--flake", ".3"], capture_output=True, text=True)
    for k in keys:
        made = f"{out}{keys[0][:2]}x_{SHOTS[k][0].split(':')[0]}.png"
        if os.path.exists(made):
            os.replace(made, out + k + ".png")
    if os.path.exists(f"{out}{keys[0][:2]}x.jpg"):
        os.remove(f"{out}{keys[0][:2]}x.jpg")
    print(keys, [l for l in (r.stdout + r.stderr).splitlines() if "Error" in l] or "ok", flush=True)
