# How to add a vehicle

A vehicle is one design file in `studio/generator/bodies/`. The generator turns it into the six `.glb` files, the entry in
`vehicles.json` and the page. The Cauré Lume (`bodies/caure_lume.py`) is the example to copy.

## What you need

Python 3.13 with `numpy`, `scipy`, `pillow`, `mapbox-earcut`, `meshoptimizer` and `bpy` (Blender as a module, only for pictures), and `gcc`.
Godot 4.7.2 to check the result.

Work files go to `studio/work/` and downloaded sources are read from `studio/sources/`. To keep them elsewhere, set `VEHICLE_WORK`,
`VEHICLE_SOURCES` and `VEHICLE_SHOTS`. Sources are only needed to make textures again or to take pictures: `acg/` holds the ambientCG tiles
and `hdri/` the Poly Haven skies named in the `licences` of `vehicles.json`. The finished textures already are in `vehicles/materials/`.

## 1. Draw the form

`cage()` returns a control cage: tables of points, each one a line of the body from nose to tail (middle, hood, pillar, belt, shoulder, door,
sill), plus the nose and the tail. The surface is the Catmull-Clark limit of that cage. Units are metres, Y up, +Z ahead, +X left, and only
the left half is drawn.

- Take the sizes, wheel places and seat list from `reference/vehicles.json` of the kit.
- Put two rows close together where an edge must be crisp, and spread them where it must be soft.
- Keep arch flares in mind: `make_reliefs()` adds 11 mm there, so the cage stays that much narrower.

Look at it before anything else:

    python formshot.py clay front34 rear34
    python formshot.py zebra front34 rear34 side front

A stripe that breaks or wobbles is a fault of the form. Correct the cage, not the panel.

## 2. Draw the lines

`lines(belt)` returns the outlines of doors, panes, lamps, hood, tailgate, bumpers and intakes in flat views: side `(z, y)`, plan `(x, z)`,
front and rear `(x, y)`, or unrolled round the waist `(way from the nose, height)`. Each point may carry a corner radius and a sagitta for
the edge that leaves it. An open line keeps what lies to its left. In plan view, limit a line by height, or it also cuts the underside.

Every panel is cut from the one surface, so gaps stay at 4 mm and edges stay round without more work.

## 3. Fill the constants

Below the lines are the hinges, handles, latches, pivots, wipers, plates, lamp guides, seats, dash, screen, wheels, standing places
(`ENTER`), paints, rims and cabins. Move the hip points first; the cabin follows them.

## 4. Build, check, look

    python build.py NAME          # both detailed levels, kept in the work folder
    python sides.py NAME          # surfaces that face the wrong way
    python export.py NAME         # close.glb and near.glb, with occlusion at the corners
    python shade_fit.py NAME      # cleans that occlusion on large faces, in the finished files
    python fleet.py NAME          # medium.glb, far.glb, distant.glb
    python boarding.py NAME       # boarding.glb: 22 movements
    python boarding_check.py NAME # does anyone pass through the bodywork?
    python book.py                # vehicles.json
    python shadow.py NAME         # the soft shadow of the page
    python ../check_vehicles.py ../../vehicles     # the kit's checker; must end with "no fault"
    python picture.py OUT front34 rear34 dooropen --open door_fl=1 --lamps low,drl --people driver=m

`export.py` prints the triangles. The limits are in the kit. If `close` is over, raise the allowed error of hidden materials in `CARE`; if
`near` is over, it raises its own error until it fits, so read the number it prints: above 6 mm it starts to show at 12 metres.

## Trucks

A cab-over truck has its own way through the same tools. `bodies/tambure_porto.py` holds the cab's cage, lines and constants; `truck_parts.py`
builds the cab, the cabin, the chassis and the wheels; `truck_bodies.py` holds what stands on the frame (`KINDS`: box, garbage, fire). A new
body is one more function there and a design file of ten lines, like `bodies/tambure_coletor.py`.

    python truck.py NAME            # both detailed levels, kept in the work folder
    python export.py NAME
    python truck_fleet.py NAME      # medium, far, distant
    python boarding_cab.py NAME     # over two steps, one hand on the rail and one at the pillar
    python book.py
    python truck_gallery.py NAME    # the pictures

## 5. Godot

Copy `vehicles/` into a project and open it once. Then run `python godot_imports.py PROJECT`, which writes the import settings (mipmaps,
compression, no extra levels) back into `vehicles/`. Open `vehicles/demo/demo.tscn` to see every vehicle and `measure.tscn` to measure.

## Motorcycles and bicycles

A two-wheeler is one file in `studio/generator/riding/`: `build(k)` puts every part of `close` and `near` (`k.near` tells which), `fleet(f, level, k)` the three
far levels, and below them are the hip point, the hubs, the paints and the licences. `two_wheels.py` holds the forms (panels from a net, tubes, tyres, chains,
the two-row plate), `moto_parts.py` the controls, mirrors, lamps, pegs and mudguards. The mechanics of the two motorcycles start from ready-made models, read by
the names or numbers of their pieces; put those files in `VEHICLE_SOURCES/donors/<uid>/<uid>.glb`.

    python two_wheels.py NAME            # close, near, medium, far, distant, entry.json; or only some of them
    python mounting.py NAME              # boarding.glb: on and off, from the left, the right leg over the seat
    python two_wheels.py NAME entry      # again, now with the times of the movements
    python book.py && python shadow.py NAME
    python cycle_picture.py OUT front34 bars --id NAME --people driver=m [--clip motoStop] [--steer rad]
    python mount_shot.py NAME enter_driver_m OUT .5,1.6,2.1,2.7,4.3

