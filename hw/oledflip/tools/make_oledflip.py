#!/usr/bin/env python3
"""make_oledflip.py - build the oledflip KiCad project the way the other Pandore boards are built.

oledflip is a flex adapter for Pandore Rev A0's J25 (OLED connector, mirrored on A0).
  P1  24 contact fingers that plug into J25, the panel tail's mirror image
  J1  a second GCT FFC2A32-24-T that takes the panel; pad j carries panel pin 25-j
  TP1-TP3  12 V / 3.3 V / ground, to check the insertion before the panel goes in

Everything that can come from the existing boards does, read from git at run time:
  symbols      reekilib_con:hdr-1x24 (as drawn for J25), reekilib_vrt:tp
  footprints   reekilib_con:gct_FFC2A32-24-T (J25), reekilib_vrt:tp_solder
  board setup  layers, stiffener layers, plot settings, net classes and rules of flouflex
  drawing sheet  the RealEE sheet without its logo (this board is not a RealEE design)

Flow, as in KiCad: schematic -> netlist -> board. Then `--release` plots the same file set as
release/flouflex_a0_*_fpc.zip / _fpca.zip.

  python make_oledflip.py                 # writes ../oledflip.kicad_{sch,pcb,pro,dru}
  python make_oledflip.py --release       # + release/oledflip_a0_<date>_fpc.zip and _fpca.zip
  python make_oledflip.py --flex-length 50
"""
import argparse, json, math, os, re, shutil, subprocess, sys, tempfile, uuid, zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
PRJ = os.path.dirname(HERE)                               # hw/oledflip
REPO = os.path.dirname(os.path.dirname(PRJ))
sys.path.insert(0, HERE)
import kiembed                                            # noqa: E402

ap = argparse.ArgumentParser()
# 10 mm: with the display at the case window, the adapter has to stand straight up from J25 and stay under
# the display (paddle top below z = 68 in the case frame). A 35 mm flex has nowhere to go there.
ap.add_argument("--flex-length", type=float, default=10.0, help="free flex between the two stiffeners (mm)")
ap.add_argument("--ref", default="origin/flou", help="git ref holding Laurence's latest boards")
ap.add_argument("--date", default="2026-11-28")
ap.add_argument("--release", action="store_true", help="also plot and zip the release packages")
args = ap.parse_args()

NAME, REV, DATE = "oledflip", "a0", args.date
TEXTVARS = {"address": "", "author": "Filliformes", "corp": "Filliformes", "name": NAME,
            "reviewer": "", "revision": REV, "weburl": "https://github.com/filliformes/pandore"}
WKS = "realee-nologo.kicad_wks"
NS = uuid.uuid5(uuid.NAMESPACE_URL, "https://github.com/filliformes/pandore/hw/oledflip")
U = lambda key: str(uuid.uuid5(NS, key))

KICAD = os.environ.get("KICAD_CLI") or shutil.which("kicad-cli") or r"C:\Program Files\KiCad\10.0\bin\kicad-cli.exe"


def git_show(path):
    r = subprocess.run(["git", "-C", REPO, "show", f"{args.ref}:{path}"], capture_output=True)
    if r.returncode:
        sys.exit(f"cannot read {path} at {args.ref}: {r.stderr.decode().strip()}")
    return r.stdout.decode("utf-8")


def blocks(text, tok):
    i = 0
    while True:
        j = text.find(tok, i)
        if j < 0:
            return
        d = 0; k = j
        while True:
            c = text[k]
            if c == "(":
                d += 1
            elif c == ")":
                d -= 1
                if d == 0:
                    break
            k += 1
        yield text[j:k + 1]
        i = k + 1


def fmt(v):
    s = f"{v:.6f}".rstrip("0").rstrip(".")
    return "0" if s in ("-0", "") else s


def set_prop(text, key, value):
    return re.sub(r'(\(property "%s" )"[^"]*"' % re.escape(key), lambda m: m.group(1) + '"' + value + '"', text, count=1)


def new_uuids(text, key):
    n = [0]

    def rep(m):
        n[0] += 1
        return f'(uuid "{U(f"{key}/{n[0]}")}")'
    return re.sub(r'\(uuid "[0-9a-fA-F-]+"\)', rep, text)


def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)


def kicad(*a, quiet=True):
    r = subprocess.run([KICAD, *a], capture_output=True)
    out = (r.stdout + r.stderr).decode("utf-8", "replace")
    if r.returncode and not quiet:
        print(out)
    return r.returncode, out


# ================================================================== sources (Laurence's files)
mg_sch = git_show("hw/pandore-mgmtmcu.kicad_sch")
cp_sch = git_show("hw/pandore-computer.kicad_sch")
pan_pcb = git_show("hw/pandore.kicad_pcb")
ff_sch = git_show("hw/flou/flouflex/flouflex.kicad_sch")
ff_pcb = git_show("hw/flou/flouflex/flouflex.kicad_pcb")
ff_pro = json.loads(git_show("hw/flou/flouflex/flouflex.kicad_pro"))
ff_dru = git_show("hw/flou/flouflex/flouflex.kicad_dru")

mg_lib = next(blocks(mg_sch, "\n\t(lib_symbols"))
mg_rest = mg_sch[mg_sch.index(mg_lib) + len(mg_lib):]
cp_lib = next(blocks(cp_sch, "\n\t(lib_symbols"))
cp_rest = cp_sch[cp_sch.index(cp_lib) + len(cp_lib):]

LIB_HDR = next(blocks(mg_lib, '\n\t\t(symbol "reekilib_con:hdr-1x24"')).lstrip("\n")
LIB_TP = next(blocks(cp_lib, '\n\t\t(symbol "reekilib_vrt:tp"')).lstrip("\n")
INST_J25 = next(b for b in blocks(mg_rest, "\n\t(symbol") if '"Reference" "J25"' in b).lstrip("\n")
INST_TP = next(b for b in blocks(cp_rest, "\n\t(symbol") if '"Footprint" "reekilib_vrt:tp_solder"' in b).lstrip("\n")
FP_J25 = next(b for b in blocks(pan_pcb, "\n\t(footprint") if '"Reference" "J25"' in b).lstrip("\n")
FP_TP = next(b for b in blocks(pan_pcb, "\n\t(footprint") if '"reekilib_vrt:tp_solder"' in b.split("\n")[1]).lstrip("\n")
DIM = next(b for b in blocks(ff_pcb, "\n\t(dimension") if "(type orthogonal)" in b).lstrip("\n")

