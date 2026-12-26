# Getting in and out: how it works and where it stands

The order of work and the known faults are in `../CONTINUE.md` (Portuguese). This page is the technical part.

## The contract

`brief/PROMPT.md`, section 5. In short: `boarding.glb` holds `enter_<seat>_<m|f|c>` and `exit_<seat>_<m|f|c>` on the kit's 53 bones. `enter` starts at
the first frame of `idle` at the node `enter_<seat>` and ends at the first frame of the seated movement with the pelvis on `seat_<seat>`. `exit` is a
movement of its own, not the reverse. `entry.json` says when the door moves (`door_opens_at`, `door_closes_at`, always 0.9 s for the swing), the
`length`, `faces_deg` and the `seated` movement. A side door opens 66 degrees.

## State

| Where | What |
|---|---|
| `vehicles/` | exactly what was delivered. Its `boarding.glb` files are the old hand-made movements, to be replaced |
| `studio/generator/` | the same generator, plus unfinished work on the recorded movements |
| `studio/work/` | work files between two steps, so that a car's movements can be tried without building it again |
| `docs/boarding-state/` | large pictures of the hatch's driver as the code gives him now, of the seated poses, and of the bare recording |

Do not run `boarding.py` over the fleet yet: it writes the unfinished movements into `vehicles/`. Use `boarding_try.py`, which writes nothing there.

## The files

| File | What it does |
|---|---|
| `fbx_read.py OUT.pkl A.fbx ...` | reads recordings into arrays. Gave `studio/sources/mocap/car.pkl` (Entering_Car, Exiting_Car, Driving; 30 frames a second) |
| `captured.py` | `read()` puts a recording on the 53 bones, mirrored for the right side. `Take` fits it to one seat: way of the hips, feet, hands, door times (`WHEN`) |
| `surroundings.py` | everything solid round a seat, read from `close.glb` and sorted: body, door, seat, wheel, inside, panes |
| `settle.py` | the solver: small smooth shifts of hips, spine, head, limbs and hands that keep the body, as balls, out of the solids |
| `boarding.py` | cars: all seats and people, writes `boarding.glb` and the times in `entry.json` |
| `van_boarding.py`, `boarding_cab.py`, `boarding_bus.py`, `mounting.py` | the old hand-made keys for vans, trucks, buses, and two wheels. To be replaced |
| `enter_nodes.py ID...` | moves the `enter_` nodes to where the recordings start. Only together with new movements |
| `boarding_try.py ID CLIP [--bare]` | one movement, for trying. `--bare` leaves the solver out |
| `boarding_exam.py ID CLIP TAKE` | strict test: whole skin with fingers against all solids |
| `boarding_frames.py` | large pictures from two sides |
| `boarding_check.py ID` | the old test. Ignores hands, seats, wheel and dash. Do not rely on it |

## From a fresh clone

The repository holds neither the work files nor Mixamo's recordings. Get them once:

    ./setup.sh
    ./studio/sources/mocap/fetch.sh
    cd studio/generator && python build.py caure_lume && python export.py caure_lume && git checkout -- ../../vehicles

The last command puts the finished files back: `export.py` writes them without the cleaned shading.

## Try it

    ./setup.sh
    cd studio/generator
    python boarding_frames.py recording Entering_Car m 1.1,2.0,2.7,3.3 /tmp/rec
    python boarding_try.py caure_lume enter_driver_m --bare
    python boarding_try.py caure_lume enter_driver_m
    python boarding_frames.py caure_lume enter_driver_m ../work/take_caure_lume_enter_driver_m.pkl 2.0,2.7,3.0,3.5 /tmp/enter
    python boarding_frames.py seated caure_lavra driver m /tmp/seated.png

One solved movement takes about 40 to 60 seconds. `boarding_try.py` replaces the take of the same name, with or without `--bare`.

After a change of a car's interior: `build.py`, `export.py`, `shade_fit.py`, `fleet.py`, as in `HOW_TO_ADD.md`. The seats of the cars are in `cabin.py`
(`seat_path`, `front_seat`, `bench`), the van's in `van_cabin.py`, the trucks' in `truck_parts.py`.

The taxi and the patrol car take the movements of `caure_vereda`, the van's two services those of `tiba_carreto`, the two other trucks those of
`tambure_porto` (`relook.py`). `book.py` rewrites the entry of every body whose `_close.pkl` lies in the work folder; to only join the entries into
`vehicles.json`, run it with `VEHICLE_WORK` set to an empty folder.

## Recordings at hand, in `studio/sources/mocap/`

| Folder | What | From |
|---|---|---|
| `car.pkl`, `double-agent/` | getting into a car, out of it, driving, climbing a ladder | Adobe Mixamo, found at github.com/Kmberry1989/double-agent |
| `mixamo-hf/` | sit down, stand up, climb a ladder, climb onto a platform, stairs | Adobe Mixamo, mirror at huggingface.co/datasets/Linzhan/Mixamo-Animations-Characters |
| `cmu-steps/` | `143_37`, `13_33`, `13_34`, `14_33`: ladder up and down; `14_21`, `13_35`: three steps; `141_17`: high stool; `107_09`: a leg over something | CMU Graphics Lab, mocap.cs.cmu.edu; `index.txt` lists the whole library |

Only `car.pkl` was put on the kit's body and looked at closely. The others were found by search and seen as stick figures; check them before use.
Ideas: truck cab, `143_37` for the climb and Entering_Car for the seat; bus passengers, `14_21` and Stand_To_Sit.

Mixamo's movements may be used inside a game, but its raw files must not be passed on: do not publish this package or that folder. When recorded
movements enter `vehicles/`, add them to the `licences` of the entries, from which `LICENCES.md` is made.
