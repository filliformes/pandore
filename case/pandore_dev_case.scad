// =====================================================================
//  PANDORE — 3D-printable DEV CASE  (prototype, Rev A0 board)
// ---------------------------------------------------------------------
//  Open in OpenSCAD, then Window > Customizer to play with the sliders.
//  F5 = fast preview (use this while jamming), F6 = full render (needed
//  before exporting STL; the cover takes a few minutes in 2021.01).
//
//  Printed parts:
//    BASE   floor, 8 standoffs, low rim + alignment lip
//    BACK PANEL  separate plate with closed holes for every back connector;
//           slide it onto the jack noses, then lower board + panel onto the base.
//    COVER  walls + top, drops over the board from above and captures the
//           panel. On the front/right, openings whose connector sticks out
//           through the wall become U-notches so the cover can come down.
//    Board is clamped between them: M3 screws from under the base go
//    through the standoffs and the PCB's own mounting holes into columns
//    hanging from the cover (heat-set inserts or self-tapping).
//
//  Board data (positions, heights) lives in pandore_board.scad.
//  Licence: CERN-OHL-S-2.0, like the rest of the Pandore hardware.
// =====================================================================

/* [View] */
// What to show / export
part = "assembly"; // [assembly, cover, base, back_panel, cover_left, cover_right, base_left, base_right, plungers, hatch, knobs]
// Ghost of the populated board (from the friend's assembly)
show_board = true;
// Ghost of mating plugs and cables
show_plugs = false;
show_cover = true;
show_panel = true;
show_base = true;
// Cover transparency in the assembly view
cover_alpha = 0.6; // [0.1:0.05:1]
// Lift the cover (and plungers/hatch) to look inside
explode = 0; // [0:1:120]
// Slice the assembly to inspect clearances
section_cut = false;
section_axis = "y"; // [x, y]
section_x = 136; // [-5:1:265]
section_y = 60; // [-5:1:120]
// Lay exported parts flat for printing (cover upside down)
print_orient = true;

/* [Form factor] */
// Wall thickness
wall = 2.5; // [1.6:0.1:4]
// Top plate thickness
top_t = 2.5; // [1.6:0.1:4]
// Floor thickness
floor_t = 2.5; // [1.6:0.1:4]
// Vertical edge radius
corner_r = 6; // [0.5:0.5:20]
// Chamfer on the top perimeter
top_chamfer = 2; // [0:0.25:6]
// Chamfer on the bottom perimeter
bottom_chamfer = 1; // [0:0.25:4]
// Interior height above PCB top, at the BACK (line-out jack needs 31)
main_height = 34; // [32:0.5:60]
// Lower the FRONT edge of the top to get a wedge (cooler needs ~26 at the front)
front_drop = 0; // [0:0.5:25]
// Extra room around the board (moves walls outward)
extra_left = 0; // [0:0.5:30]
extra_right = 0; // [0:0.5:30]
extra_front = 0; // [0:0.5:40]
extra_back = 0; // [0:0.5:30]

/* [Control deck] */
// Lowered deck on the right holding encoder, OLED and buttons
deck_enable = true;
// Where the deck starts (x, board coords). Keep >= 194 so its step wall clears the UART/I2C header wires
deck_x = 195; // [168:1:240]
// Deck interior height above PCB top (USB stacks need 16.4)
deck_height = 19.5; // [17.5:0.5:40]
// Sunken well around the encoder so the knob sits low
dimple_enable = true;
dimple_d = 22; // [16:1:30]
// Well floor interior height (encoder body is ~8 tall)
dimple_height = 11; // [8:0.5:20]
// Encoder hole (Ø9.6 passes the M9 bushing)
enc_hole_d = 9.6; // [6.5:0.1:12]

/* [Openings and panels] */
// Back wall as a separate panel: closed round holes for combos and pot.
// Slide it onto the jack noses, lower board + panel onto the base, drop the cover.
back_panel = true;
// Height of the base / cover lips that hold the panel's bottom and top edges
panel_flange = 2.5; // [1:0.25:5]
panel_lip = 1.5; // [0.8:0.1:3]
panel_clr = 0.25; // [0.1:0.05:0.6]
// M3 holes on the Neutrik D-size ears of the combo jacks (verify on your jacks)
combo_screws = true;
// Extra clearance added to every wall opening (total, both sides)
open_clr = 1.0; // [0:0.1:3]
// One long slot for the DIO + AIO headers instead of two
merge_io_slot = true;
teensy_port = true;
// Wire slot for the V5 / V3.3 screw terminals (front)
terminal_slot = true;
// Slot in the front wall for jumper wires from the GPIO headers
gpio_slot = true;
// Vents in the front wall in front of the Mu cooler
front_vents = true;
// Vents in the floor under the NVMe SSD
floor_vents = true;
// Fan intake grille above the Mu cooler
fan_grille = "slots"; // [slots, holes, none]
grille_d = 46; // [30:1:70]
// Removable hatch over the Teensy / GPIO area
dev_window = true;
// Light windows over the status LEDs
led_windows = true;
// Holes + printed plungers for the 4 tact switches
button_plungers = true;
// Cable hole above the RGBA (WS2812) header J26
rgba_hole = true;
// Counterbore around the volume pot shaft so a knob sits lower
pot_recess = true;
pot_recess_d = 12; // [9:0.5:16]
pot_recess_depth = 1.2; // [0:0.1:2]