# panel pin functions, as Laurence named them on J25
PINS = {}
for pb in blocks(LIB_HDR, "(pin "):
    m = re.match(r'\(pin (\w+) (\w+)', pb)
    PINS[int(re.search(r'\(number "(\d+)"', pb).group(1))] = (re.search(r'\(name "([^"]*)"', pb).group(1), m.group(2))
assert len(PINS) == 24 and PINS[23][0] == "VCC" and PINS[5][0] == "VDD", PINS


# ================================================================== schematic
ROOT = U("sch/root")


def lib_symbol(name, ref, value, footprint, mpn, mfg, link, reverse):
    """hdr-1x24 as an embedded library symbol: all pins passive (the adapter only passes lines through);
    `reverse` gives pin j the function of panel pin 25-j, which is what J1's pads carry."""
    t = LIB_HDR
    short = name.split(":")[-1]
    t = t.replace('(symbol "reekilib_con:hdr-1x24"', f'(symbol "{name}"', 1)
    t = t.replace('(symbol "hdr-1x24_0_1"', f'(symbol "{short}_0_1"').replace('(symbol "hdr-1x24_1_1"', f'(symbol "{short}_1_1"')
    for k, v in (("Reference", ref), ("Value", value), ("Footprint", footprint), ("MPN", mpn), ("MFG", mfg), ("Link", link)):
        t = set_prop(t, k, v)
    out, last = [], 0
    at_of = {int(re.search(r'\(number "(\d+)"', pb).group(1)): re.search(r'\(at [^)]*\)', pb).group(0) for pb in blocks(t, "(pin ")}
    for pb in blocks(t, "(pin "):
        i = t.index(pb, last)
        n = int(re.search(r'\(number "(\d+)"', pb).group(1))
        nb = re.sub(r'^\(pin \w+ (\w+)', r"(pin passive \1", pb)
        nb = re.sub(r'\(alternate ("[^"]*") \w+ (\w+)\)', r"(alternate \1 passive \2)", nb)
        if reverse:                                 # the whole function (name, shape, alternates) moves to pin 25-n
            nb = nb.replace(at_of[n], at_of[25 - n], 1)
            nb = re.sub(r'\(number "\d+"', f'(number "{25 - n}"', nb, count=1)
        out.append(t[last:i]); out.append(nb); last = i + len(pb)
    out.append(t[last:])
    return "".join(out)


def instance(tpl, key, ref, x, y, rot, props, lib_name=None, in_bom=None, ref_at=None, val_at=None, reverse_pins=False):
    t = tpl
    if reverse_pins:                                # alternate pin choices (SCLK, SDIN) follow their function
        t = re.sub(r'\(pin "(\d+)"', lambda q: f'(pin "{25 - int(q.group(1))}"', t)
    m = re.search(r'\(at ([-\d.]+) ([-\d.]+) ([-\d.]+)\)', t)
    ox, oy = float(m.group(1)), float(m.group(2))
    head, tail = t[:m.start()] + f"(at {fmt(x)} {fmt(y)} {rot})", t[m.end():]
    tail = re.sub(r'\(at ([-\d.]+) ([-\d.]+) ([-\d.]+)\)',
                  lambda q: f"(at {fmt(float(q.group(1)) - ox + x)} {fmt(float(q.group(2)) - oy + y)} {q.group(3)})", tail)
    t = head + tail
    for k, v in props.items():
        t = set_prop(t, k, v)
    t = set_prop(t, "Reference", ref)
    for k, at in (("Reference", ref_at), ("Value", val_at)):
        if at:
            t = re.sub(r'(\(property "%s" "[^"]*"\s*)\(at [^)]*\)' % k, lambda q: q.group(1) + f"(at {fmt(at[0])} {fmt(at[1])} 0)", t, count=1)
    if lib_name:
        t = t.replace("(lib_id ", f'(lib_name "{lib_name}")\n\t\t(lib_id ', 1)
    if in_bom is not None:
        t = re.sub(r'\(in_bom \w+\)', f"(in_bom {'yes' if in_bom else 'no'})", t, count=1)
    i = t.index("(instances")
    t = t[:i] + f'(instances\n\t\t\t(project "{NAME}"\n\t\t\t\t(path "/{ROOT}"\n\t\t\t\t\t(reference "{ref}")\n\t\t\t\t\t(unit 1)\n\t\t\t\t)\n\t\t\t)\n\t\t)\n\t)'
    return new_uuids(t, key)


def sym_uuid(inst):
    return re.search(r'\(uuid "([^"]+)"\)', inst).group(1)


def wire(key, x0, y0, x1, y1):
    return (f'\t(wire\n\t\t(pts\n\t\t\t(xy {fmt(x0)} {fmt(y0)}) (xy {fmt(x1)} {fmt(y1)})\n\t\t)\n\t\t(stroke\n\t\t\t(width 0)\n'
            f'\t\t\t(type default)\n\t\t)\n\t\t(uuid "{U(key)}")\n\t)')


def junction(key, x, y):
    return f'\t(junction\n\t\t(at {fmt(x)} {fmt(y)})\n\t\t(diameter 0)\n\t\t(color 0 0 0 0)\n\t\t(uuid "{U(key)}")\n\t)'


