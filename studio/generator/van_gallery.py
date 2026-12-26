"""The pictures of a van. python van_gallery.py NAME [number ...] [--test]"""
import subprocess, sys
import paths
args = [a for a in sys.argv[1:] if a != "--test"]
ID, TEST = args[0], "--test" in sys.argv
OUT = paths.PROJECT + f"pictures/{ID}/" if not TEST else paths.WORK + ID + "_"
Q = ["--size", "1200,720", "--n", "17"] if not TEST else ["--size", "700,420", "--n", "10"]
SUN = ["--sky", "wide_street_01_2k,340", *Q]
SHOTS = {
    "01": ["front34:5.3,1.65,6.7,0,1.12,.10,58", *SUN, "--lamps", "drl"], "02": ["rear34:5.3,1.9,-6.7,0,1.12,-.10,58", *SUN], "03": ["profile:14,1.25,0,0,1.14,0,78", *SUN],
    "04": ["cab:-.02,1.66,.50,.13,1.14,1.72,17", *SUN, "--light", "2.0", "--exposure", "1.6", "--power", ".35", "--hide", "nothing"], "05": ["dooropen:3.0,1.75,.10,.30,1.12,.95,40", *SUN, "--exposure", "1.0", "--open", "door_fl=1"],
    "06": ["allopen:-5.6,2.4,6.0,-.15,1.05,.15,54", *SUN, "--open", "all=1"], "07": ["load:-.9,1.75,-5.4,.05,1.15,-1.2,42", *SUN, "--open", "all=1", "--exposure", "1.1", "--lamps", "cabin", "--power", ".5"],
    "08": ["night:5.3,1.9,-6.7,0,1.12,-.10,58", "--sky", "qwantani_dusk_2,200", *Q, "--light", ".10", "--exposure", "1.2", "--power", ".22", "--lamps", "tail,brake,turn_l,plate,cabin,low,beacon"],
    "09": ["people:3.6,1.75,1.6,.2,1.25,1.0,46", *SUN, "--exposure", ".9", "--open", "door_fl=1", "--people", "driver=m,front=f"], "10": ["lamp:1.9,1.10,4.2,.62,.84,2.3,80", *SUN, "--lamps", "low,drl"],
}
import os
os.makedirs(os.path.dirname(OUT), exist_ok=True)
paint = [] if ID.endswith("carreto") and False else ["--paint", ".76,.77,.76", "--flake", ".05"]
for k in args[1:] or SHOTS:
    r = subprocess.run([sys.executable, "picture.py", OUT + k, *SHOTS[k], *paint, "--id", ID], capture_output=True, text=True)
    print(k, [l for l in (r.stdout + r.stderr).splitlines() if "Error" in l] or "ok", flush=True)
