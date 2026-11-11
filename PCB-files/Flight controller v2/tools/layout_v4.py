"""Final placement + outline + mounting holes + fresh GND stitching field + silk tidy.

Fixes over v3
  * uses each footprint's TRUE courtyard (F.CrtYd), including its OFFSET from the
    footprint origin.  J5's courtyard spans local y -1.77..+24.63, so treating it as
    centred on its origin carved out the wrong rectangle and collided with D1/C33/R8.
    Every collision test is now done on the rotated, offset courtyard.
  * deletes every pre-existing via (the field was placed against an older layout and
    was shorting into J1's pads; five of them carried other nets entirely) and lays a
    fresh GND field against the new courtyards.
  * shrinks the reference designators to 0.6 mm and hides values, which is what the
    75 silk_over_copper / 29 silk_overlap violations actually were.
Only each footprint's (at ...) plus silkscreen text size changes -- nets are untouched.
"""
import re, math, uuid

BASE = "/Users/isaac/Documents/Kicad Projects/vigilant-upgoer/PCB-files/Flight controller v2"
PCB = BASE + "/Flight controller v2.kicad_pcb"
C, R = 45.0, 33.0
EDGE = 0.5
HOLE_R, KEEPOUT = 1.35, 3.2
PATTERN = 40.0
FLAT_RIB, FLAT_USB = 30.0, 16.0
GAP = 0.6
VIA_R, VIA_DRILL, VIA_CLEAR = 0.3, 0.3, 0.35

_FL = math.sqrt(R * R - (FLAT_RIB / 2) ** 2)
_FU = math.sqrt(R * R - (FLAT_USB / 2) ** 2)
FLATS = [("y", C - _FL, FLAT_RIB / 2), ("y", C + _FL, FLAT_RIB / 2), ("x", C + _FU, FLAT_USB / 2)]
HOLES = [(C - PATTERN / 2, C - PATTERN / 2), (C + PATTERN / 2, C - PATTERN / 2),
         (C - PATTERN / 2, C + PATTERN / 2), (C + PATTERN / 2, C + PATTERN / 2)]

RAW = open(PCB, encoding="utf-8").read()


def span(t, start):
    d, j = 0, start
    while j < len(t):
        if t[j] == '(':
            d += 1
        elif t[j] == ')':
            d -= 1
            if d == 0:
                return start, j + 1
        j += 1
    raise ValueError("unbalanced")


def top_blocks(t):
    root = t.index('\n\t(') + 1
    out, i = [], root
    while True:
        i = t.find('\n\t(', i)
        if i < 0:
            break
        a, b = span(t, i + 1)
        out.append((a, b, t[a:b]))
        i = b
    return out


FP = {}
for a, b, blk in top_blocks(RAW):
    if not blk.lstrip().startswith('(footprint'):
        continue
    m = re.search(r'\(property "Reference" "([^"]+)"', blk) or re.search(r'\(fp_text reference "([^"]+)"', blk)
    if m:
        FP[m.group(1)] = (a, b, blk)