def netclass_flag(key, x, y, cls):
    return f'''\t(netclass_flag ""
\t\t(length 1.27)
\t\t(shape diamond)
\t\t(at {fmt(x)} {fmt(y)} 0)
\t\t(fields_autoplaced yes)
\t\t(effects
\t\t\t(font
\t\t\t\t(size 1.016 1.016)
\t\t\t)
\t\t\t(justify left bottom)
\t\t)
\t\t(uuid "{U(key)}")
\t\t(property "Netclass" "{cls}"
\t\t\t(at {fmt(x + 1.0973)} {fmt(y - 1.27)} 0)
\t\t\t(show_name no)
\t\t\t(do_not_autoplace no)
\t\t\t(effects
\t\t\t\t(font
\t\t\t\t\t(size 1.27 1.27)
\t\t\t\t)
\t\t\t\t(justify left)
\t\t\t)
\t\t)
\t\t(property "Component Class" ""
\t\t\t(at 0 0 0)
\t\t\t(show_name no)
\t\t\t(do_not_autoplace no)
\t\t\t(effects
\t\t\t\t(font
\t\t\t\t\t(size 1.27 1.27)
\t\t\t\t\t(italic yes)
\t\t\t\t)
\t\t\t\t(justify left)
\t\t\t)
\t\t)
\t)'''


G = 1.27
SY = 83 * G                        # symbols' centre line
PX, JX = 82 * G, 130 * G           # P1 (turned 180), J1
WX0, WX1 = PX + 7.62, JX - 7.62    # wire ends
line_y = lambda k: SY + 29.21 - 2.54 * (k - 1)     # the wire of panel pin k

FP_TAIL = "oledflip:FPC50P1X24-TAIL"
sch_items = []
P1 = instance(INST_J25, "sch/P1", "P1", PX, SY, 180,
              {"Value": "J25", "Footprint": FP_TAIL, "Datasheet": "https://gct.co/files/drawings/ffc2a32.pdf",
               "Description": "flatflex tail 24pin, mates with gct_FFC2A32-24-T", "MPN": "-", "MFG": "", "Link": ""},
              in_bom=False, ref_at=(PX, SY - 33.02), val_at=(PX, SY + 33.02))
J1 = instance(INST_J25, "sch/J1", "J1", JX, SY, 0, {"Value": "DISPLAY"}, lib_name="hdr-1x24_1", reverse_pins=True)
sch_items += [P1, J1]
for k in range(1, 25):
    sch_items.append(wire(f"sch/w{k}", WX0, line_y(k), WX1, line_y(k)))
for k in (8, 9, 10, 13, 14):                                   # ~CS ~RES D/~C D0 D1
    sch_items.append(netclass_flag(f"sch/ncf{k}", 92 * G, line_y(k), "SPI"))

TPS = [  # ref, panel pin, x of the tap, side
    ("TP1", 23, 100 * G, "up"),      # VCC   12 V
    ("TP2", 5, 108 * G, "down"),     # VDD   3.3 V
    ("TP3", 1, 104 * G, "down"),     # ground
]
TP_INST = {}
for ref, k, x, side in TPS:
    y = line_y(k)
    if side == "up":
        yt = line_y(24) - 4 * G                      # above the top wire
        inst = instance(INST_TP, f"sch/{ref}", ref, x, yt - G, 0, {}, ref_at=(x, yt - G - 2.286))
    else:
        yt = line_y(1) + 4 * G                       # below the bottom wire
        inst = instance(INST_TP, f"sch/{ref}", ref, x, yt + G, 180, {}, ref_at=(x, yt + G + 2.286))
    TP_INST[ref] = inst
    sch_items += [inst, wire(f"sch/w{ref}", x, y, x, yt), junction(f"sch/j{ref}", x, y)]

wks_text = kiembed.read_embedded(ff_sch, "realee.kicad_wks")[0].decode("utf-8")
wks_text = wks_text.replace(next(blocks(wks_text, "\n\t(bitmap")), "")          # no RealEE logo on this sheet
while len(wks_text.encode("utf-8")) % 4 != 2:
    wks_text += "\n"
EMBED = kiembed.embed_block(WKS, wks_text.encode("utf-8"))

sch = f'''(kicad_sch
\t(version 20260306)
\t(generator "eeschema")
\t(generator_version "10.0")
\t(uuid "{ROOT}")
\t(paper "A4")
\t(title_block
\t\t(title "${{name}}-sch")
\t\t(date "{DATE}")
\t\t(rev "${{revision}}")
\t\t(company "${{corp}}")
\t)
\t(lib_symbols
{lib_symbol("hdr-1x24_1", "J1", "DISPLAY", "reekilib_con:gct_FFC2A32-24-T", "FFC2A32-24-T", "GCT", "https://gct.co/connector/ffc2a32", True)}
{lib_symbol("reekilib_con:hdr-1x24", "P1", "J25", FP_TAIL, "-", "", "", False)}
{LIB_TP}
\t)
''' + "\n".join(sch_items) + f'''
\t(sheet_instances
\t\t(path "/"
\t\t\t(page "1")
\t\t)
\t)
\t(embedded_fonts no)
{EMBED}
)
'''

# ================================================================== project file
pro = ff_pro
pro["meta"]["filename"] = f"{NAME}.kicad_pro"
pro["text_variables"] = TEXTVARS
pro["sheets"] = [[ROOT, NAME]]
pro["pcbnew"]["page_layout_descr_file"] = f"kicad-embed://{WKS}"
pro["pcbnew"]["last_paths"]["step"] = f"{NAME}.step"
pro["schematic"]["page_layout_descr_file"] = f"kicad-embed://{WKS}"
if "top_level_sheets" in pro["schematic"]:
    for s in pro["schematic"]["top_level_sheets"]:
        s.update({"uuid": ROOT, "name": NAME, "filename": f"{NAME}.kicad_sch"})
pro["net_settings"]["netclass_assignments"] = {}
pro["board"]["design_settings"]["drc_exclusions"] = []
write(os.path.join(PRJ, f"{NAME}.kicad_pro"), json.dumps(pro, indent=2, ensure_ascii=False) + "\n")
write(os.path.join(PRJ, f"{NAME}.kicad_sch"), sch)

