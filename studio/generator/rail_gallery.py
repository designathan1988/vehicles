"""The pictures of the vehicles on rails, into pictures/<id>/. python rail_gallery.py ID ... [--part day,car,open,night] [--test]"""
import paths
import os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
QUEUE = os.environ.get("VEHICLE_QUEUE", "").split()  # a command that waits for its turn, put before every picture job
SKY, DUSK = "wide_street_01_1k,0", "qwantani_dusk_2_1k,150"
METRO, TRAIN = "metro_cab@0+metro_middle@-18+metro_cab@-36r", "train_cab@0+train_middle@-18+train_cab@-36r"
MM, TM = "metro_middle@0+metro_cab@18+metro_cab@-18r", "train_middle@0+train_cab@18+train_cab@-18r"
PEOPLE = "--people seat_driver=m:cabDrive,"
SHOTS = {  # id: {scene: (cars, views, options)}; one scene is one job
    "metro_cab": dict(day=(METRO, "front34:6.6,2.3,18.5,0,1.9,3.6,40 profile:27,2.0,0,0,2.0,0,50 nose:3.6,2.3,13,.3,2.1,8,45", ""),
                      car=("metro_cab@0", "rear34:7.5,2.9,-17.5,0,1.9,-3.5,40,0 interior:.15,2.75,-7.6,0,2.2,3,20 seated:.05,2.75,-1.6,-.1,1.9,3.5,20 cockpit:.75,2.55,6.62,-.2,1.95,8.6,16,1.7", "--exposure 1.3 " + PEOPLE + "seat_01=f:chairSit,seat_02=m:chairSit,seat_05=c:chairSit,seat_07=m:chairSit,seat_09=f:chairSit,stand_02=m:idle"),
                      open=("metro_cab@0", "open:7.2,2.7,13.2,0,1.9,2.6,38", "--open all --exposure .4"), night=(METRO, "night:5.6,2.2,17.5,0,1.9,4.0,40 tail:5.6,2.2,-53.5,0,1.9,-40,40", "--lamps low,drl,cabin --rear tail,cabin --night")),
    "metro_middle": dict(day=(MM, "front34:8.5,3.2,15.5,0,1.9,0,38 profile:27,2.0,0,0,2.0,0,50 rear34:8.5,3.2,-15.5,0,1.9,0,38 interior:.15,2.75,-8.2,0,2.2,3,20,1.3", ""),
                         open=("metro_middle@0", "open:7.6,4.4,14.5,0,2.4,1.8,38", "--open all --exposure .4"), night=(MM, "night:8.5,2.4,12,0,1.9,-1,36", "--lamps low,drl,cabin --rear tail,cabin --night")),
    "train_cab": dict(day=(TRAIN, "front34:6.6,2.3,18.5,0,1.9,3.6,40 profile:27,2.0,0,0,2.0,0,50 nose:4.4,2.4,13.6,.2,1.8,6.9,42 rear34:7.5,2.9,-17.5,0,1.9,-3.5,40 interior:0,2.75,-2.9,.2,1.9,1.5,20,1.3 cockpit:.74,2.72,4.16,-.12,2.02,7.6,16,1.7", PEOPLE + "seat_09=m:chairSit,seat_10=f:chairSit,seat_12=m:chairSit,seat_13=c:chairSit,seat_14=f:chairSit,seat_05=m:chairSit"),
                      open=("train_cab@0", "open:7.2,2.7,13.2,0,1.9,2.6,38", "--open all --exposure .4"), night=(TRAIN, "night:5.6,2.2,17.5,0,1.7,4.0,40 tail:5.6,2.2,-53.5,0,1.7,-40,40", "--lamps low,drl,cabin --rear tail,cabin --night")),
    "train_middle": dict(day=(TM, "front34:8.5,3.2,15.5,0,1.9,0,38 profile:27,2.0,0,0,2.0,0,50 rear34:8.5,3.2,-15.5,0,1.9,0,38 interior:0,2.80,-7.6,0,2.2,3,20,1.3", ""),
                         open=("train_middle@0", "open:7.6,4.4,14.5,0,2.4,1.8,38", "--open all --exposure .4"), night=(TM, "night:8.5,2.4,12,0,1.9,-1,36", "--lamps low,drl,cabin --rear tail,cabin --night")),
    "tram": dict(day=("tram@0", "front34:6.4,2.0,17.4,0,1.6,3.6,38 rear34:6.4,2.6,-17.4,0,1.5,-3.6,38 profile:27,1.7,0,0,1.7,0,50 nose:3.6,1.9,12.6,.3,1.5,7.8,42 interior:0,1.95,-5.6,0,1.5,3,18,1.0 cockpit:.66,1.80,6.98,-.15,1.25,8.6,16,1.2", PEOPLE + "seat_01=f:chairSit,seat_09=f:chairSit,seat_10=m:chairSit,seat_14=f:chairSit,seat_15=m:chairSit,seat_12=c:chairSit,stand_03=f:idle"),
                 open=("tram@0", "open:7.0,3.4,14.0,0,1.9,1.8,38", "--open all --exposure .4"), night=("tram@0", "night:5.6,1.9,16.5,0,1.5,3.6,40 tail:5.6,2.0,-16.5,0,1.5,-3.6,40", "--lamps low,drl,cabin,tail,brake,turn_l --night")),
}

if __name__ == "__main__":
    part = sys.argv[sys.argv.index("--part") + 1].split(",") if "--part" in sys.argv else None
    size = ["--size", "700,420", "--n", "10"] if "--test" in sys.argv else ["--size", "1200,720", "--n", "12"]
    for name in [a for a in sys.argv[1:] if a in SHOTS]:
        out = paths.WORK + "shots/" if "--test" in sys.argv else f"{paths.PROJECT}pictures/{name}/"
        os.makedirs(out, exist_ok=True)
        for key, (cars, views, more) in SHOTS[name].items():
            if part and key not in part:
                continue
            files = [f"{out}{v.split(':')[0]}.png" for v in views.split()]
            if "--test" not in sys.argv and "--again" not in sys.argv and all(os.path.exists(f) and os.path.getmtime(f) > os.path.getmtime(f"{paths.VEHICLES}models/{name}/close.glb") for f in files):
                continue  # done already
            opts = more.split()
            night = "--night" in opts
            opts = [o for o in opts if o != "--night"] + (["--sky", DUSK, "--light", ".08", "--exposure", "1.0", "--power", "1.6"] if night else ["--sky", SKY]) + (["--street"] if name == "tram" else [])
            subprocess.run([*QUEUE, sys.executable, HERE + "/rail_picture.py", f"{out}{'test_' + name + '_' if '--test' in sys.argv else ''}", cars, *views.split(), *opts, *size, "--columns", "3"], check=True, stdout=subprocess.DEVNULL)
            print(name, key, flush=True)