/* [OLED] */
oled_window = true;
// Panel centre (board coords). Default sits right above its ZIF (J25)
oled_x = 230; // [200:0.5:256]
oled_y = 97; // [60:0.5:108]
oled_rot = 0; // [0, 90]
// Active-area offset inside the panel module
oled_aa_dx = 0; // [-4:0.1:4]
oled_aa_dy = 1.5; // [-4:0.1:4]

/* [Labels] */
labels = true;
label_size = 2.8; // [2:0.1:5]
// raised = letters stand proud of the top; engraved = grooves; inset = raised letters
// sitting in a shallow pocket, flush with the top (prints flat with the cover upside down)
label_style = "raised"; // [raised, engraved, inset]
// Letter height (raised / inset) or groove depth (engraved)
label_depth = 0.6; // [0.2:0.1:1.5]
logo = true;
logo_text = "PANDORE";
logo_size = 12; // [6:0.5:24]
// Logo centre x; 0 = centred on the main (raised) top
logo_x = 0; // [0:1:180]
logo_y = 76; // [45:1:100]
sub_text = "dev case  ·  rev A0";

/* [Mounting] */
// Job of each PCB mounting hole.
//  board = PCB screwed down to the base: heat-set insert in the standoff, short screw from the top.
//  cover = screw from under the base, through standoff + PCB, into a cover column.
// MNT1 back-right (beside the 12 V jack)
mnt1 = "board"; // [board, cover]
// MNT2 front-right
mnt2 = "cover"; // [board, cover]
// MNT3 front, right of the Mu module
mnt3 = "cover"; // [board, cover]
// MNT4 front, left of the PWR button
mnt4 = "board"; // [board, cover]
// MNT5 front-left
mnt5 = "cover"; // [board, cover]
// MNT6 back-left, under the volume-pot shaft (no room for a cover column)
mnt6 = "board"; // [board, cover]
// MNT7 back, between IN 1 and MIDI OUT
mnt7 = "board"; // [board, cover]
// MNT8 back, between MIDI IN and ETH 1
mnt8 = "cover"; // [board, cover]

/* [Fit and hardware] */
// Gaps between PCB edge and inner wall face (back is set by the combo-jack shoulders)
gap_left = 0.6; // [0.3:0.1:3]
gap_right = 0.6; // [0.3:0.1:3]
gap_front = 1.0; // [0.3:0.1:6]
gap_back = 2.7; // [2.2:0.1:8]
// PCB underside above floor top (NVMe hangs 8.8 below the PCB)
standoff_h = 11.5; // [9:0.5:25]
standoff_d = 7; // [5.5:0.5:10]
// Base/cover split height below the PCB underside
split_below_pcb = 0.4; // [0:0.1:3]
// Alignment lip from the base into the cover wall
lip_h = 2; // [0:0.5:5]
lip_clr = 0.3; // [0.1:0.05:0.6]
screw_mode = "insert"; // [insert, selftap]
insert_d = 4.0; // [3.2:0.1:5]
insert_len = 5.5; // [3:0.5:8]
selftap_d = 2.6; // [2.2:0.1:3]
// Thinnest wall allowed around a heat-set insert; thinner columns get a self-tap pilot instead
insert_min_wall = 1.4; // [0.8:0.1:3]
m3_clear = 3.4; // [3.1:0.1:3.8]
head_d = 6.2; // [5.5:0.1:7]
head_h = 3.2; // [2:0.1:5]
feet = true;
feet_d = 10.5; // [6:0.5:20]
// Button plungers
plunger_d = 3.5; // [2.5:0.1:5]
plunger_proud = 1.5; // [0:0.5:5]
plunger_guide = 6; // [0:0.5:12]

/* [Print] */
// Printer bed width; the shells are split with a glued lap joint when wider
bed_x = 270; // [180:1:400]   QIDI Q2 = 270 x 270
split_mode = "auto"; // [auto, always, never]
// Seam position; 0 = on the deck step (left half then prints flat with no supports)
split_x = 0; // [0:1:240]
lap = 6; // [0:1:16]

/* [Hidden] */
include <pandore_board.scad>

$fa = 6;
$fs = 0.5;
FONT = "Liberation Sans:style=Bold";
EPS = 0.01;
CVX = 1;   // OpenCSG convexity hint (values > 1 make the cover vanish in F5 on 2021.01)

// ---------------------------------------------------------------- derived
gl = gap_left + extra_left;
gr = gap_right + extra_right;
gf = gap_front + extra_front;
gb = gap_back + extra_back;

X0 = -gl - wall;
X1 = PCB_W + gr + wall;
Y0 = -gf - wall;
Y1 = PCB_D + gb + wall;
ZB = -PCB_T - standoff_h - floor_t;          // underside of the base
ZS = -PCB_T - split_below_pcb;               // base / cover split
TOPB = main_height + top_t;                  // top surface, back
TOPF = TOPB - front_drop;                    // top surface, front
DECK_TOP = deck_height + top_t;
DIMPLE_TOP = dimple_height + top_t;
FLOOR_TOP = ZB + floor_t;
OUT_W = X1 - X0;
OUT_D = Y1 - Y0;
OUT_H = TOPB - ZB;
DO_SPLIT = split_mode == "always" || (split_mode == "auto" && OUT_W > bed_x);
DIMPLE_ON = deck_enable && dimple_enable;
SPLIT_X = split_x > 0 ? split_x : (deck_enable ? deck_x : 166);

