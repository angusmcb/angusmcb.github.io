# Instructions for AI agents

This folder is a 3D kitchen design. It is live at https://angusmcb.com/kitchen/ and lives in https://github.com/angusmcb/angusmcb.github.io in the `kitchen` folder.

## Read first

1. `DESIGN.md`: the rooms, layout, decisions with reasons, references and open questions. Keep to these decisions unless the owner changes them.
2. `README.md`: how the code works and how to add choices.
3. `images/`: pictures of the current design.

## Making a change

1. Pull first. More than one person may be editing.
2. Finishes, styles and menus are in `index.html`. Shapes are in `build_model.py`, in metres: x = east, y = north from the dining opening, z = up.
3. If you changed `build_model.py`, run `pip install bpy numpy`, then `python3 build_model.py`. Don't edit `kitchen-model.json` by hand.
4. Raise the number in `'?v=...'` in `index.html` whenever the model changes, or phones show the old one.
5. If a unit size changes, update `build_model.py`, and `RUN` and `unitList` in `index.html`. They must agree.
6. Serve this folder's parent over HTTP and check the page at phone size before pushing.
7. Update `DESIGN.md`, then run `pip install markdown` and `python3 make_notes.py` to rebuild `notes.html`. Replace the pictures in `images/` if the look has changed.
8. Pushing to `main` publishes the site within a minute or two. The rest of the repository is the owner's personal website, so leave it alone.

## Rules

- Use only units and sizes that exist in the DIY Kitchens catalogue. Check a code on diy-kitchens.com before adding it, and leave it blank if you can't.
- Shared links store positions in each list in `O`. Add new choices at the end, never reorder or delete.
- This repository is public. Don't add client names, addresses, the architect's drawings, or other people's photos. Link to references instead.
- Say what is assumed. Gas, electrical, ducting and structural points need a qualified person or the architect.
