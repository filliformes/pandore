# Pandore dev case (OpenSCAD prototype)

A parametric, 3D-printable development enclosure for the Pandore Rev A0 board.
Every edge connector is reachable on the back, the right side and the front.
The Teensy USB comes out on the left side.

## Open it

1. Open `pandore_dev_case.scad` in OpenSCAD.
2. Turn on **Window > Customizer**. All the sliders live there, grouped in tabs.
3. Use **F5** while jamming. Use **F6** only before exporting an STL; the cover takes a few minutes.

The ghost board (`ghost/*.stl`) is generated from `casingPandore.3mf` in the casing folder.
It contains vendor 3D models, so it is ignored by git and should not be published.
If it is missing, the case still renders, just without the ghost.

## Files

| File | Role |
|---|---|
| `pandore_dev_case.scad` | The case: customizer sliders, shells, small parts |
| `pandore_board.scad` | Measured board data: openings, mounts, LEDs, buttons, keep-outs |
| `ghost/` | Local-only ghost meshes of the populated board and plugs |

## How it goes together

- **Base:** floor, eight standoffs and a low rim with an alignment lip.
- **Back panel:** a separate plate with closed holes for every back connector. Its inner-half flange sits behind a lip on the base (bottom) and on the cover (top).
- **Cover:** walls and top. It drops over the board from above. On the front and right, connectors that poke through a wall get a U-notch so the cover can pass over them.

Each of the PCB's eight mounting holes has one job, set per hole in the **Mounting** tab:

- **board** (default MNT1, MNT4, MNT6, MNT7): the PCB is screwed down to the base. A heat-set insert sits in the top of the standoff, and a short screw goes in from above. The board stays fixed when the cover is off.
- **cover** (default MNT2, MNT3, MNT5, MNT8): a screw comes up from under the base, through the standoff and the PCB, into an insert in a column hanging from the cover. That clamps the cover down onto the board.

MNT6 can only be a board hole, because the volume-pot shaft passes 3.5 mm above it.

Assembly order:

1. Press the heat-set inserts into the base standoffs (board holes) and the cover columns (cover holes).
2. Slide the back panel onto the board's jack noses. Optionally screw it to the two combo jacks.
3. Lower the board and panel together onto the base, the panel's flange behind the base lip, and screw the board down at the board holes.
4. Drop the cover over everything and screw up from underneath at the cover holes.

## Printing

Defaults are set for a **QIDI Q2** (270 × 270 mm bed). The case is 266.2 × 118.7 mm, so every part prints in one piece.

- **Cover:** prints upside down on its top; `print_orient` does this on export. The deck sits about 14 mm above the bed when flipped, so add build-plate-only supports under it.
- **Raised labels:** with the default `label_style = raised`, the flipped cover rests on its letters, so the whole top needs supports. Use `label_style = inset` to print the cover flat (see Labels).
- **Base:** prints flat on its floor, no supports.
- **Back panel:** prints flat, outer face down, no supports.
- **Margins:** there is only about 1.9 mm per side on the Q2 bed. Turn off skirt and brim for the cover, base and panel, or the slicer will refuse them.
- **Smaller printers:** set `bed_x` to your bed width. Shells wider than that are split on the deck step with a glued lap joint (`cover_left`, `cover_right`, `base_left`, `base_right`).
- **Ready-made STLs:** the default settings are exported in `stl/`. Regenerate them after changing sliders.
- **Exporting:** set `part` to `cover`, `base`, `back_panel`, `plungers`, `hatch` or `knobs`, render with F6, then export.

## Hardware

| Item | Qty | Where |
|---|---|---|
| M3 heat-set insert, Ø4 hole × 5.5 long | 8 | 4 in the base standoffs (board holes), 4 in the cover columns (cover holes) |
| M3 × 6 button-head screw | 4 | Board holes, from the top of the PCB into the base |
| M3 × 16 screw | 4 | Cover holes, from under the base into the cover columns |
| M3 × 6 screw | 4 | Combo-jack ears on the back panel (optional, `combo_screws`) |
| Self-adhesive rubber feet, Ø10 | 4 | Recesses under the base |

At MNT6 use a button head: its 1.65 mm head stays under the volume-pot shaft. If a cover column ends up thinner than `insert_min_wall` allows around an insert, the model gives it a 2.6 mm self-tap pilot instead (use M3 × 20 there). The console lists the screw for every hole.

## Labels

All labels are raised by default (`label_style = raised`). Because the cover prints upside down, raised letters end up under the top face on the build plate. Either print the cover with supports under the top, or switch to `inset`: the letters stay raised but sit in a shallow pocket, flush with the top, so the cover still prints flat with no supports. `engraved` gives the original grooves. The underside text on the base stays engraved, since the base prints on that face.

## Where the numbers come from

- **X and Y positions:** footprint positions in `hw/pandore.kicad_pcb`.
- **Heights, widths and protrusions:** sliced from the real vendor models in the friend's assembly. Every connector position there matched KiCad to 0.01 mm.
- **Installed parts:** cross-checked against the Pandore hardware reference, including the 20 mm pot shaft, PEL12T-4225T encoder, RJE58-188-5441 jacks and the 5.5 mm Mu standoffs.

## Check on the real board before a final print

- **Encoder height:** the 25 mm shaft top comes from the model. If the bushing sits higher than about 12 mm, raise `dimple_height`.
- **OLED position:** the panel hangs on its FPC. Move `oled_x` and `oled_y` to wherever the flex lets it sit.
- **Volume knob:** only about 5 mm of pot shaft clears the back wall. Use a short knob, or the printed one from `part = knobs`.
- **Teensy USB:** the micro-USB jack sits 14 mm inside the board edge, so the plug overmold has to reach through the left wall. Most cables do.
- **Combo-jack ear holes:** they follow Neutrik's standard D-size pattern. Check them against your jacks, or turn off `combo_screws`.
- **Cooler options:** the default assumes the FIT0981 active cooler. Thin or fanless heatsinks change the airflow but not the fit.