YI = PCB_D + gb;                 // inner face of the back wall
YM = YI + wall / 2;               // mid-plane: panel flange is the inner half
PX0 = -gl;
PX1 = PCB_W + gr;
STEP_X = deck_enable ? deck_x - wall : 1e4;

function clamp01(t) = min(1, max(0, t));
function main_top(y) = TOPF + (TOPB - TOPF) * clamp01((y - (Y0 + corner_r)) / ((Y1 - corner_r) - (Y0 + corner_r)));
function in_dimple(x, y, extra) = DIMPLE_ON && norm([x - ENC_XY[0], y - ENC_XY[1]]) < dimple_d / 2 + extra;
function top_out(x, y) = in_dimple(x, y, 0) ? DIMPLE_TOP
                       : (deck_enable && x >= deck_x) ? min(DECK_TOP, main_top(y)) : main_top(y);
function top_in(x, y) = in_dimple(x, y, wall) ? dimple_height
                      : (deck_enable && x >= deck_x - wall) ? min(deck_height, main_top(y) - top_t)
                      : main_top(y) - top_t;
function ceil_at(x) = x >= STEP_X ? min(deck_height, main_top(YI) - top_t) : main_top(YI) - top_t;
function open_top(r) = r[7] == "circle" ? r[10] + (r[8] + open_clr) / 2
                     : r[10] + (r[9] + open_clr) / 2;
ROLES = [mnt1, mnt2, mnt3, mnt4, mnt5, mnt6, mnt7, mnt8];
function is_cover(i) = ROLES[i] == "cover" && MOUNTS[i][2] > 0;   // MNT6 can't carry a column
// half the logo width (Liberation Sans Bold, letter spacing 1.6: measured 120 mm for PANDORE @ 12)
LOGO_HW = len(logo_text) * logo_size * 0.45 * 1.6;
LOGO_MIN = X0 + 8 + LOGO_HW;                                   // keep the whole word on the
LOGO_MAX = (deck_enable ? deck_x - wall : X1) - 8 - LOGO_HW;   // raised top, clear of edge and step
LOGO_X = LOGO_MIN > LOGO_MAX ? (LOGO_MIN + LOGO_MAX) / 2
       : logo_x > 0 ? min(max(logo_x, LOGO_MIN), LOGO_MAX)
       : (LOGO_MIN + LOGO_MAX) / 2;
// heat-set insert only where the column wall around it stays thick enough
function uses_insert(m) = screw_mode == "insert" && (m[2] - insert_d) / 2 >= insert_min_wall;
// screw length from the counterbore floor up to the wanted tip height above the PCB top
function screw_len(tip) = floor_t - head_h + standoff_h + PCB_T + tip;
function side_gap(s) = s == "back" ? gb : s == "front" ? gf : s == "right" ? gr : gl;
TILT = atan((TOPB - TOPF) / ((Y1 - corner_r) - (Y0 + corner_r)));

// ---------------------------------------------------------------- openings list
function keep_row(r) =
    (r[0] == "TEENSY") ? teensy_port :
    (r[0] == "TERM")   ? terminal_slot :
    (r[0] == "DIO" || r[0] == "AIO") ? !merge_io_slot : true;

GPIO_SLOT_Z0 = 11;
GPIO_SLOT_Z1 = main_top(Y0) - top_t - 5;
VENT_ROWS = [for (x = [114 : 5 : 159]) ["VENT", "front", x, "rect", 0, 0, 0, "rect", 2.6, 15, 14, 0, ""]];
ALL_OPENINGS = concat(
    [for (r = OPENINGS) if (keep_row(r)) r],
    merge_io_slot ? [IO_SLOT] : [],
    gpio_slot ? [["GPIO", "front", 46, "rect", 0, 0, 0, "rect", 68,
                  GPIO_SLOT_Z1 - GPIO_SLOT_Z0, (GPIO_SLOT_Z0 + GPIO_SLOT_Z1) / 2, 0, ""]] : [],
    front_vents ? VENT_ROWS : []
);