# ================================================================== netlist (from the schematic, as KiCad names it)
tmp = tempfile.mkdtemp(prefix="oledflip_")
rc, out = kicad("sch", "export", "netlist", "--format", "kicadsexpr", "-o", os.path.join(tmp, "n.net"), os.path.join(PRJ, f"{NAME}.kicad_sch"))
if rc:
    sys.exit("netlist export failed:\n" + out)
net_text = open(os.path.join(tmp, "n.net"), encoding="utf-8").read()
NODE = {}                                           # (ref, pin) -> (net, pinfunction, pintype)
for nb in blocks(net_text[net_text.index("(nets") + 5:], "(net"):
    nname = re.search(r'\(name "([^"]*)"\)', nb).group(1)
    for nd in blocks(nb, "(node"):
        g = lambda k: (re.search(r'\(%s "([^"]*)"\)' % k, nd) or [None, ""])[1]
        NODE[(g("ref"), g("pin"))] = (nname, g("pinfunction"), g("pintype"))
for k in range(1, 25):
    assert NODE[("P1", str(k))][0] == NODE[("J1", str(25 - k))][0], k
NET = {k: NODE[("P1", str(k))][0] for k in range(1, 25)}          # net of panel pin k
assert len(set(NET.values())) == 24
pro["net_settings"]["netclass_assignments"] = {NET[k]: ["SPI"] for k in (8, 9, 10, 13, 14)}
write(os.path.join(PRJ, f"{NAME}.kicad_pro"), json.dumps(pro, indent=2, ensure_ascii=False) + "\n")

# ================================================================== board geometry (mm, y down)
OX, OY = 60.0, 150.0                # drill/place origin, as on flouflex: bottom-left of the board
PAD_HW = 13.0                       # paddle half width
X0 = OX + PAD_HW                    # centre line
W = 12.5                            # tail width 0.5 x (N+1), GCT FFC spec
YA = OY                             # tail end
FING_W, FING_L, SETBACK = 0.35, 2.9, 0.1
STIFF_A = 5.0
Y_STIFF = YA - STIFF_A
Y_PB = Y_STIFF - args.flex_length   # paddle bottom
PAD_H = 15.0
Y_PT = Y_PB - PAD_H                 # paddle top
YJ = Y_PB - 4.0                     # J1
Y_TP = YJ - 5.1
R_TIP, R_PAD, R_NECK = 0.3, 1.0, 1.5
TRK = 0.127
L, R, PL, PR = X0 - W / 2, X0 + W / 2, X0 - PAD_HW, X0 + PAD_HW
fx = lambda k: X0 + (12.5 - k) * 0.5              # contact / trace of panel pin k


def jpad(j):                                      # J1 pad j on the board (footprint turned 90)
    return X0 - 5.75 + (j - 1) * 0.5, YJ + (1.4 if j % 2 else -1.4)


pcb_items = []


def seg(key, x0, y0, x1, y1, net, w=TRK):
    pcb_items.append(f'\t(segment\n\t\t(start {fmt(x0)} {fmt(y0)})\n\t\t(end {fmt(x1)} {fmt(y1)})\n\t\t(width {w})\n'
                     f'\t\t(layer "F.Cu")\n\t\t(net "{net}")\n\t\t(uuid "{U(key)}")\n\t)')


def edge_line(key, x0, y0, x1, y1):
    pcb_items.append(f'\t(gr_line\n\t\t(start {fmt(x0)} {fmt(y0)})\n\t\t(end {fmt(x1)} {fmt(y1)})\n\t\t(stroke\n\t\t\t(width 0.05)\n'
                     f'\t\t\t(type default)\n\t\t)\n\t\t(layer "Edge.Cuts")\n\t\t(uuid "{U(key)}")\n\t)')


def edge_arc(key, cx, cy, r, a0, a1):
    p = lambda a: (cx + r * math.cos(math.radians(a)), cy + r * math.sin(math.radians(a)))
    (sx, sy), (mx, my), (ex, ey) = p(a0), p((a0 + a1) / 2), p(a1)
    pcb_items.append(f'\t(gr_arc\n\t\t(start {fmt(sx)} {fmt(sy)})\n\t\t(mid {fmt(mx)} {fmt(my)})\n\t\t(end {fmt(ex)} {fmt(ey)})\n'
                     f'\t\t(stroke\n\t\t\t(width 0.05)\n\t\t\t(type default)\n\t\t)\n\t\t(layer "Edge.Cuts")\n\t\t(uuid "{U(key)}")\n\t)')


def poly(key, pts, layer):
    p = " ".join(f"(xy {fmt(x)} {fmt(y)})" for x, y in pts)
    pcb_items.append(f'\t(gr_poly\n\t\t(pts\n\t\t\t{p}\n\t\t)\n\t\t(stroke\n\t\t\t(width 0.1)\n\t\t\t(type solid)\n\t\t)\n'
                     f'\t\t(fill yes)\n\t\t(layer "{layer}")\n\t\t(uuid "{U(key)}")\n\t)')


def text(key, s, x, y, rot=0, layer="F.SilkS", size=0.8, th=0.15, justify=None, bold=True, italic=False):
    j = f"\n\t\t\t(justify {justify})" if justify else ""
    b = "\n\t\t\t\t(bold yes)" if bold else ""
    it = "\n\t\t\t\t(italic yes)" if italic else ""
    pcb_items.append(f'\t(gr_text "{s}"\n\t\t(at {fmt(x)} {fmt(y)} {rot})\n\t\t(layer "{layer}")\n\t\t(uuid "{U(key)}")\n\t\t(effects\n'
                     f'\t\t\t(font\n\t\t\t\t(size {size} {size})\n\t\t\t\t(thickness {th}){b}{it}\n\t\t\t){j}\n\t\t)\n\t)')


