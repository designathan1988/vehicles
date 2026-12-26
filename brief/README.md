# Kit

- `PROMPT.md`: the order, whole. Section 5 is the contract with the game.
- `reference/vehicles.json`: every vehicle's size, wheel hubs, doors, seats and triangle budgets; the marks of the fleet's levels.
- `reference/seat_fit.json`: where hands, ankles, knees, eyes and limits fall from the hip point, for each riding movement and each of the 16 reference bodies.
- `reference/skeleton.json`: the 53 bones, their parents and resting joints on the 16 bodies.
- `reference/rider_man.glb`, `rider_woman.glb`, `rider_child.glb`: plain people with the riding movements, to test the seats. Their look is not the game's final one.
- `make_example.py`: writes a vehicle of plain boxes that follows the contract. It shows names, pivots and marks, never the quality wanted.
- `check_vehicles.py`: holds a delivery against the contract. It checks numbers and names, not beauty.
- `photos/today.jpg`: the cars to be replaced.

In `reference/vehicles.json`, `today` describes the cars of today: only a starting point. `driver_hip_about_m` was worked out from the body's lines, good to about 5 cm; the seats are yours to place.

Bodies and clothes: MakeHuman, CC0. Movements: Microsoft Rocketbox, MIT, (c) 2020 Microsoft.