// =====================================================================
//  Clearance report (shown in the console on every F5 / F6)
// =====================================================================
module report() {
    echo(str("PANDORE CASE  outer ", OUT_W, " x ", OUT_D, " x ", OUT_H, " mm"));
    if (DO_SPLIT) echo(str("  split for printing at x = ", SPLIT_X, " (pieces ",
        SPLIT_X + lap / 2 - X0, " and ", X1 - SPLIT_X + lap / 2, " mm wide)"));
    if (main_height < TALLEST_BACK + 0.8)
        echo("WARNING: main_height too low for the stacked line-out jack (31 mm)");
    if (main_top(COOLER_RECT[1]) - top_t < COOLER_TOP + 1)
        echo(str("WARNING: front_drop too big — top hits the Mu cooler (needs ",
                 COOLER_TOP + 1, ", has ", main_top(COOLER_RECT[1]) - top_t, ")"));
    if (deck_enable && deck_height < USB_TOP + 0.5)
        echo("WARNING: deck_height collides with the USB-A stacks");
    if (deck_enable && deck_x < COOLER_RECT[2] + 2)
        echo("WARNING: deck starts over the Mu cooler");
    if (FLOOR_TOP > SSD_BOTTOM - 1.5)
        echo("WARNING: standoff_h too short for the NVMe SSD underneath");
    if (logo && logo_x > 0 && abs(LOGO_X - logo_x) > 0.01)
        echo(str("  logo_x ", logo_x, " would push the logo off the top: using ", LOGO_X));
    if (logo && LOGO_MIN > LOGO_MAX)
        echo("WARNING: logo_size too big for the raised top");
    enc_proud = ENC_TOP - (DIMPLE_ON ? DIMPLE_TOP : deck_enable ? DECK_TOP : TOPB);
    echo(str("  encoder shaft above its surface: ", enc_proud, " mm",
             enc_proud < 6 ? "   <- WARNING: short for a knob" : ""));
    pot_proud = 9.2 - (gb + wall) + (pot_recess ? pot_recess_depth : 0);
    echo(str("  volume-pot shaft beyond the back wall: ", pot_proud, " mm"));
    if (back_panel) {
        for (r = ALL_OPENINGS) if (r[1] == "back" && open_top(r) > ceil_at(r[2]) - panel_lip - 0.4)
            echo(str("WARNING: back opening ", r[0], " reaches the panel's top lip — raise ",
                     r[2] >= STEP_X ? "deck_height" : "main_height"));
        if (OUT_W > bed_x) echo(str("  back panel is ", OUT_W, " mm long: print it diagonally"));
    }
    // screw per mounting hole (MOUNTS order = MNT1..MNT8)
    for (i = [0 : len(MOUNTS) - 1]) {
        m = MOUNTS[i];
        echo(str("  MNT", i + 1, ": ",
            !is_cover(i)    ? str("board  M3 x 6 button head from the top, into a heat-set insert in the base standoff",
                                  ROLES[i] == "cover" ? "   <- WARNING: no room for a cover column here" : "")
          : uses_insert(m)  ? str("cover  M3 x ~", screw_len(insert_len - 0.5), " from below, into a heat-set insert in the cover column")
          :                   str("cover  M3 x ~", screw_len(8), " from below, self-tapping into a ", selftap_d, " mm pilot")));
    }
    if ((standoff_d - insert_d) / 2 < insert_min_wall)
        echo("WARNING: standoff_d too thin for the base heat-set inserts");
}
report();

// =====================================================================
//  Envelope
// =====================================================================
// 2D outline offset by o (outward +)
module outline2d(o) {
    rr = max(corner_r + o, 0.2);
    hull() for (x = [X0 - o + rr, X1 + o - rr], y = [Y0 - o + rr, Y1 + o - rr])
        translate([x, y]) circle(r = rr);
}

// Solid envelope offset by o (xy), ot (top), ob (bottom). Includes deck + well.
module shell_volume(o, ot, ob) {
    rr = max(corner_r + o, 0.2);
    ch = max(top_chamfer + min(ot, 0), 0);
    cb = max(bottom_chamfer + min(ob, 0), 0);
    zb = ZB - ob;
    difference() {
        hull() for (x = [X0 - o + rr, X1 + o - rr], y = [Y0 - o + rr, Y1 + o - rr]) {
            zt = (y > (Y0 + Y1) / 2 ? TOPB : TOPF) + ot;
            translate([x, y, zb]) {
                if (cb > EPS) cylinder(r1 = max(rr - cb, 0.1), r2 = rr, h = cb);
                translate([0, 0, cb]) cylinder(r = rr, h = zt - zb - cb - ch);
                if (ch > EPS) translate([0, 0, zt - zb - ch]) cylinder(r1 = rr, r2 = max(rr - ch, 0.1), h = ch);
            }
        }
        if (deck_enable) translate([deck_x + o, Y0 - 50, DECK_TOP + ot]) cube([600, 600, 300]);
        if (DIMPLE_ON) translate([ENC_XY[0], ENC_XY[1], DIMPLE_TOP + ot])
            cylinder(d = dimple_d - 2 * o, h = 300, $fn = 72);
    }
}

module shell() {
    difference() {
        shell_volume(0, 0, 0);
        shell_volume(-wall, -top_t, -floor_t);
    }
}

// =====================================================================
//  Wall openings
// =====================================================================
module shape2d(shape, a, b, zc, u, c) {
    if (shape == "circle" && a > 0) translate([u, zc]) circle(d = a + c);
    else if (shape == "rect" && a > 0)
        translate([u, zc]) offset(r = 0.8) square([max(a + c - 1.6, 0.1), max(b + c - 1.6, 0.1)], center = true);
}

module notch(dir) {
    if (dir == 0) children();
    else hull() { children(); translate([0, dir * 400]) children(); }
}

// mode: "cover" (notch down) or "base" (notch up)
module opening2d(r, mode) {
    protr = r[11] > side_gap(r[1]) - 0.3;
    notch(protr ? (mode == "cover" ? -1 : 1) : 0) union() {
        if (protr) shape2d(r[3], r[4], r[5], r[6], r[2], open_clr);
        shape2d(r[7], r[8], r[9], r[10], r[2], open_clr);
    }
}

// extrude a 2D (u, z) profile through one wall
module through_wall(side, depth = 0) {
    d = depth > 0 ? depth : wall + 2;
    if (side == "back")       translate([0, PCB_D + gb + wall + 1, 0]) rotate([90, 0, 0]) linear_extrude(d, convexity = CVX) children();
    else if (side == "front") translate([0, -gf + 1, 0])                rotate([90, 0, 0]) linear_extrude(d, convexity = CVX) children();
    else if (side == "right") translate([PCB_W + gr - 1, 0, 0])        rotate([90, 0, 90]) linear_extrude(d, convexity = CVX) children();
    else if (side == "left")  translate([X0 - 1, 0, 0])                 rotate([90, 0, 90]) linear_extrude(d, convexity = CVX) children();
}