def text_box(key, s, x0, y0, x1, y1, size=1.0, th=0.15):
    pcb_items.append(f'\t(gr_text_box "{s}"\n\t\t(start {fmt(x0)} {fmt(y0)})\n\t\t(end {fmt(x1)} {fmt(y1)})\n\t\t(margins 0.5 0.5 0.5 0.5)\n'
                     f'\t\t(layer "Eco2.User")\n\t\t(uuid "{U(key)}")\n\t\t(effects\n\t\t\t(font\n\t\t\t\t(size {size} {size})\n\t\t\t\t(thickness {th})\n'
                     f'\t\t\t)\n\t\t\t(justify left top)\n\t\t)\n\t\t(border yes)\n\t\t(stroke\n\t\t\t(width 0.1)\n\t\t\t(type dot)\n\t\t)\n\t\t(knockout no)\n\t)')


def dimension(key, x0, y0, x1, y1, height, orientation):
    t = DIM
    t = re.sub(r'\(pts\s*\(xy [^)]*\) \(xy [^)]*\)\s*\)', f"(pts\n\t\t\t(xy {fmt(x0)} {fmt(y0)}) (xy {fmt(x1)} {fmt(y1)})\n\t\t)", t, count=1)
    t = re.sub(r'\(height [-\d.]+\)', f"(height {fmt(height)})", t, count=1)
    t = re.sub(r'\(orientation \d\)', f"(orientation {orientation})", t, count=1)
    val = abs(x1 - x0) if orientation == 0 else abs(y1 - y0)
    tx, ty, ta = ((x0 + x1) / 2, y0 + height - 1.15, 0) if orientation == 0 else (x0 + height - 1.15, (y0 + y1) / 2, 90)
    t = re.sub(r'\(gr_text "[^"]*"\s*\(at [^)]*\)', f'(gr_text "{val:.2f} mm"\n\t\t\t(at {fmt(tx)} {fmt(ty)} {ta})', t, count=1)
    pcb_items.append(new_uuids(t, key))


# ---- outline: lines and arcs, 0.05 wide
edge_line("pcb/e-tip", L + R_TIP, YA, R - R_TIP, YA)
edge_arc("pcb/e-tipr", R - R_TIP, YA - R_TIP, R_TIP, 90, 0)
edge_line("pcb/e-r", R, YA - R_TIP, R, Y_PB + R_NECK)
edge_arc("pcb/e-neckr", R + R_NECK, Y_PB + R_NECK, R_NECK, 180, 270)
edge_line("pcb/e-pbr", R + R_NECK, Y_PB, PR - R_PAD, Y_PB)
edge_arc("pcb/e-pbrc", PR - R_PAD, Y_PB - R_PAD, R_PAD, 90, 0)
edge_line("pcb/e-pr", PR, Y_PB - R_PAD, PR, Y_PT + R_PAD)
edge_arc("pcb/e-ptrc", PR - R_PAD, Y_PT + R_PAD, R_PAD, 0, -90)
edge_line("pcb/e-pt", PR - R_PAD, Y_PT, PL + R_PAD, Y_PT)
edge_arc("pcb/e-ptlc", PL + R_PAD, Y_PT + R_PAD, R_PAD, 270, 180)
edge_line("pcb/e-pl", PL, Y_PT + R_PAD, PL, Y_PB - R_PAD)
edge_arc("pcb/e-pblc", PL + R_PAD, Y_PB - R_PAD, R_PAD, 180, 90)
edge_line("pcb/e-pbl", PL + R_PAD, Y_PB, L - R_NECK, Y_PB)
edge_arc("pcb/e-neckl", L - R_NECK, Y_PB + R_NECK, R_NECK, 270, 360)
edge_line("pcb/e-l", L, Y_PB + R_NECK, L, YA - R_TIP)
edge_arc("pcb/e-tipl", L + R_TIP, YA - R_TIP, R_TIP, 180, 90)


def corner(cx, cy, r, a0, a1, n=4):
    return [(cx + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)), cy + r * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]


# ---- stiffeners, back side (User.18 = B.Stiffner), following the outline as on flouflex
poly("pcb/stiff-tail", [(L, Y_STIFF), (R, Y_STIFF)] + corner(R - R_TIP, YA - R_TIP, R_TIP, 0, 90) + corner(L + R_TIP, YA - R_TIP, R_TIP, 90, 180), "User.18")
poly("pcb/stiff-paddle", corner(PL + R_PAD, Y_PT + R_PAD, R_PAD, 180, 270) + corner(PR - R_PAD, Y_PT + R_PAD, R_PAD, 270, 360)
     + corner(PR - R_PAD, Y_PB - R_PAD, R_PAD, 0, 90) + corner(PL + R_PAD, Y_PB - R_PAD, R_PAD, 90, 180), "User.18")

# ---- mechanical notes and dimensions (Eco2.User)
text_box("pcb/tb-tail", "stiffener-pi\\ntotal 0.30 ±0.03", L - 21, Y_STIFF, L - 1.5, YA, size=1.0)
text_box("pcb/tb-paddle", "stiffener-fr4 0.4", PR + 1.5, Y_PT, PR + 21, Y_PT + 4, size=1.0)
dimension("pcb/dim-w", L, YA, R, YA, 6, 0)
dimension("pcb/dim-pw", PL, Y_PT, PR, Y_PT, -6, 0)
dimension("pcb/dim-len", PR, Y_PT, PR, YA, 26, 1)
dimension("pcb/dim-flex", R, Y_PB, R, Y_STIFF, 14, 1)
dimension("pcb/dim-stiff", R, Y_STIFF, R, YA, 8, 1)

# ---- silkscreen: terse, bold, 0.8 / 0.15
text("pcb/t-name", "@{upper({dblquote}${name}{dblquote})}", PL + 1.2, Y_PT + 2.0, justify="left bottom")
text("pcb/t-rev", "@{upper({dblquote}${revision}{dblquote})}", PL + 8.3, Y_PT + 2.0, justify="left bottom", italic=True)
text("pcb/t-1", "1", fx(1) - 0.2, YA - SETBACK - FING_L - 1.0)
text("pcb/t-24", "24", fx(24) + 0.5, YA - SETBACK - FING_L - 1.0)
text("pcb/t-j25", "J25", X0, YA - SETBACK - FING_L - 1.0)