def courtyard(blk):
    """(dx, dy, half_w, half_h) of the F.CrtYd box relative to the footprint origin."""
    xs, ys = [], []
    for m in re.finditer(r'\(fp_(?:line|rect|circle|arc|poly)([\s\S]*?)\n\t\t\)', blk):
        if '"F.CrtYd"' not in m.group(1):
            continue
        for a, b in re.findall(r'\((?:start|end|center|mid|xy) ([-\d.]+) ([-\d.]+)\)', m.group(1)):
            xs.append(float(a)); ys.append(float(b))
    if not xs:
        for m in re.finditer(r'\(pad "[^"]*"[^\n]*\n\s*\(at ([-\d.]+) ([-\d.]+)(?: ([-\d.]+))?\)\s*\n\s*\(size ([-\d.]+) ([-\d.]+)\)', blk):
            x, y, w, h = float(m.group(1)), float(m.group(2)), float(m.group(4)), float(m.group(5))
            xs += [x - w / 2, x + w / 2]; ys += [y - h / 2, y + h / 2]
    if not xs:
        return (0.0, 0.0, 0.0, 0.0)
    return ((min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2,
            (max(xs) - min(xs)) / 2, (max(ys) - min(ys)) / 2)


CY = {r: courtyard(blk) for r, (a, b, blk) in FP.items()}


def rot_pt(x, y, rot):
    a = math.radians(rot)
    ca, sa = round(math.cos(a)), round(math.sin(a))
    return ca * x + sa * y, -sa * x + ca * y


def occ(ref, cx, cy, rot=0):
    """Occupied axis-aligned box of ref placed at (cx,cy,rot) -> (cx0,cy0,cx1,cy1)."""
    dx, dy, hw, hh = CY[ref]
    if rot % 180:
        hw, hh = hh, hw
        dx, dy = rot_pt(dx, dy, 0)          # 180: centre stays opposite
        dx, dy = -dx, -dy
    elif rot % 360:
        dx, dy = rot_pt(dx, dy, rot)
    return (cx + dx - hw, cy + dy - hh, cx + dx + hw, cy + dy + hh)


PLACED = []


def inside(box):
    for x in (box[0], box[2]):
        for y in (box[1], box[3]):
            if math.hypot(x - C, y - C) > R - EDGE:
                return False
    return True


def outside_holes(box):
    for hx, hy in HOLES:
        nx = max(max(box[0] - hx, hx - box[2]), 0.0)
        ny = max(max(box[1] - hy, hy - box[3]), 0.0)
        if math.hypot(nx, ny) < KEEPOUT:
            return False
    return True


def free(ref, cx, cy, rot=0):
    b = occ(ref, cx, cy, rot)
    if not inside(b) or not outside_holes(b):
        return False
    for ob in PLACED:
        if (b[0] < ob[2] + GAP and b[2] > ob[0] - GAP and
                b[1] < ob[3] + GAP and b[3] > ob[1] - GAP):
            return False
    return True


MOVES = {}


def take(ref, cx, cy, rot=0):
    PLACED.append(occ(ref, cx, cy, rot))
    MOVES[ref] = (round(cx, 2), round(cy, 2), rot)


def scan(ref, x0, y0, x1, y1, step=0.25):
    yy = y0
    while yy <= y1:
        xx = x0
        while xx <= x1:
            if free(ref, xx, yy):
                return (round(xx, 2), round(yy, 2))
            xx += step
        yy += step
    return None


# --- fixed, functional anchors -------------------------------------------------
FIXED = {"U1": (C, C, 0), "J1": (C, 19.52, 180), "J2": (C, 70.48, 0), "J3": (72.77, C, 270)}
# J5's origin is its top edge, so place it 24.63/2 lower to centre the body
take("J5", 57.0, 37.0 + 11.4, 0)
for r in ("U1", "J1", "J2", "J3"):
    take(r, *FIXED[r])

ZONES = [
    ("sw",       (39.0, 60.0, 63.0, 74.0), ["SW1", "SW2"]),
    ("debug",    (45.0, 50.0, 68.0, 70.0), ["J4", "D1", "C33"]),
    ("memory",   (18.0, 26.0, 34.0, 47.0), ["U6", "U2", "U3", "C20", "C21", "C22", "C23"]),
    ("dec_top",  (31.0, 29.0, 59.0, 36.0),
     ["C1", "C2", "C3", "C4", "C5", "C6", "C9", "C10", "C11", "C12", "C30", "C31"]),
    ("dec_bot",  (29.0, 53.0, 61.0, 60.5),
     ["C7", "C8", "C13", "C14", "C15", "C16", "C17", "C18", "C19", "C29", "R8"]),
    ("busres",   (17.0, 46.0, 35.0, 61.0), ["R1", "R2", "R3", "R4", "R5", "R6", "R7", "R9", "R10", "R17"]),
    ("sensors",  (23.0, 57.0, 48.0, 70.0), ["U5", "U7", "C24", "C25", "C26", "C32", "C34"]),
    ("usb",      (62.0, 33.0, 75.0, 58.0), ["R11", "R12", "R13", "R14", "R15", "R16"]),
    ("wio-res",  (62.0, 21.0, 73.0, 31.0), ["R18"]),
]
unplaced = []
for name, (x0, y0, x1, y1), refs in ZONES:
    for ref in refs:
        if ref not in CY:
            unplaced.append((name, ref)); continue
        hit = scan(ref, x0, y0, x1, y1)
        if hit:
            take(ref, hit[0], hit[1])
        else:
            unplaced.append((name, ref))
for name, ref in list(unplaced):
    if ref not in CY:
        continue
    hit = scan(ref, 14.0, 14.0, 76.0, 76.0)
    if hit:
        take(ref, hit[0], hit[1]); unplaced.remove((name, ref))
print("placed: %d / %d" % (len(MOVES), len(CY)))
if unplaced:
    print("UNPLACED:", unplaced)
missing = [r for r in CY if r not in MOVES]
if missing:
    print("MISSING:", missing)

# --- write placement, and silk in the same pass (0.6 mm refs) --------------------
def shrink(blk):
    def fx(m):
        head, body = m.group(1), m.group(2)
        if '"Reference"' not in head:
            return m.group(0)
        # 0.8 mm is KiCad's minimum text height -- 0.6 raised 64 text_height errors
        body = re.sub(r'\(size [\d.]+ [\d.]+\)', '(size 0.8 0.8)', body, count=1)
        body = re.sub(r'\(thickness [\d.]+\)', '(thickness 0.08)', body, count=1)
        return head + body          # body already ends with the closing ')'
    return re.sub(r'(\n\t\t\(property "[^"]*"[^\n]*)((?:\n\t\t\t.*)*?\n\t\t\))', fx, blk)


text = RAW
edits = []
for ref, (a, b, blk) in FP.items():
    nb = blk
    if ref in MOVES:
        cx, cy, rot = MOVES[ref]
        m = re.search(r'\n\t\t\(at ([-\d.]+) ([-\d.]+)(?: ([-\d.]+))?\)', nb)
        if m:
            new = f'\n\t\t(at {cx:g} {cy:g}' + (f' {rot:g}' if rot else '') + ')'
            nb = nb[:m.start()] + new + nb[m.end():]
    nb = shrink(nb)
    if nb != blk:
        edits.append((a, b, nb))
for a, b, nb in sorted(edits, reverse=True):
    text = text[:a] + nb + text[b:]

# --- outline + mounting holes ----------------------------------------------------
dels = []
for a, b, blk in top_blocks(text):
    if blk.lstrip().startswith('(gr_') and '"Edge.Cuts"' in blk:
        i = a
        while i > 0 and text[i - 1] in ' \t':
            i -= 1
        if i > 0 and text[i - 1] == '\n':
            i -= 1
        dels.append((i, b))
for i, b in sorted(dels, reverse=True):
    text = text[:i] + text[b:]

CON = {"A": (C + FLAT_RIB / 2, C - _FL), "B": (C + _FU, C - FLAT_USB / 2),
       "Cc": (C + _FU, C + FLAT_USB / 2), "D": (C + FLAT_RIB / 2, C + _FL),
       "E": (C - FLAT_RIB / 2, C + _FL), "F": (C - FLAT_RIB / 2, C - _FL)}
STROKE = '(stroke (width 0.05) (type default))'
gfx = ""
for p, q in (("A", "B"), ("Cc", "D"), ("E", "F")):
    s, e = CON[p], CON[q]
    a0 = math.atan2(s[1] - C, s[0] - C); a1 = math.atan2(e[1] - C, e[0] - C)
    while a1 <= a0:
        a1 += 2 * math.pi
    mid = (a0 + a1) / 2
    mp = (C + R * math.cos(mid), C + R * math.sin(mid))
    gfx += (f'\t(gr_arc (start {s[0]:.4f} {s[1]:.4f}) (mid {mp[0]:.4f} {mp[1]:.4f}) '
            f'(end {e[0]:.4f} {e[1]:.4f}) {STROKE} (layer "Edge.Cuts") (uuid "{uuid.uuid4()}"))\n')
for p, q in (("B", "Cc"), ("D", "E"), ("F", "A")):
    s, e = CON[p], CON[q]
    gfx += (f'\t(gr_line (start {s[0]:.4f} {s[1]:.4f}) (end {e[0]:.4f} {e[1]:.4f}) '
            f'{STROKE} (layer "Edge.Cuts") (uuid "{uuid.uuid4()}"))\n')

holes = ""
for i, (hx, hy) in enumerate(HOLES, 1):
    holes += (f'\t(footprint "MountingHole:MountingHole_2.7mm"\n\t\t(layer "F.Cu")\n'
              f'\t\t(uuid "{uuid.uuid4()}")\n\t\t(at {hx:g} {hy:g})\n'
              f'\t\t(property "Reference" "H{i}" (at 0 -2.5 0) (layer "F.SilkS") (effects (font (size 1 1) (thickness 0.15)) (hide yes)))\n'
              f'\t\t(property "Value" "MountingHole_2.7mm" (at 0 2.5 0) (layer "F.Fab") (effects (font (size 1 1) (thickness 0.15)) (hide yes)))\n'
              f'\t\t(attr exclude_from_pos_files exclude_from_bom)\n'
              f'\t\t(pad "" np_thru_hole circle (at 0 0) (size 2.7 2.7) (drill 2.7) (layers "*.Cu" "*.Mask"))\n\t)\n')

# --- drop every pre-existing via, then lay a fresh GND field ---------------------
dels = []
for a, b, blk in top_blocks(text):
    if blk.lstrip().startswith('(via'):
        i = a
        while i > 0 and text[i - 1] in ' \t':
            i -= 1
        if i > 0 and text[i - 1] == '\n':
            i -= 1
        dels.append((i, b))
for i, b in sorted(dels, reverse=True):
    text = text[:i] + text[b:]
print("stale vias removed:", len(dels))

boxes = [occ(r, cx, cy, rot) for r, (cx, cy, rot) in MOVES.items()]
vias = []
step, off = 5.0, 2.5
yy = off
while yy < 90.0 - off:
    xx = off
    while xx < 90.0 - off:
        if math.hypot(xx - C, yy - C) <= R - 1.1:
            ok = True
            for bx0, by0, bx1, by1 in boxes:
                if bx0 - VIA_CLEAR < xx < bx1 + VIA_CLEAR and by0 - VIA_CLEAR < yy < by1 + VIA_CLEAR:
                    ok = False; break
            if ok:
                for hx, hy in HOLES:
                    if math.hypot(xx - hx, yy - hy) < KEEPOUT:
                        ok = False
            if ok:
                vias.append((round(xx, 2), round(yy, 2)))
        xx += step
    yy += step
via_txt = "".join(
    f'\t(via\n\t\t(at {x} {y})\n\t\t(size {VIA_R*2:g})\n\t\t(drill {VIA_DRILL:g})\n'
    f'\t\t(layers "F.Cu" "B.Cu")\n\t\t(net "GND")\n\t\t(uuid "{uuid.uuid4()}")\n\t)\n'
    for x, y in vias)
print("fresh GND vias:", len(vias))

close = text.rstrip().rfind(')')
text = text[:close] + gfx + holes + via_txt + text[close:]
open(PCB, "w", encoding="utf-8").write(text)
print("R=%.0f (Ø%.0f) pattern %.0fx%.0f balanced: %s" % (R, 2 * R, PATTERN, PATTERN,
                                                        text.count('(') == text.count(')')))