// one extrusion per wall keeps the F5 preview light
module wall_openings(mode) {
    for (sd = ["back", "front", "right", "left"]) if (!(back_panel && sd == "back"))
        through_wall(sd) union() for (r = ALL_OPENINGS) if (r[1] == sd) opening2d(r, mode);
    if (pot_recess && mode == "cover" && !back_panel)
        through_wall("back", 1 + pot_recess_depth) translate([5.9, 6.53]) circle(d = pot_recess_d);
}

// =====================================================================
//  Removable back panel
//  Centre = full wall thickness. Flange = inner half, wider/taller, sits
//  behind an outer-half lip of the base (bottom) and the cover (top).
// =====================================================================
// box from x0..x1 whose top follows the ceiling profile (+ dtop)
module pbox(x0, x1, y0, y1, z0, dtop) {
    xs = min(max(STEP_X, x0), x1);
    if (xs > x0) translate([x0, y0, z0]) cube([xs - x0 + (x1 > xs ? 0.02 : 0), y1 - y0, ceil_at(x0) + dtop - z0]);
    if (x1 > xs) translate([xs, y0, z0]) cube([x1 - xs, y1 - y0, ceil_at(x1) + dtop - z0]);
}

// c = 0: the panel itself.  c > 0: the pocket cut into cover and base.
module panel_solid(c) {
    side = wall - panel_clr;   // flange reaches into the side walls
    pbox(PX0 - c, PX1 + c, c > 0 ? YI - 1 : YI, c > 0 ? Y1 + 1 : Y1,
         FLOOR_TOP + panel_flange - c, -panel_lip + c);
    ext = c > 0 ? 1 : 0;       // push pocket faces off the outer walls (no coplanar faces)
    pbox(PX0 - side - c - ext, PX1 + side + c + ext, c > 0 ? YI - ($preview ? 0.3 : EPS) : YI, YM + c,
         c > 0 ? FLOOR_TOP - 0.3 : FLOOR_TOP + 0.15, c > 0 ? 0.3 : -0.15);
}

module back_panel_part() {
    difference() {
        intersection() { panel_solid(0); translate([0, 0, ZB - 1]) linear_extrude(OUT_H + 2) outline2d(0); }
        through_wall("back") union() for (r = ALL_OPENINGS) if (r[1] == "back") {
            if (r[11] > gb - 0.3) shape2d(r[3], r[4], r[5], r[6], r[2], open_clr);
            shape2d(r[7], r[8], r[9], r[10], r[2], open_clr);
        }
        if (pot_recess) through_wall("back", 1 + pot_recess_depth) translate([5.9, 6.53]) circle(d = pot_recess_d);
        if (combo_screws) through_wall("back") for (r = ALL_OPENINGS) if (r[0] == "IN1" || r[0] == "IN2")
            for (sg = [-1, 1]) translate([r[2] + sg * 9.5, r[6] + sg * 12]) circle(d = 3.3);
    }
}

// =====================================================================
//  Top-plate features
// =====================================================================
// vertical prism through the top plate at (x, y)
module top_prism(x, y) {
    translate([0, 0, top_in(x, y) - 0.6]) linear_extrude(60) children();
}

module grille2d() {
    r = grille_d / 2;
    if (fan_grille == "slots") {
        pitch = 4.6; sw = 2.6;
        for (i = [-floor(r / pitch) : floor(r / pitch)]) {
            x = i * pitch;
            L = sqrt(max(r * r - x * x, 0)) - sw;
            if (L > 1) hull() { translate([x, -L]) circle(d = sw); translate([x, L]) circle(d = sw); }
        }
    } else if (fan_grille == "holes") {
        p = 5;
        for (i = [-10 : 10], j = [-10 : 10]) {
            x = i * p + (j % 2) * p / 2; y = j * p * 0.866;
            if (norm([x, y]) < r - 2) translate([x, y]) circle(d = 3.6, $fn = 6);
        }
    }
}

// dev window geometry [x0, y0, x1, y1]
DEVWIN = [10, 1.5, 80, 44];
DEV_LEDGE = 2.5;
HATCH_T = 1.5;

module oled_place() {
    translate([oled_x, oled_y]) rotate(oled_rot) children();
}