# ================================================================== footprints
def link(fp, ref):
    """Tie a footprint to its schematic symbol."""
    uid = sym_uuid({"P1": P1, "J1": J1, **TP_INST}[ref])
    fp = re.sub(r'\n\t\t\(path "[^"]*"\)', "", fp)
    fp = re.sub(r'\n\t\t\(sheetname "[^"]*"\)', "", fp)
    fp = re.sub(r'\n\t\t\(sheetfile "[^"]*"\)', "", fp)
    return fp.replace("\n\t\t(attr ", f'\n\t\t(path "/{uid}")\n\t\t(sheetname "/")\n\t\t(sheetfile "{NAME}.kicad_sch")\n\t\t(attr ', 1)


def pad_net(pb, ref):
    num = re.match(r'\(pad "([^"]*)"', pb).group(1)
    pb = re.sub(r'\n\s*\((?:net|pinfunction|pintype) "[^"]*"\)', "", pb)
    if num:
        net, fn, typ = NODE[(ref, num)]
        fn = fn.replace("\\", "\\\\")
        pb = re.sub(r'(\n(\s*)\(layers [^)]*\))', lambda m: m.group(1) + f'\n{m.group(2)}(net "{net}")\n{m.group(2)}(pinfunction "{fn}")\n{m.group(2)}(pintype "{typ}")', pb, count=1)
    return pb


def renet(fp, ref):
    out, last = [], 0
    for pb in blocks(fp, "(pad "):
        i = fp.index(pb, last)
        out.append(fp[last:i]); out.append(pad_net(pb, ref)); last = i + len(pb)
    out.append(fp[last:])
    return "".join(out)


def prop_block(name, value, x, y, layer, hide, size=1.0, th=0.15, extra="", unlocked=False):
    h = "\n\t\t\t(hide yes)" if hide else ""
    u = "\n\t\t\t(unlocked yes)" if unlocked else ""
    return (f'\t\t(property "{name}" "{value}"\n\t\t\t(at {fmt(x)} {fmt(y)} 0){u}\n\t\t\t(layer "{layer}"){h}\n\t\t\t(uuid "@")\n\t\t\t(effects\n'
            f'\t\t\t\t(font\n\t\t\t\t\t(size {size} {size})\n\t\t\t\t\t(thickness {th}){extra}\n\t\t\t\t)\n\t\t\t)\n\t\t)')


# J1: the J25 footprint itself, same rotation as on the Pandore
j1 = FP_J25
j1 = re.sub(r'\(at 253\.5 69\.4 90\)', f"(at {fmt(X0)} {fmt(YJ)} 90)", j1, count=1)
j1 = set_prop(j1, "Reference", "J1")
j1 = new_uuids(renet(link(j1, "J1"), "J1"), "pcb/J1")

# P1: the tail. Contacts on F, 0.35 x 2.9 on a 0.5 pitch, pin 1 on the right seen from the contact side
tail_pads = []
for k in range(1, 25):
    net, fn, typ = NODE[("P1", str(k))]
    tail_pads.append(f'\t\t(pad "{k}" smd rect\n\t\t\t(at {fmt(fx(k) - X0)} {fmt(-(SETBACK + FING_L / 2))})\n\t\t\t(size {FING_W} {FING_L})\n'
                     f'\t\t\t(layers "F.Cu" "F.Mask")\n\t\t\t(net "{net}")\n\t\t\t(pinfunction "{fn}")\n\t\t\t(pintype "{typ}")\n\t\t\t(uuid "@")\n\t\t)')
TAIL_BODY = "\n".join([
    prop_block("Reference", "P1", 0, -STIFF_A - 1.0, "F.SilkS", False, 0.8, 0.15),
    prop_block("Value", "J25", 0, 1.5, "F.Fab", True, unlocked=True),
    prop_block("Datasheet", "https://gct.co/files/drawings/ffc2a32.pdf", 0, 0, "F.Fab", True, unlocked=True),
    prop_block("Description", "flatflex tail 24pin, mates with gct_FFC2A32-24-T", 0, 0, "F.Fab", True, unlocked=True),
    prop_block("MPN", "-", 0, 0, "F.Fab", True),
    prop_block("MFG", "", 0, 0, "F.Fab", True),
    prop_block("Link", "", 0, 0, "F.Fab", True),
    "\t\t(attr smd exclude_from_pos_files exclude_from_bom allow_soldermask_bridges)",
    "\t\t(duplicate_pad_numbers_are_jumpers no)",
    f'\t\t(fp_rect\n\t\t\t(start {fmt(-W / 2)} {fmt(-STIFF_A)})\n\t\t\t(end {fmt(W / 2)} 0)\n\t\t\t(stroke\n\t\t\t\t(width 0.1)\n\t\t\t\t(type default)\n\t\t\t)\n'
    f'\t\t\t(fill no)\n\t\t\t(layer "F.Fab")\n\t\t\t(uuid "@")\n\t\t)',
    f'\t\t(fp_rect\n\t\t\t(start {fmt(-W / 2)} {fmt(-STIFF_A)})\n\t\t\t(end {fmt(W / 2)} 0)\n\t\t\t(stroke\n\t\t\t\t(width 0.05)\n\t\t\t\t(type default)\n\t\t\t)\n'
    f'\t\t\t(fill no)\n\t\t\t(layer "F.CrtYd")\n\t\t\t(uuid "@")\n\t\t)',
    f'\t\t(fp_poly\n\t\t\t(pts\n\t\t\t\t(xy {fmt(-W / 2 - 0.5)} {fmt(-(SETBACK + FING_L))}) (xy {fmt(W / 2 + 0.5)} {fmt(-(SETBACK + FING_L))}) (xy {fmt(W / 2 + 0.5)} 0.5) (xy {fmt(-W / 2 - 0.5)} 0.5)\n'
    f'\t\t\t)\n\t\t\t(stroke\n\t\t\t\t(width 0)\n\t\t\t\t(type solid)\n\t\t\t)\n\t\t\t(fill yes)\n\t\t\t(layer "F.Mask")\n\t\t\t(uuid "@")\n\t\t)',
    f'\t\t(fp_text user "${{REFERENCE}}"\n\t\t\t(at 0 {fmt(-STIFF_A + 0.9)} 0)\n\t\t\t(layer "F.Fab")\n\t\t\t(uuid "@")\n\t\t\t(effects\n\t\t\t\t(font\n'
    f'\t\t\t\t\t(size 0.8 0.8)\n\t\t\t\t\t(thickness 0.12)\n\t\t\t\t)\n\t\t\t)\n\t\t)',
] + tail_pads)


