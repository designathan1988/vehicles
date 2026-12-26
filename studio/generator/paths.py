"""Where things are. Set VEHICLE_WORK, VEHICLE_SOURCES or VEHICLE_SHOTS to keep the big files elsewhere."""
import os
HERE = os.path.dirname(os.path.abspath(__file__))
PROJECT = os.path.dirname(os.path.dirname(HERE)) + "/"
VEHICLES = PROJECT + "vehicles/"              # what goes into the game
REFERENCE = PROJECT + "studio/reference/"     # the numbers of the kit
_at = lambda name, usual: os.path.join(os.environ.get(name, PROJECT + usual), "")
WORK = _at("VEHICLE_WORK", "studio/work")           # files between two steps
SOURCES = _at("VEHICLE_SOURCES", "studio/sources")  # acg/ (ambientCG tiles) and hdri/ (Poly Haven skies)
SHOTS = _at("VEHICLE_SHOTS", "studio/work/shots")
for _d in (WORK, SHOTS):
    os.makedirs(_d, exist_ok=True)