The fork, the lamp and the front wheel hang from `handlebar`, so the front wheel is told only its roll (`steers` false). `crank` and the pedals of a bicycle move
with `moves: crank`: the roll of the wheels times `ratio`. The pedals rest where the first picture of `bikePedal` has the feet.

## Names

`materials.py` maps the names used while building (`dash_pad`, `belt`, `bottle`...) to the names of the contract. A new surface needs a row
in `MAP` with its contract name and its colour; it needs a new texture only if none of the six tiles fits. Write down the source, licence and
author of anything new in `LICENCES`, in `book.py`.

## In the game

    var library: VehicleLibrary = VehicleLibrary.new()
    var view: VehicleView = VehicleView.new()
    add_child(view)
    view.setup(library, VehicleAppearance.from_seed(library, 42))
    view.pose(place, roll, roll, steer)                       # every frame
    view.lamps(VehicleView.Lamp.LOW | VehicleView.Lamp.TAIL)
    view.open(&"door_fl", 0.5)
    view.set_level(1)

Many at once: `VehicleCrowd.setup(library, id, level, count)`, then `tell()` for each vehicle and `show_all()` once.

A person gets in by playing `enter_driver_m` from `library.boarding(id)` at the vehicle's own place. `vehicles.json` says when the door starts
to open and to close, how long the movement takes and which way the person faces at the start (`faces_deg`, about Y, from +Z).

## On rails

Metro, train and tram are drawn in `rail_metro.py`, `rail_train.py` and `rail_tram.py`: the section of the body, the line of the nose, where doors, windows,
bogies and seats go. `rail_car.py` cuts the body, `rail_dress.py` and `rail_parts.py` fill it.

    python rail_build.py metro_cab metro_middle train_cab train_middle tram   # the five levels and entry.json
    python ../check_transport.py ../../vehicles                               # rail, air and water; must end with "no fault"
    python rail_sides.py tram                                                 # surfaces that show their back, which Godot would not draw
    python rail_gallery.py tram --test                                        # small pictures; without --test into pictures/

A doorway `door_l1` holds two leaves, `door_l1a` ahead and `door_l1b` behind; both are parts, and `door` in the entry names their doorway. Cars couple where
their points `coupler_front` and `coupler_rear` meet, one every `rail.pitch_m`; the last car of a train is a driving car turned round. `y = 0` is the top of the rail.
## A second car from the same family

`bodies/_vereda.py` holds what the sedan and the wagon share: front half, lines of the doors, face, cabin's place. The two bodies add their rear
half, side glass, lid and rear lamps. A design may also bring its own steps: a function named like a step of `outside_parts.py` or `cabin.py`
(`nose`, `tail`, `hood_and_gate`, `trim`, `load_bay`...) replaces it. Optional constants:

- `CABIN_AT = (up, along, wider)`: carries the seats, dash and console, drawn for the small hatch, to this cabin.
- `BAY_WARP`, `WIDE`, `WELLS`, `NOSE_Z`, `TAIL_Z`, `COWL_VENTS`, `GRABS`, `BELTS`: the engine bay, the underside and small fittings on a longer car.
- `CUTS`: lines that also cut the skin, such as a fixed rear window. `LID_LIMB = 6` for a boot lid instead of a tailgate (`lid.py`).
- `FINE`: how much coarser a big car may be. `WHOLE = 1`: rims, rim barrels and frames without holes seen from behind.
- `CLEAR_WELLS = 1`: lining, bulkhead and housing rims stay out of the wheel wells, and the view past the bench and the engine bay is closed.
  `BAY_END = (ahead, wide)`: where the load space's side trim ends before the opening. `SILL_LIP`: a floor for the gap over the rear bumper.
- `LOW_ROOF = (bow, longer)`: tall people bow more to get in.

A service car is a design with `FROM = "other_body"` and a function `service(b)`: `python relook.py NAME` adds its stickers and roof unit
(`service.py`, `signs.py`) to the built model of the other one.

Tools that save time: `quick.py` draws a form or a built car in a second, with faces seen from behind in magenta; `whose.py` names the pieces
behind that magenta; `patch_step.py` builds one step again without the rest.
## Vans and what is built on them

`bodies/tiba_carreto.py` draws its cage by laws instead of tables and brings its own builders. A design may name them:

- `DRESS`: the module that cuts and dresses the outside (`van_body`), `STEPS`: those for the underside and the inside (`van_under`, `van_cabin`).
- `parts(...)`: what opens. A sliding part has `open_m` and, when it must first step out of its frame, `first`.
- `fleet_zones`, `fleet_inside`, `fleet_far`, `FLEET_COLOUR`: what lies where on the three levels drawn far away.
- `CLIPS`, `BOARDING`: the seated movements and the module with the way in and out (`van_boarding`).

`bodies/tiba_socorro.py` (ambulance) and `bodies/tiba_entregas.py` (courier) are the same van with `SERVICE` set: `van_service.py` lays their stripes
and words over the panels and fills the load space. Their `boarding.glb` is the van's own, copied. `python van_gallery.py NAME` takes the pictures.