def tail_footprint(standalone):
    head = (f'(footprint "{FP_TAIL.split(":")[1]}"\n\t(version 20260206)\n\t(generator "pcbnew")\n\t(generator_version "10.0")\n\t(layer "F.Cu")\n'
            if standalone else f'\t(footprint "{FP_TAIL}"\n\t\t(layer "F.Cu")\n\t\t(uuid "@")\n\t\t(at {fmt(X0)} {fmt(YA)})\n')
    descr = '(descr "flatflex tail for 0.3mm thick ZIF, 24pin, 0.5mm pitch, contact side up, mirror of the display tail")\n'
    tags = '(tags "fpc ffc tail")\n'
    if standalone:
        body = re.sub(r'\n\s*\((?:net|pinfunction|pintype) "[^"]*"\)', "", TAIL_BODY)
        body = "\n".join(line[1:] if line.startswith("\t") else line for line in body.split("\n"))
        t = head + "\t" + descr + "\t" + tags + body + "\n\t(embedded_fonts no)\n)\n"
        return re.sub(r'\n\s*\(uuid "@"\)', "", t)
    return head + "\t\t" + descr + "\t\t" + tags + TAIL_BODY + "\n\t\t(embedded_fonts no)\n\t)"


p1 = tail_footprint(False)
n = [0]
p1 = re.sub(r'\(uuid "@"\)', lambda m: (n.__setitem__(0, n[0] + 1), f'(uuid "{U("pcb/P1/%d" % n[0])}")')[1], p1)
p1 = link(p1, "P1")


# TP1-TP3: tp_solder, brought to the front side
def tp_footprint(ref, x, y, value):
    t = FP_TP
    for a, b in (("B.Cu", "F.Cu"), ("B.Mask", "F.Mask"), ("B.SilkS", "F.SilkS"), ("B.Fab", "F.Fab"), ("B.CrtYd", "F.CrtYd"), ("User.8", "User.7")):
        t = t.replace(f'"{a}"', f'"{b}"')
    t = re.sub(r'\n\s*\(justify mirror\)', "", t)
    t = t.replace("(justify left mirror)", "(justify left)")
    m = re.search(r'\(at [-\d.]+ [-\d.]+(?: [-\d.]+)?\)', t)
    t = t[:m.start()] + f"(at {fmt(x)} {fmt(y)})" + re.sub(r'\(at ([-\d.]+) ([-\d.]+) [-\d.]+\)', r"(at \1 \2 0)", t[m.end():])
    t = re.sub(r'(\(property "Reference" "[^"]*"\s*)\(at [^)]*\)', r"\1(at 0 1.75 0)", t, count=1)
    t = re.sub(r'(\(property "Value" "[^"]*"\s*)\(at [^)]*\)', r"\1(at 0.6 -0.6 45)", t, count=1)   # legend, slanted so three fit
    t = set_prop(set_prop(t, "Reference", ref), "Value", value)
    return new_uuids(renet(link(t, ref), ref), f"pcb/{ref}")


TP_XY = {"TP1": (X0 - 7.75, Y_TP), "TP2": (X0 + 2.5, Y_TP), "TP3": (X0 + 7.75, Y_TP)}
TP_LABEL = {"TP1": "12V", "TP2": "3V3", "TP3": "GND"}
fps = [j1, p1]
for ref, k, _, _ in TPS:
    x, y = TP_XY[ref]
    fps.append(tp_footprint(ref, x, y, f"{ref}: {NET[k]}"))
    text(f"pcb/t-{ref}", TP_LABEL[ref], x, y - 1.75)

# ---- tracks: straight, contact k to J1 pad 25-k; taps to the test points above the even row
for k in range(1, 25):
    px, py = jpad(25 - k)
    assert abs(px - fx(k)) < 1e-9
    seg(f"pcb/s{k}", fx(k), YA - SETBACK - FING_L + 0.05, px, py, NET[k])
for ref, k, _, _ in TPS:
    px, py = jpad(25 - k)
    tx, ty = TP_XY[ref]
    yk = py - 0.75 - 0.9                        # clear of the pad row before turning
    dx = tx - px
    seg(f"pcb/tp{ref}a", px, py, px, yk, NET[k])
    seg(f"pcb/tp{ref}b", px, yk, tx, yk - abs(dx), NET[k])
    seg(f"pcb/tp{ref}c", tx, yk - abs(dx), tx, ty, NET[k])

# ================================================================== board file
head = ff_pcb[: ff_pcb.index("\n\t(footprint ")]
head = re.sub(r'\(date "[^"]*"\)', f'(date "{DATE}")', head, count=1)
for k, v in TEXTVARS.items():
    head = re.sub(r'\(property "%s" "[^"]*"\)' % k, lambda m: f'(property "{k}" "{v}")', head, count=1)
# a thin single-sided flex; the stiffeners bring the two ends to thickness
head = head.replace("(thickness 0.306)", "(thickness 0.116)", 1)
stack = next(blocks(head, "(stackup"))
st2 = stack
for layer, th in (("F.Mask", "0.0275"), ("F.Cu", "0.018"), ("dielectric 1", "0.025"), ("B.Cu", "0.018"), ("B.Mask", "0.0275")):
    st2 = re.sub(r'(\(layer "%s"[\s\S]*?\(thickness )[\d.]+( locked)?\)' % re.escape(layer), lambda m: m.group(1) + th + ")", st2, count=1)
head = head.replace(stack, st2)

