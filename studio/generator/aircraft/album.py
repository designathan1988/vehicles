"""All pictures of an aircraft for pictures/<id>/. python album.py ID [name ...] [--n samples] [--size w,h]"""
import os, sys
import photo
import picture
import paths

DAY, DUSK = "kloofendal_48d_partly_cloudy_puresky", "qwantani_dusk_2"
LIT = "low,high,drl,tail,beacon,cabin"
# name: (camera, {option: value})
ALBUM = dict(
    jacana_tapajos=dict(
        look=dict(paint=".74,.75,.75", flake=".03", cabin="atlantic"),
        front34=("30,4.5,38,0,3.6,2,48", {}), rear34=("33,9,-37,0,4.0,-2,46", {}), profile=("64,4,0,0,5.2,0,58", {}), nose=("8.5,4.0,25.5,0,3.7,16,50", dict(people="driver=m,front=f")), engine=("10,2.7,12.8,5.3,2,6,45", {}), wheels=("8.6,1.3,-5.6,2.7,1.6,1.5,45", {}),
        open=("16,6.4,26,.4,3.3,8,44", dict(open="door_l1=1,door_l2=1,exit_l=1,flap_l1=1,flap_l2=1,flap_r1=1,flap_r2=1,rudder=.6,elevator_l=.6,elevator_r=.6")), open_right=("-17,6.0,20,0,3.0,3,42", dict(open="door_r1=1,door_r2=1,cargo_f=1,cargo_r=1,flap_l1=1,flap_l2=1,flap_r1=1,flap_r2=1,gear_door_l=1,gear_door_r=1")),
        interior=("0,4.62,-9.8,0,3.95,2,20", dict(lamps="cabin", exposure="2.6", power="2.5", people="21=m,24=f,33=f,46=m,51=c,40=m")), seats=("-.05,4.35,3.4,1.5,3.70,1.4,22", dict(lamps="cabin", exposure="2.6", power="2.5")), cockpit=("0,4.98,14.70,0,4.22,16.4,17", dict(exposure="2.6", power=".35", lamps="cabin")),
        gear_up=("44,2.6,34,0,4.2,-1,44", dict(open="gear_nose=1,gear_l=1,gear_r=1,gear_door_nose_l=1,gear_door_nose_r=1")), night=("24,6.5,44,0,4.2,0,40", dict(sky=DUSK + ",150", light=".10", lamps=LIT, power="4")), night_rear=("30,8,-42,0,4.4,0,42", dict(sky=DUSK + ",150", light=".10", lamps=LIT, power="4"))),
    jacana_sanhaco=dict(
        look=dict(paint=".74,.75,.75", flake=".03", cabin="sand"),
        front34=("7.4,1.9,8.6,0,1.45,.2,48", {}), rear34=("7.4,2.6,-9.0,0,1.5,-.4,48", {}), profile=("15,1.7,0,0,1.55,0,58", {}), nose=("2.2,1.7,5.2,0,1.4,2.6,45", dict(people="driver=m,front=f")), wheels=("3.4,.5,-3.8,.2,.95,-.5,34", {}), flank=("4.6,1.2,-3.4,.2,1.35,-.8,36", {}),
        open=("5.4,2.2,4.2,.2,1.4,.2,38", dict(open="door_l1=1,door_l2=1,door_r1=1,door_r2=1,cargo_l=1,oil_door=1,flap_l=1,flap_r=1,rudder=.6,elevator_l=.6,elevator_r=.6")), interior=("0,1.98,-.52,0,1.62,1.5,18", dict(exposure="2.6", power="1.0", lamps="cabin")), panel=("0,1.93,.62,0,1.60,1.55,20", dict(exposure="2.4", power=".35", lamps="cabin")), door=("2.7,1.8,1.9,.15,1.42,.55,34", dict(open="door_l1=1,door_l2=1", exposure=".6", people="driver=m,rear_r=f")),
        gear_up=("6.4,.9,-6.6,0,1.4,0,48", dict(open="gear_nose=1,gear_l=1,gear_r=1,gear_door_nose_l=1,gear_door_nose_r=1")), gear_moves=("4.2,.55,-2.6,.1,.9,-.4,34", dict(open="gear_nose=.5,gear_l=.45,gear_r=.45,gear_door_l=1,gear_door_r=1")), night=("7.4,1.9,8.6,0,1.45,.2,48", dict(sky=DUSK + ",150", light=".10", lamps=LIT, power="1.6"))),
    tapera_guainumbi=dict(
        look=dict(paint=".42,.030,.014", flake=".35", cabin="sand"),
        front34=("6.6,1.9,9.6,0,1.45,1.2,44", {}), rear34=("7.2,2.6,-8.4,0,1.5,.0,46", {}), profile=("14,1.7,.6,0,1.6,.6,50", {}), nose=("2.0,1.6,6.6,0,1.3,3.1,40", dict(people="driver=m,front=f,rear_c=m")), hub=("2.2,3.6,4.4,0,2.65,1.8,40", {}),
        open=("5.2,2.4,6.2,.2,1.35,1.8,40", dict(open="door_l1=1,door_l2=1,door_r1=1,door_r2=1,cargo_l=1,cargo_r=1,engine_door_l=1,engine_door_r=1")), interior=("0,1.92,1.72,0,1.45,3.4,17", dict(exposure="2.4", power=".5", lamps="cabin")), panel=("0,1.86,2.62,0,1.33,3.5,20", dict(exposure="2.2", power=".35", lamps="cabin")), door=("3.0,1.75,3.6,.15,1.30,2.55,34", dict(open="door_l1=1,door_l2=1", exposure=".5", people="driver=m,rear_r=f")),
        rear_right=("-6.4,2.4,-7.6,0,1.55,-.6,46", {}), under=("2.2,.45,6.2,0,.9,2.6,38", {}), night=("6.6,1.9,9.6,0,1.45,1.2,44", dict(sky=DUSK + ",150", light=".10", lamps=LIT, power="1.6"))))


def main():
    args = sys.argv[1:]
    size, n = "1200,720", "24"
    if "--size" in args:
        i = args.index("--size"); size = args[i + 1]; del args[i:i + 2]
    if "--n" in args:
        i = args.index("--n"); n = args[i + 1]; del args[i:i + 2]
    vid, names = args[0], args[1:]
    book = ALBUM[vid]
    out = paths.PROJECT + (f"pictures/{vid}/" if size == "1200,720" else f"studio/work/shots/{vid}/")
    os.makedirs(out, exist_ok=True)
    for name in names or [k for k in book if k != "look"]:
        cam, k = book[name]
        k = dict(dict(sky=DAY + ",40", size=size, n=n), **book["look"], **k) if "sky" not in k else dict(dict(size=size, n=n), **book["look"], **k)
        sys.argv = ["photo.py", out + "x", f"{name}:{cam}", "--id", vid] + [str(w) for a, b in k.items() for w in ("--" + a, b)]
        picture.main()
        os.replace(f"{out}x_{name}.png", f"{out}{name}.png")
        print("picture", name, flush=True)


if __name__ == "__main__":
    main()
