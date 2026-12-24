# Shaker kitchen and utility

A 3D design you can keep editing. Live page: https://angusmcb.com/kitchen/

## Carry on with Claude

Give Claude this repository (the `kitchen` folder) and say what you want changed, for example:
"This is a kitchen design. Read the README, change the hob side to three 800 mm drawer units, and publish the updated walkthrough."

## Files

- `index.html`: the browser configurator. `O` lists every choice, `ST` the ready-made styles, `V` the viewpoints, and `free` where you can walk.
- `build_model.py`: the 3D model. Every cabinet, wall and appliance, in metres.
- `kitchen-model.json`: generated from `build_model.py`, so don't edit it by hand.
- `kitchen.blend`: the same model for Blender. Parts for options that aren't the default are hidden.

## Rebuild after changing the model

    pip install bpy numpy
    python3 build_model.py

Then commit `index.html`, `kitchen-model.json` and `kitchen.blend` together. Pushing to `main` updates the live page.

## Adding choices

- **A colour, worktop, tile or floor:** add a line to `PAINT`, `W_`, `TL` or `FL` in `index.html`. No rebuild needed.
- **A shape:** build it in `build_model.py` inside `with tag(sink='new'):`, then add `new` to the matching list in `O`.
- Add new choices at the end of a list, and new lists at the end of `O`. Shared links store positions, so reordering breaks old links.
- The sizes shown on the page (`facts` in `index.html`) repeat the rules in `build_model.py`. Change both.

## Layout sizes

- Hob side, American fridge and pull-out larder (default): 990 mm fridge surround for a 910 mm fridge, 300 mm pull-out larder, 600 mm ovens, 2.48 m of worktop.
- Hob side, American fridge and full larder: 990, 600 and 600 mm, 2.18 m of worktop.
- Hob side, built-in fridge: 600, 600 and 600 mm, 2.57 m of worktop.
- Sink side: 15 mm filler, 400 mm pull-out bins, 600 mm dishwasher, 800 mm sink unit centred on the window, 700 mm drawers, 50 mm filler.
- Two-front drawer units have a hidden internal drawer behind the top front (not modelled).
- Utility, from the back door: 600 mm coats cupboard, 600 mm drawers, 600 mm sink unit, two 600 mm cupboards, stacked washer and dryer.

## Still to confirm

- The utility was scaled from the plan and its 2.4 m ceiling is assumed. Measure both.
- The fridge depth (730 mm plus handles) and air gaps are typical figures, not from a chosen model.
- The hob position differs from the architect's plan, and the oven needs its own supply in the tower.
