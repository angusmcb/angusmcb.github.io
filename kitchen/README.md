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
- **A shape:** build it in `build_model.py` inside `with tag(sink='new'):` (`'a|b'` means either, `'!a'` means anything but a), then add `new` to the matching list in `O`.
- Add new choices at the end of a list, and new lists at the end of `O`. Shared links store positions, so reordering breaks old links.
- The sizes shown on the page (`facts` in `index.html`) repeat the rules in `build_model.py`. Change both.

## Units

All cabinets are DIY Kitchens sizes. `RUN` and `unitList` in `index.html` hold the widths and codes, and must match the table near the end of the hob side section in `build_model.py`.

- Hob side, default, from the dining end: 20 mm filler, 300 mm pull-out larder, 1000 mm fridge bay (910 mm fridge, end panels each side, TB1036-1 top box), 600 mm oven and microwave housing, end panel, then 800, 800 (hob) and 800 mm, 25 mm filler.
- Hob: AEG TCH74B01FZ, 710 x 520 mm, 225 mm deep below the worktop, 220 mm air outlet, set for ducting outside.
- The hob unit has doors, not drawers: DIY Kitchens say most venting hobs don't work above drawers.
- Sink side: 15 mm filler, 400 bins, 600 dishwasher, 800 sink, 150 towel rail, 600 drawers. That fills the wall with only 15 mm to spare.
- Utility: 600 broom unit, 600 drawers, 600 sink, two 600 bases, then washer and dryer stacked between end panels with a 600 top box.
- Corner oak cabinet (`oak_cabinet`): a DIY Kitchens open wall unit with oak and reeded glass doors from Etsy listing 4490661205. DIY Kitchens doors for a 900 x 400 opening are 895 x 397, so confirm the exact size with the seller.
- The boot rack, open shelves and long shelf are not DIY Kitchens units.
- The quartz panel behind the hob is always shown. `upst` sets the rest: a 100 mm upstand, or full height on the hob wall or both walls. It follows the worktop colour.

## Still to confirm

- The utility was scaled from the plan and its 2.4 m ceiling is assumed. Measure both.
- The fridge depth (730 mm plus handles) is a typical figure, not from a chosen model.
- The architect's notes call for a wall or ceiling extract fan of 60 litres a second in the kitchen. The AEG hob is rated above this at every speed when ducted. Recirculating wouldn't extract to outside. Confirm with the architect.
- The hob position differs from the architect's plan, and the oven needs its own supply in the tower.
