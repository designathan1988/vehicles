# Vessels

Three designs in `studio/generator/vessels/`: `container_ship.py` (Tucumã 900), `ferry.py` (Boto 33), `motor_boat.py` (Pirajuba 12).
`vessel.py` is the kit (plates with holes, tubes, hulls from tables, writers of the files), `vessel_parts.py` holds what ships carry
(rails, stairs, doors, panes, winches, anchors, boats, seats, containers).

    python vessel_build.py container_ship          # close, near, fleet levels and entry.json
    python book.py                                 # joins it into vehicles.json, under `transport`
    python ../check_transport.py ../../vehicles tucuma_900
    python vessel_shot.py OUT tucuma_900 "bow:40,6,95,0,3,55,45" --lamps cabin,position --open ramp_gangway=1

## In the game

- y = 0 is the waterline; the hull reaches `draught_m` below it. +Z is ahead, port (left) is +X.
- `levels_m` in the entry gives switching distances that suit the size: a ship of 140 m needs its near level far beyond 95 m.
- Lamps: `navigation` tells what each lamp material is on a vessel. A white lamp behind a coloured lens (corner colour) glows in the colour of its lens.
  This is how the green side lamp works, in `lamp.gdshader` and on the page.
- Container ship: every container is a node `container_<bay>_<row>_<tier>` (a and b after the bay: two of 20 feet in one place). They share a few meshes,
  `box_40_*` and `box_20_*`. `cargo.places` lists all places, loaded or free. Hide a node to unload it.
- Ferry: both ends are alike. `ramp_fore` and `ramp_aft` rest raised and swing down; `car_01` to `car_15` are places on the car deck, `seat_001`... in the saloon.
- Gangway of the container ship: `ramp_gangway` rests along the starboard side and swings down to the quay (`enter_gangway`).
- `mooring_*` are the places where lines leave the vessel.
