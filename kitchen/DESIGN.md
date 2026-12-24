# Kitchen design notes

What has been decided for this shaker kitchen and utility room, why, and what is still open. Last updated 24 December 2026.

- **Walk through it:** <https://angusmcb.com/kitchen/>
- **Source code:** <https://github.com/angusmcb/angusmcb.github.io/tree/main/kitchen>
- **Working on it with an AI:** start with [AGENTS.md](https://github.com/angusmcb/angusmcb.github.io/blob/main/kitchen/AGENTS.md)

## The design now

[Open this exact design](https://angusmcb.com/kitchen/#k2-0-0-0-4-0-0-0-2-0-15-0-16-9-1-1-12-11-0-3-0-0-3-1-1-0-1-0). Also [without the corner cabinet](https://angusmcb.com/kitchen/#k2-0-0-0-4-0-0-0-2-0-15-0-16-9-1-1-12-11-0-3-0-0-3-1-1-0-1-1), or [with a low upstand](https://angusmcb.com/kitchen/#k2-0-0-0-4-0-0-0-2-0-15-0-16-9-1-1-12-11-0-3-0-0-3-1-1-0-0-0).

![Hob wall with crimson units, full-height quartz, long shelf, brass lamps and oak glass cabinet in the corner](images/hob-full-height-quartz.jpg)
![The same wall with a low upstand and a taller panel behind the hob](images/hob-low-upstand.jpg)
![The hob wall without the corner cabinet, so the shelf runs to the corner](images/hob-without-corner-cabinet.jpg)
![Fluted Belfast sink under the window, with garden doors to the right](images/sink.jpg)
![Ovens, American fridge freezer and pull-out larder](images/ovens-fridge-larder.jpg)
![View of the garden from the French doors](images/view-outside.jpg)
![Looking from the dining room to the garden doors](images/from-dining.jpg)
![Looking back to the dining room](images/back-to-dining.jpg)
![Both rooms from above](images/layout-from-above.jpg)
![Utility worktop, sink and stacked laundry](images/utility.jpg)
![Utility pegs, shelf and boot rack](images/utility-boot-storage.jpg)

## The rooms

Sizes come from the architect's plans, drawings BW02A and BW04A (revision A, October 2026). The drawings are not in this repository because they are the architect's copyright and show private details. Ask the owner for them.

- **Kitchen:** 4365 mm long. 2975 mm wide at the garden end, narrowing to 2335 mm for the 1800 mm nearest the dining room. Ceiling 2450 mm.
- **Sink wall:** 2565 mm of run, with a window 1800 x 900 mm and its sill at 1200 mm.
- **Garden end:** French doors in a 1600 mm opening. **Dining end:** a 1700 mm wide opening.
- **Hob wall:** 4365 mm, no windows. It is an outside wall.
- **Utility:** about 3.68 x 1.67 m, scaled from the plan because no sizes are written on it. The 2.4 m ceiling is assumed. It has an outside door, a sliding door to the dining room and a sun tunnel.

## The view

Taken from the owner's photo of the garden, December 2026: a long larch-clad shed with a red roof edge on the left, a white picket fence, a small red shed, a wooden pole, a weathered fence on the right, and tall Scots pines behind.

- The sheds, fences and pole are modelled in `build_model.py`. Their sizes and positions are judged from the photo, not measured.
- The trees are `woodland.jpg`, a crop of that photo, supplied by the owner for this design. The full photo is not in this repository.
- The view west, through the sink window and utility door, isn't in the photo. The same trees are repeated there as a stand-in.
- The movable things in the photo, including the timber platform and canoe, are left out.

## Layout

All cabinets are DIY Kitchens sizes. Tall units are 2300 mm high with legs. The website's **Saved** menu copies the full unit list with codes.

- **Hob wall, from the dining end:** 20 mm filler, 300 pull-out larder (POLDT3U), 1000 fridge bay with an end panel each side and a top box (TB1036-1), 600 oven and microwave housing (SOMHPDT), end panel, 800 drawers (P2ID1-8), 800 hob unit with doors (FD8), 800 drawers (P2ID1-8), 25 mm filler.
- **Above the hob wall:** a long shelf in the wall colour, then an 800 mm glass-fronted cabinet in the corner by the garden doors. The cabinet is optional: without it, the shelf runs to the corner.
- **Sink wall, from the dining end:** 15 mm filler, 400 bins (FDB4-40GSH), 600 dishwasher, 800 Belfast sink unit (BSB8), 150 towel rail (FDPOTR15), 600 drawers (P2ID1-6). The sink is centred on the window.
- **Utility, from the outside door:** 600 broom unit (BU6T), 600 drawers (P2ID1-6), 600 sink unit (SBF6), two 600 base units, then washer and dryer stacked between end panels. Pegs, a shelf and an open boot rack face them.

## Decisions and reasons

What the owner asked for:

- Shaker style, making the best use of the space.
- **Oven and microwave in a tall unit**, not under the hob.
- **American fridge freezer, 910 mm wide.** The owner chose this with a 300 mm pull-out larder over a full 600 mm larder, which would cost worktop.
- **Pull-out larder on the dining side of the fridge.** This also keeps the fridge doors clear of the wall.
- **No slim larder on the radiator wall.** It was tried and removed to keep that end open.
- **Drawer units with two fronts and a hidden internal drawer.**
- **All units from the DIY Kitchens catalogue.** This replaced earlier made-to-measure widths.
- **Quartz at one height all along the hob wall**, 600 mm up to the long shelf and 500 mm under the glass cabinet. The sink wall has a 100 mm upstand. The first idea was a low upstand with a taller panel behind the hob, and that is still an option.
- **Self-venting hob: AEG 6000 SaphirMatt 70 cm.** Model TCH74B01FZ is assumed from the owner's description. There is no cooker hood.
- **Oak and reeded glass doors** on the cabinet to the left of the hob, in the corner. The owner wants this unit to be optional, so the site can show or leave it out.
- **Fluted Belfast sink**, as in the first reference kitchen.
- **Look based on two reference kitchens** (below): deep red, plaster pink and brass.

What followed from those:

- The hob unit has doors, because DIY Kitchens say most venting hobs don't work above drawers.
- The fridge has 25 mm of air each side, in line with DIY Kitchens advice.
- There is no island: the aisle is 1.73 m wide.
- The utility shoe cabinet became an open rack, because nothing found in the catalogue is shallow enough.
- The Etsy listing is for doors only, so they go on an open wall unit (TOW8).

## References

Reference photos belong to the people who took them, so they are linked and described here, not copied.

- **[@restoringnumberfour on Instagram](https://www.instagram.com/restoringnumberfour/)**, the "...After" photo. Burgundy shaker units, plaster-pink walls and ceiling, fluted Belfast sink, brass bridge tap and small brass handles, pale quartz with a low upstand and a taller panel behind the hob, brass wall lamp with a white glass shade, stone floor.
- **[@twentysixthecrescent on Instagram](https://www.instagram.com/twentysixthecrescent/)**, the "How to create bespoke kitchen on a budget" post. Crimson units with small brass knobs, white worktop, one long shelf painted like the wall, no upper cupboards, plaster-pink walls and ceiling, pale wood floor and oak furniture.
- **[Oak and reeded glass doors on Etsy](https://www.etsy.com/uk/listing/4490661205/cabinet-doors-solid-oak-reeded-glass)**, listing 4490661205.
- **[AEG TCH74B01FZ hob](https://www.aeg.co.uk/kitchen/cooking/cooker-hoods/combo-hob-hood/tch74b01fz/)**: 710 x 520 mm, 225 mm deep, 220 mm air outlet.
- **DIY Kitchens:** [unit widths](https://advice.diy-kitchens.com/customer-questions/kitchen-unit-widths-available/), [boxing in an American fridge](https://advice.diy-kitchens.com/customer-questions/box-in-american-fridge-freezer/), [hobs above drawers](https://advice.diy-kitchens.com/customer-questions/different-types-pan-drawers/), [two drawers plus internal drawer](https://www.diy-kitchens.com/kitchen-units/base/pan-and-multi-drawer/800mm-2-pan-drawer-1-internal-drawer-unit-p2id1-8).

## Still open

- Measure the utility and its ceiling height.
- Ask the architect to approve the venting hob. Their notes call for a wall or ceiling fan of 60 litres a second. The AEG hob is rated above that when ducted outside, but recirculating would not meet it.
- The hob is not where the architect drew it, and the ovens need their own electrical supply in the tall unit.
- Confirm the hob model and choose the fridge. Its 730 mm depth is a typical figure.
- The sink wall has only 15 mm to spare. Measure after plastering. The 150 mm towel rail unit can become a filler.
- Ask the Etsy seller for doors 895 x 397 mm, and about hinges. The cabinet side facing the hob needs an oak panel.
- Not chosen yet: DIY Kitchens door range and paint colour, quartz, handles, floor, wall colour, and whether to have the corner cabinet. The site shows one option for each.
- Colours on screen are approximate.