module top_cuts() {
    // fan intake
    if (fan_grille != "none")
        top_prism(FAN_XY[0], FAN_XY[1]) translate(FAN_XY) grille2d();
    // plungers
    if (button_plungers)
        for (b = BUTTONS) translate([b[0], b[1], top_in(b[0], b[1]) - plunger_guide - 1])
            cylinder(d = plunger_d + 0.6, h = 60);
    // LED light windows
    if (led_windows)
        for (l = LED_WINDOWS) top_prism(l[0], l[1])
            translate([l[0], l[1]]) offset(r = 0.6) square([max(l[2] - 1.2, 0.2), max(l[3] - 1.2, 0.2)], center = true);
    // dev window + ledge pocket (follows the slope)
    if (dev_window) {
        top_prism(DEVWIN[0], DEVWIN[1]) translate([DEVWIN[0], DEVWIN[1]]) offset(r = 1)
            square([DEVWIN[2] - DEVWIN[0] - 2, DEVWIN[3] - DEVWIN[1] - 2]) ;
        hull() for (yy = [DEVWIN[1] - DEV_LEDGE, DEVWIN[3] + DEV_LEDGE])
            translate([DEVWIN[0] - DEV_LEDGE, yy, main_top(yy) - HATCH_T])
                cube([DEVWIN[2] - DEVWIN[0] + 2 * DEV_LEDGE, EPS, 30]);
    }
    // encoder
    top_prism(ENC_XY[0], ENC_XY[1]) translate(ENC_XY) circle(d = enc_hole_d);
    // OLED window + panel pocket under the deck
    if (oled_window) {
        top_prism(oled_x, oled_y) oled_place() translate([oled_aa_dx, oled_aa_dy])
            square([35.05 + 0.8, 17.51 + 0.8], center = true);
        translate([0, 0, top_in(oled_x, oled_y) - 0.5])
            linear_extrude(0.5 + 1.6) oled_place() square([42.04 + 0.6, 27.22 + 0.6], center = true);
    }
    // RGBA cable hole
    if (rgba_hole) top_prism(241.2, 12.1) translate([241.2, 12.1]) circle(d = 10);
    // grooves for engraved labels, pockets for inset labels
    labels_cut();
}

// keep a horizontal label entirely on one side of the deck step (approximate text width)
function nudge(e) = let(hw = len(e[2]) * e[3] * 0.45 * e[5], x = e[0])
    (!deck_enable || e[4] != 0) ? e :
    (x < deck_x && x + hw > deck_x - 1.5) ? [deck_x - 1.5 - hw, e[1], e[2], e[3], e[4], e[5]] :
    (x >= deck_x && x - hw < deck_x + 1.5) ? [deck_x + 1.5 + hw, e[1], e[2], e[3], e[4], e[5]] : e;

// every label on the top: [x, y, text, size, rotation, letter spacing]
function label_list() = [for (e = raw_labels()) nudge(e)];
function raw_labels() = let(inset = top_chamfer + label_size * 0.9 + 1.2) concat(
  !labels ? [] : concat(
    [for (r = ALL_OPENINGS) if (r[12] != "")
        r[1] == "back"  ? [r[2], Y1 - inset, r[12], label_size, 0, 1] :
        r[1] == "front" ? [r[2], Y0 + inset, r[12], label_size, 0, 1] :
        r[1] == "right" ? [X1 - inset, r[2], r[12], label_size, 90, 1] :
                          [X0 + inset, r[2], r[12], label_size, 90, 1]],
    // group labels, one column further in
    [[X1 - inset - label_size * 1.7, 33.25, "RTIO",  label_size, 90, 1],    // DIO + AIO headers
     [X1 - inset - label_size * 1.7, 70.4,  "GROVE", label_size, 90, 1]],   // J18 (B) + J17 (A)
    button_plungers ? [for (b = BUTTONS) [b[0] + (b[1] < 10 ? 5.6 : -6), b[1], b[2], label_size * 0.75, 0, 1]] : []),
  !logo ? [] : [[LOGO_X, logo_y, logo_text, logo_size, 0, 1.6],
                [LOGO_X, logo_y - logo_size * 0.95, sub_text, logo_size * 0.3, 0, 1]]
);
function in_list(x, l) = len([for (a = l) if (abs(a - x) < 0.01) 1]) > 0;
function uniq(v, acc = [], i = 0) = i == len(v) ? acc : uniq(v, in_list(v[i], acc) ? acc : concat(acc, [v[i]]), i + 1);

// 2D letters of every label sitting on the surface at height z
module glyphs_at(z, grow = 0) {
    L = label_list();
    intersection() {
        for (e = L) if (abs(top_out(e[0], e[1]) - z) < 0.01)
            translate([e[0], e[1]]) rotate(e[4]) offset(delta = grow)
                text(e[2], size = e[3], font = FONT, halign = "center", valign = "center", spacing = e[5]);
        // never let letters hang over a different surface level
        if (deck_enable && abs(z - top_out(deck_x + 5, Y1 - 10)) < 0.01)
            translate([deck_x + 0.5, -500]) square([1000, 1000]);
        else if (deck_enable) translate([-500, -500]) square([500 + deck_x - 0.5, 1000]);
        else translate([-500, -500]) square([1000, 1000]);
    }
}
function label_levels() = uniq([for (e = label_list()) top_out(e[0], e[1])]);

// one extrusion per surface height keeps the F5 preview light
module labels_cut() {
    for (z = label_levels()) {
        if (label_style == "engraved")
            translate([0, 0, z - label_depth]) linear_extrude(label_depth + 10, convexity = CVX) glyphs_at(z);
        if (label_style == "inset")      // pocket around each word
            translate([0, 0, z - label_depth]) linear_extrude(label_depth + 10, convexity = CVX) glyphs_at(z, 1.0);
    }
}
module labels_add() {
    for (z = label_levels()) {
        if (label_style == "raised")     // rooted 0.5 mm into the plate (clear of the OLED pocket under the deck)
            translate([0, 0, z - 0.5]) linear_extrude(0.5 + label_depth, convexity = CVX) glyphs_at(z);
        if (label_style == "inset")      // letters back up to the surface
            translate([0, 0, z - label_depth - 0.01]) linear_extrude(label_depth + 0.01, convexity = CVX) glyphs_at(z);
    }
}

