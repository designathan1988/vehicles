# Vehicle studio

The whole source. **To go on with the work, start with `CONTINUE.md`.** `./setup.sh` prepares a Linux computer.

- `vehicles/`: what goes into the game. Copy the folder into a Godot 4.7.2 project (Forward+).
  - `vehicles.json`: every vehicle, its parts, points, looks and the licences.
  - `models/<id>/`: `close`, `near`, `medium`, `far`, `distant` and `boarding`, all `.glb`.
  - `materials/`: textures and `materials.json`, shared by all vehicles.
  - `addons/vehicles/`: `VehicleLibrary`, `VehicleAppearance`, `VehicleView`, `VehicleCrowd` and the shaders.
  - `LICENCES.md`: where every piece comes from; two motorcycles need the authors' names in the game's credits.
  - `demo/`: `demo.tscn` shows a vehicle and its parts; `measure.tscn` measures the time on your graphics card.
- `studio/`: the browser page and the generator.
  - `python studio/page/serve.py` opens the page.
  - `python studio/check_vehicles.py vehicles` checks the road vehicles against the kit's contract, `python studio/check_transport.py vehicles` the rest.
  - `studio/generator/`: the code that draws the vehicles. After an export, `python shade_fit.py ID` cleans the shading of large faces.
- `brief/`: the original order and the kit.
- `docs/BOARDING.md`: getting in and out, the unfinished part. `docs/HOW_TO_ADD.md`: how to add a vehicle; `docs/VESSELS.md`: ships and boats.
- `pictures/godot/`: two pictures of each vehicle, taken in Godot 4.7.2.

## Keys of the demo

`O` opens or shuts everything, `L` changes the lamps, `N` night, `R` rain, `D` dirt, `C` another look, `1` to `5` levels, `E` gets in, `X` gets out,
`Tab` next vehicle. The mouse turns and brings nearer.