pcb_embed = kiembed.embed_block(WKS, wks_text.encode("utf-8"))
board = head + "\n" + "\n".join(fps) + "\n" + "\n".join(pcb_items) + f"\n\t(embedded_fonts no)\n{pcb_embed}\n)\n"
write(os.path.join(PRJ, f"{NAME}.kicad_pcb"), board)

# ---- rules: Laurence's set, plus the one this board needs
dru = ff_dru.rstrip("\n") + '''

#############################
# 🎗️ FPC tail
#############################
# Contacts of the flatflex tail run to its end (it mates with a ZIF connector)
(rule "🎗️ fpc tail contact to edge clearance"
	(constraint edge_clearance (min 0.05mm))
	(condition "A.Type=='Pad' && A.Parent=='P1'"))
'''
write(os.path.join(PRJ, f"{NAME}.kicad_dru"), dru)

# ---- the tail as a library footprint, next to the other project footprints in lib/
write(os.path.join(REPO, "lib", "oledflip.pretty", FP_TAIL.split(":")[1] + ".kicad_mod"), tail_footprint(True))

print(f"{NAME} {REV}: flex {args.flex_length} mm, board {PR - PL:.1f} x {YA - Y_PT:.1f} mm")
print("nets:", ", ".join(f"{k}={NET[k]}" for k in (1, 5, 23)))

# ================================================================== checks
rc, out = kicad("sch", "erc", "--format", "json", "--severity-all", "-o", os.path.join(tmp, "erc.json"), os.path.join(PRJ, f"{NAME}.kicad_sch"))
erc = json.load(open(os.path.join(tmp, "erc.json"), encoding="utf-8"))
ev = [v for s in erc.get("sheets", []) for v in s.get("violations", [])]
print("ERC:", len(ev), sorted({(v["type"], v["severity"]) for v in ev}))
rc, out = kicad("pcb", "drc", "--format", "json", "--severity-all", "--schematic-parity", "-o", os.path.join(tmp, "drc.json"), os.path.join(PRJ, f"{NAME}.kicad_pcb"))
drc = json.load(open(os.path.join(tmp, "drc.json"), encoding="utf-8"))
dv = drc.get("violations", [])
print("DRC:", len(dv), "violations,", len(drc.get("unconnected_items", [])), "unconnected,", len(drc.get("schematic_parity", [])), "parity")
for v in dv + drc.get("schematic_parity", []) + drc.get("unconnected_items", []):
    print("  ", v["type"], v["severity"], "|", v["description"], "|", "; ".join(i.get("description", "") for i in v.get("items", []))[:150])

# ================================================================== release packages (same set as flouflex)
if args.release:
    out_dir = os.path.join(tmp, "out"); os.makedirs(out_dir)
    pcbf, schf = os.path.join(PRJ, f"{NAME}.kicad_pcb"), os.path.join(PRJ, f"{NAME}.kicad_sch")
    steps = [
        ("sch", "export", "netlist", "--format", "kicadsexpr", "-o", os.path.join(out_dir, f"{NAME}-{REV}.net"), schf),
        ("sch", "export", "bom", "-o", os.path.join(out_dir, f"{NAME}-{REV}-bom.csv"),
         "--fields", "${ITEM_NUMBER},Reference,Value,Footprint,${QUANTITY},MPN,MFG,Link,MPN2,MFG2,Link2,MPN3,MFG3,Link3,MPN4,MFG4,Link4",
         "--labels", "#,Reference,Value,Footprint,Qty,MPN,MFG,Link,MPN2,MFG2,Link2,MPN3,MFG3,Link3,MPN4,MFG4,Link4",
         "--group-by", "MPN,MFG,Link", "--ref-range-delimiter", "", "--exclude-dnp", schf),
        ("pcb", "export", "gerbers", "-o", out_dir + os.sep, "--layers", "F.Cu,B.Cu,F.Paste,B.Paste,F.SilkS,B.SilkS,F.Mask,B.Mask,Edge.Cuts,User.17,User.18",
         "--precision", "5", "--no-protel-ext", "--use-drill-file-origin", pcbf),
        ("pcb", "export", "drill", "-o", out_dir + os.sep, "--format", "excellon", "--drill-origin", "plot", "--excellon-units", "mm",
         "--excellon-zeros-format", "decimal", "--excellon-oval-format", "alternate", pcbf),
        ("pcb", "export", "pos", "-o", os.path.join(out_dir, f"{NAME}-{REV}-top.pos"), "--side", "front", "--format", "ascii", "--units", "mm", "--use-drill-file-origin", pcbf),
        ("pcb", "export", "pos", "-o", os.path.join(out_dir, f"{NAME}-{REV}-bottom.pos"), "--side", "back", "--format", "ascii", "--units", "mm", "--use-drill-file-origin", pcbf),
    ]
    for s in steps:
        rc, o = kicad(*s)
        if rc:
            sys.exit(f"export failed: {' '.join(s[:3])}\n{o}")
    job = os.path.join(out_dir, f"{NAME}-job.gbrjob")
    if os.path.exists(job):
        os.remove(job)
    files = sorted(os.listdir(out_dir))
    fab_only = [f for f in files if not f.endswith(("-bom.csv", ".pos"))]
    rel = os.path.join(REPO, "release")
    for suffix, sel in (("fpc", fab_only), ("fpca", files)):
        zp = os.path.join(rel, f"{NAME}_{REV}_{DATE}_{suffix}.zip")
        with zipfile.ZipFile(zp, "w", zipfile.ZIP_DEFLATED) as z:
            for f in sel:
                z.write(os.path.join(out_dir, f), f)
        print("release:", os.path.relpath(zp, REPO), len(sel), "files")
    rc, o = kicad("pcb", "export", "step", "--force", "--subst-models", "-o", os.path.join(PRJ, f"{NAME}.step"), pcbf)
    print("step:", "ok" if os.path.exists(os.path.join(PRJ, f"{NAME}.step")) else "not written")
shutil.rmtree(tmp, ignore_errors=True)
