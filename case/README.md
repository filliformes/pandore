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
- The board is clamped between the two shells. M3 screws go up through the base standoffs and the PCB's own mounting holes into columns hanging from the cover.
- MNT6 has no column, because the volume-pot shaft passes just above it. Use a nut on top there.

Assembly order:

1. Slide the back panel onto the board's jack noses. Optionally screw it to the two combo jacks.
2. Lower the board and panel together onto the base, the panel's flange behind the base lip.
3. Drop the cover over everything and screw up from underneath.

## Printing

Defaults are set for a **QIDI Q2** (270 × 270 mm bed). The case is 266.2 × 118.7 mm, so every part prints in one piece.

- **Cover:** prints upside down on its top; `print_orient` does this on export. The deck sits about 14 mm above the bed when flipped, so add build-plate-only supports under it.
- **Base:** prints flat on its floor, no supports.
- **Back panel:** prints flat, outer face down, no supports.
- **Margins:** there is only about 1.9 mm per side on the Q2 bed. Turn off skirt and brim for the cover, base and panel, or the slicer will refuse them.
- **Smaller printers:** set `bed_x` to your bed width. Shells wider than that are split on the deck step with a glued lap joint (`cover_left`, `cover_right`, `base_left`, `base_right`).
- **Ready-made STLs:** the default settings are exported in `stl/`. Regenerate them after changing sliders.
- **Exporting:** set `part` to `cover`, `base`, `back_panel`, `plungers`, `hatch` or `knobs`, render with F6, then export.

## Hardware

Every screw goes up from under the base, through a standoff and the PCB's own mounting hole.

| Item | Qty | Where |
|---|---|---|
| M3 × 16 screw | 5 | MNT2, MNT3, MNT4, MNT5, MNT8, into heat-set inserts in the cover columns |
| M3 heat-set insert, Ø4 hole × 5.5 long | 5 | Pressed into those five columns from below, cover upside down |
| M3 × 20 screw | 2 | MNT1 and MNT7, self-tapping into a 2.6 mm pilot |
| M3 × 15 screw + M3 nut | 1 | MNT6, nut on top of the PCB. Not longer: the volume-pot shaft is 3.5 mm above it. Optional |
| M3 × 6 screw | 4 | Combo-jack ears on the back panel (optional, `combo_screws`) |
| Self-adhesive rubber feet, Ø10 | 4 | Recesses under the base |

MNT1 and MNT7 squeeze between connectors, so their columns are only 6 and 5.5 mm wide. That is too thin around an insert, so the model gives them a self-tap pilot automatically (`insert_min_wall`). With `screw_mode = selftap`, every column gets a pilot: use M3 × 20 everywhere except MNT6. The console lists the exact length for each hole.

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