// =====================================================================
//  Cover
// =====================================================================
module columns() {
    for (i = [0 : len(MOUNTS) - 1]) if (is_cover(i)) let(m = MOUNTS[i])
        translate([m[0], m[1], 0]) cylinder(d = m[2], h = top_in(m[0], m[1]) + 0.3);
}

module column_holes() {
    for (i = [0 : len(MOUNTS) - 1]) if (is_cover(i)) let(m = MOUNTS[i]) translate([m[0], m[1], -EPS]) {
        if (uses_insert(m)) {
            cylinder(d = insert_d, h = insert_len + 0.5);
            cylinder(d1 = insert_d + 0.8, d2 = insert_d, h = 0.4);
        } else
            cylinder(d = selftap_d, h = min(12, top_in(m[0], m[1]) - 1.2));
    }
}

module plunger_guides() {
    if (button_plungers && plunger_guide > 0)
        for (b = BUTTONS) translate([b[0], b[1], top_in(b[0], b[1]) - plunger_guide])
            cylinder(d = plunger_d + 3.4, h = plunger_guide + 0.3);
}

module cover() {
    union() {
    difference() {
        union() {
            intersection() {
                shell();
                translate([-500, -500, ZS]) cube([1000, 1000, 500]);
            }
            intersection() {
                union() { columns(); plunger_guides(); }
                shell_volume(0, 0, 0);
            }
        }
        // lip groove
        if (lip_h > 0) translate([0, 0, ZS - 1]) linear_extrude(lip_h + lip_clr + 1)
            difference() { outline2d(-wall / 2 + lip_clr / 2); outline2d(-wall - 2); }
        wall_openings("cover");
        if (back_panel) panel_solid(panel_clr);
        top_cuts();
        column_holes();
    }
    labels_add();
    }
}

// =====================================================================
//  Base
// =====================================================================
module standoffs() {
    for (m = MOUNTS) translate([m[0], m[1], FLOOR_TOP - EPS])
        cylinder(d = standoff_d, h = standoff_h + EPS);
}

module keepouts() {
    for (k = BOTTOM_KEEPOUTS) translate(k[0]) cube(k[1] - k[0]);
}

module base() {
    difference() {
        union() {
            intersection() {
                shell();
                translate([-500, -500, ZS - 500]) cube([1000, 1000, 500]);
            }
            difference() { standoffs(); keepouts(); }
            if (lip_h > 0) translate([0, 0, ZS - EPS]) linear_extrude(lip_h + EPS)
                difference() { outline2d(-wall / 2 - lip_clr / 2); outline2d(-wall); }
        }
        wall_openings("base");
        if (back_panel) panel_solid(panel_clr);
        for (i = [0 : len(MOUNTS) - 1]) let(m = MOUNTS[i]) {
            if (is_cover(i)) translate([m[0], m[1], ZB - 1]) {
                // through hole + recessed head for the screw into the cover column
                cylinder(d = m3_clear, h = 100);
                cylinder(d = head_d, h = head_h + 1);
            } else translate([m[0], m[1], -PCB_T + EPS]) {
                // heat-set insert at the top of the standoff, pressed in from above
                translate([0, 0, -(insert_len + 0.5)]) cylinder(d = insert_d, h = insert_len + 0.5 + 1);
                translate([0, 0, -0.4]) cylinder(d1 = insert_d, d2 = insert_d + 0.8, h = 0.4 + 1);
            }
        }
        if (feet) for (x = [X0 + 14, X1 - 14], y = [Y0 + 14, Y1 - 14])
            translate([x, y, ZB - 1]) cylinder(d = feet_d, h = 1 + 1.2);
        if (floor_vents)
            for (x = [142 : 6 : 212]) translate([x, 10, ZB - 1])
                hull() { cylinder(d = 3, h = floor_t + 2); translate([0, 17, 0]) cylinder(d = 3, h = floor_t + 2); }
        // underside text (mirrored so it reads from below)
        translate([60, Y0 + OUT_D / 2, ZB - EPS]) linear_extrude(0.5) mirror([1, 0, 0])
            text("PANDORE · dev case · CERN-OHL-S-2.0", size = 5, font = FONT, halign = "center", valign = "center");
    }
}

// =====================================================================
//  Print splitting (stepped lap joint: inner half of every wall/plate
//  continues into the other piece; glue it)
// =====================================================================
module left_region() {
    union() {
        translate([-1000, -1000, -1000]) cube([1000 + SPLIT_X - lap / 2, 2000, 2000]);
        intersection() {
            translate([SPLIT_X - lap / 2, -1000, -1000]) cube([max(lap, EPS), 2000, 2000]);
            shell_volume(-wall / 2, -top_t / 2, -floor_t / 2);
        }
    }
}
module split_left() { intersection() { children(); left_region(); } }
module split_right() { difference() { children(); left_region(); } }

// =====================================================================
//  Small parts
// =====================================================================
module plunger(b) {
    x = b[0]; y = b[1];
    zt = top_out(x, y) + plunger_proud;
    zb = SWITCH_H + 0.4;
    zf = top_in(x, y) - plunger_guide - 1.2 - 0.3;   // flange under the guide
    translate([x, y, 0]) {
        translate([0, 0, zb]) cylinder(d = plunger_d - 1, h = 1.2);
        translate([0, 0, zb + 1]) cylinder(d = plunger_d, h = zt - zb - 1 - 0.6);
        translate([0, 0, zt - 0.6]) cylinder(d1 = plunger_d, d2 = plunger_d - 1.2, h = 0.6);
        translate([0, 0, zf]) cylinder(d = plunger_d + 3, h = 1.2);
    }
}

