"""The pictures asked for each vehicle, from the delivered files. python gallery.py OUT [number ...]"""
import subprocess, sys
OUT = sys.argv[1]
ID = next((a[5:] for a in sys.argv if a.startswith("--id=")), "caure_lume")  # python gallery.py OUT --id=NAME 01 02
sys.argv = [a for a in sys.argv if not a.startswith("--id=")]
SUN = ["--sky", "wide_street_01_2k,340", "--size", "1400,840", "--n", "26"]
IN = ["--sky", "wide_street_01_2k,340", "--size", "1400,840", "--n", "40", "--cabin", "Terracotta"]
SHOTS = {
    "01_front": (["front34", *SUN, "--lamps", "drl"]), "02_rear": (["rear34", *SUN]), "03_profile": (["profile", *SUN]),
    "05_headlamp": (["lampclose", *SUN, "--lamps", "low,drl", "--light", ".6"]), "06_wheel": (["wheelclose", *SUN]),
    "07_from_back_seat": (["backseat", *IN, "--light", "2.0", "--exposure", "1.7", "--power", ".35"]), "08_from_open_door": (["dooropen", *IN, "--exposure", ".9", "--open", "door_fl=1"]),
    "09_all_open": (["allopen", *SUN, "--open", "all=1", "--cabin", "Terracotta"]), "10_all_open_rear": (["allopenrear", *SUN, "--open", "all=1", "--cabin", "Terracotta", "--exposure", ".5"]),
    "11_people": (["seated:3.6,1.35,.1,.35,.82,-.12,50", *IN, "--exposure", ".9", "--open", "door_fl=1,door_rl=1", "--people", "driver=m,front=f,rear_l=f,rear_r=c"]),
    "13_night": (["rear34", "--sky", "qwantani_dusk_2,200", "--size", "1400,840", "--n", "40", "--light", ".10", "--lamps", "tail,brake,turn_l,plate,cabin,low", "--exposure", "1.2", "--power", ".22"]),
}
for name in sys.argv[2:] or SHOTS:
    key = next(k for k in SHOTS if k.startswith(name[:2]))
    args = SHOTS[key]
    r = subprocess.run([sys.executable, "picture.py", f"{OUT}/{key}", *args, "--id", ID], capture_output=True, text=True)
    bad = [l for l in (r.stdout + r.stderr).splitlines() if "Error" in l]
    print(key, bad or "ok", flush=True)
