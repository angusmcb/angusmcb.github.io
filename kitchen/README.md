# Shaker kitchen and utility

A 3D design you can keep editing. Live page: https://angusmcb.com/kitchen/

## Carry on with Claude

Give Claude this repository (the `kitchen` folder) and say what you want changed, for example:
"This is a kitchen design. Read the README, change the hob side to three 800 mm drawer units, and publish the updated walkthrough."

## Files

- `build_model.py`: the design. Every cabinet, wall and appliance, in metres.
- `index.html`: the browser walkthrough. It holds the viewpoints, walking limits, lighting and colour options. `model.json` is generated, so don't edit it by hand.
- `kitchen.blend`: the same model for Blender.

## Rebuild after a change

    pip install bpy numpy
    python3 build_model.py

Then commit `index.html` and `model.json` together. Pushing to `main` updates the live page. If walls or cabinets move, update `OK` (where you can walk) and `V` (viewpoints) in `index.html`.

## Current layout

- Hob side, from the dining opening: 910 mm American fridge freezer in a 990 mm surround, 300 mm pull-out larder, 600 mm oven and microwave tower, then drawer units of 755, 900 (under the hob) and 755 mm, and a 65 mm filler.
- Sink side: 15 mm filler, 400 mm pull-out bins, 600 mm dishwasher, 800 mm sink unit centred on the window, 700 mm drawers, 50 mm filler.
- Drawer units have two fronts, with a hidden internal drawer behind the top one (not modelled).
- Utility, from the back door: 600 mm coats cupboard, 600 mm drawers, 600 mm sink unit, two 600 mm cupboards, stacked washer and dryer.

## Still to confirm

- The utility was scaled from the plan and its 2.4 m ceiling is assumed. Measure both.
- The fridge depth (730 mm plus handles) and air gaps are typical figures, not from a chosen model.
- The hob position differs from the architect's plan, and the oven needs its own supply in the tower.