module hatch() {
    w = DEVWIN[2] - DEVWIN[0] + 2 * DEV_LEDGE - 0.5;
    d = DEVWIN[3] - DEVWIN[1] + 2 * DEV_LEDGE - 0.5;
    difference() {
        cube([w, d, HATCH_T - 0.15]);
        translate([w / 2, d - 6, -1]) hull() { translate([-7, 0, 0]) cylinder(d = 7, h = 5); translate([7, 0, 0]) cylinder(d = 7, h = 5); }
        if (label_style != "raised")
            translate([w / 2, d / 2 - 3, HATCH_T - 0.15 - 0.4]) linear_extrude(1)
                text("GPIO · TEENSY", size = 5, font = FONT, halign = "center", valign = "center");
    }
    if (label_style == "raised")
        translate([w / 2, d / 2 - 3, HATCH_T - 0.15 - EPS]) linear_extrude(label_depth + EPS)
            text("GPIO · TEENSY", size = 5, font = FONT, halign = "center", valign = "center");
}

module knob(d, h, bore_depth, label = "") {
    difference() {
        union() {
            cylinder(d = d, h = h - 1, $fn = 64);
            translate([0, 0, h - 1]) cylinder(d1 = d, d2 = d - 2, h = 1, $fn = 64);
            for (a = [0 : 15 : 359]) rotate(a) translate([d / 2, 0, 0]) cylinder(d = 1.2, h = h - 1.5, $fn = 12);
        }
        translate([0, 0, -EPS]) cylinder(d = 5.9, h = bore_depth);          // knurled 6 mm shaft, press fit
        translate([-0.4, -4, -EPS]) cube([0.8, 8, bore_depth * 0.8]);      // flex slit
        translate([0, d / 2 - 2.2, h - 0.6]) cylinder(d = 1.6, h = 1);      // indicator dot
    }
}

// =====================================================================
//  Assembly and parts
// =====================================================================
module section_clip() {
    if (section_cut) intersection() {
        children();
        if (section_axis == "y") translate([-500, section_y, -500]) cube([1000, 500, 1000]);
        else translate([-500 + section_x, -500, -500]) cube([500, 1000, 1000]);
    } else children();
}

module maybe_split(side) {
    if (side == "left") split_left() children();
    else if (side == "right") split_right() children();
    else children();
}

module flip_cover() {
    // raised letters are the highest point of the cover: keep them above the bed
    lift = (label_style == "raised" && len(label_list()) > 0) ? label_depth : 0;
    if (print_orient) translate([0, 0, TOPB + lift]) rotate([180, 0, 0]) children();
    else children();
}
module flat_base() {
    if (print_orient) translate([0, 0, -ZB]) children();
    else children();
}

module assembly() {
    section_clip() {
        if (show_base) color([0.17, 0.17, 0.19]) base();
        if (show_board) ghost_board(show_plugs);
        if (show_cover) translate([0, 0, explode]) color([0.93, 0.91, 0.86, cover_alpha]) cover();
        if (back_panel && show_panel) translate([0, explode * 0.5, 0]) color([0.62, 0.64, 0.68]) back_panel_part();
        if (button_plungers) translate([0, 0, explode * 1.25]) color([0.95, 0.45, 0.1]) for (b = BUTTONS) plunger(b);
        if (dev_window) translate([0, 0, explode * 1.25]) color([0.3, 0.3, 0.32])
            translate([DEVWIN[0] - DEV_LEDGE + 0.25, DEVWIN[1] - DEV_LEDGE + 0.25, main_top(DEVWIN[1]) - HATCH_T])
                rotate([TILT, 0, 0]) hatch();
        if (oled_window) color([0.05, 0.05, 0.05]) translate([0, 0, deck_height + 0.05])
            linear_extrude(1.45) oled_place() square([42.04, 27.22], center = true);
        if (show_board) translate([0, 0, DIMPLE_ON ? DIMPLE_TOP + explode : TOPB]) color([0.15, 0.15, 0.16])
            translate(ENC_XY) knob(18, 15, 11);
    }
}

if (part == "assembly") assembly();
else if (part == "cover")       flip_cover() cover();
else if (part == "cover_left")  flip_cover() split_left() cover();
else if (part == "cover_right") flip_cover() split_right() cover();
else if (part == "base")        flat_base() base();
else if (part == "back_panel") {
    if (print_orient) translate([0, 0, Y1]) rotate([-90, 0, 0]) back_panel_part();
    else back_panel_part();
}
else if (part == "base_left")   flat_base() split_left() base();
else if (part == "base_right")  flat_base() split_right() base();
else if (part == "plungers")
    for (i = [0 : len(BUTTONS) - 1]) translate([i * 10, 0, 0]) {
        b = BUTTONS[i];
        translate([-b[0], -b[1], -(SWITCH_H + 0.4)]) plunger(b);
    }
else if (part == "hatch") hatch();
else if (part == "knobs") { knob(18, 15, 11); translate([26, 0, 0]) knob(13, 10, 5); }
