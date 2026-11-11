"""Re-lay-out 'Flight controller v2' as a Ø78 disc with three shallow flats.

Board geometry
  * circle R = 39 mm centred (C, C), C = 45  -> Ø78, the smallest round board that
    safely contains a 50 x 50 mm mounting square (hole centres 35.36 mm from the
    centre, +1.35 hole radius, +2.1 edge margin).
  * 4 x M2.5 NPTH mounting holes on a 50 x 50 mm square.
  * three shallow chords, only as wide as the part that has to reach out:
      top    y = C-36.4  (28 mm wide) -> J1 ribbon, NOW ROTATED 180 (was pointing inward)
      bottom y = C+36.4  (28 mm wide) -> J2 ribbon
      right  x = C+38.2  (16 mm wide) -> J3 USB-C, NOW ROTATED 270 (mouth was facing up)

Only each footprint's (at x y rot) is touched, so connectivity cannot change.
"""
import re, math, uuid, sys, json

BASE = "/Users/isaac/Documents/Kicad Projects/vigilant-upgoer/PCB-files/Flight controller v2"
PCB = BASE + "/Flight controller v2.kicad_pcb"
C = 45.0          # disc centre, both axes
R = 39.0          # disc radius  -> Ø78
EDGE = 0.9        # copper-to-edge keep-out
HOLE_R = 1.35     # M2.5 clearance hole radius (2.7 mm hole)
KEEPOUT = 4.0     # no components within this radius of a mounting hole centre

RAW = open(PCB, encoding="utf-8").read()


def span(text, start):
    """[i,j) of the balanced s-expression that starts at `start` (on the '(')."""
    d = 0
    j = start
    while j < len(text):
        if text[j] == '(':
            d += 1
        elif text[j] == ')':
            d -= 1
            if d == 0:
                return start, j + 1
        j += 1
    raise ValueError("unbalanced")


def top_blocks(text):
    """(start, end, text) of every direct child of the root list."""
    root = text.index('\n\t(') + 1
    out, i = [], root
    while True:
        i = text.find('\n\t(', i)
        if i < 0:
            break
        a, b = span(text, i + 1)
        out.append((a, b, text[a:b]))
        i = b
    return out


BLOCKS = top_blocks(RAW)
FP = {}
for a, b, blk in BLOCKS:
    if not blk.lstrip().startswith('(footprint'):
        continue
    m = re.search(r'\(property "Reference" "([^"]+)"', blk) or re.search(r'\(fp_text reference "([^"]+)"', blk)
    if m:
        FP[m.group(1)] = (a, b, blk)


def geom(blk):
    xs, ys = [], []
    for m in re.finditer(r'\(pad "[^"]*"[^\n]*\n\s*\(at ([-\d.]+) ([-\d.]+)(?: ([-\d.]+))?\)\s*\n\s*\(size ([-\d.]+) ([-\d.]+)\)', blk):
        x, y, w, h = float(m.group(1)), float(m.group(2)), float(m.group(4)), float(m.group(5))
        if abs(float(m.group(3) or 0) % 180) > 1e-6:
            w, h = h, w
        xs += [x - w / 2, x + w / 2]; ys += [y - h / 2, y + h / 2]
    for m in re.finditer(r'\(fp_(?:line|rect)([\s\S]*?)\n\t\)', blk):
        for a, b in re.findall(r'\((?:start|end|center) ([-\d.]+) ([-\d.]+)\)', m.group(1)):
            xs.append(float(a)); ys.append(float(b))
    if not xs:
        return 0.0, 0.0, 0.0, 0.0
    return min(xs), min(ys), max(xs), max(ys)


SIZE = {}
for ref, (a, b, blk) in FP.items():
    x0, y0, x1, y1 = geom(blk)
    SIZE[ref] = (x1 - x0, y1 - y0)

PLACED = []          # (cx, cy, w, h)
HOLES = [(C - 25, C - 25), (C + 25, C - 25), (C - 25, C + 25), (C + 25, C + 25)]


def inside(cx, cy, w, h):
    for dx in (-w / 2, w / 2):
        for dy in (-h / 2, h / 2):
            if math.hypot(cx + dx - C, cy + dy - C) > R - EDGE:
                return False
    return True


def outside_holes(cx, cy, w, h):
    for hx, hy in HOLES:
        nx = max(abs(cx - hx) - w / 2, 0.0)
        ny = max(abs(cy - hy) - h / 2, 0.0)
        if math.hypot(nx, ny) < KEEPOUT:
            return False
    return True


def free(cx, cy, w, h):
    return inside(cx, cy, w, h) and outside_holes(cx, cy, w, h) and all(
        abs(cx - px) >= (w + pw) / 2 + 0.6 or abs(cy - py) >= (h + ph) / 2 + 0.6
        for px, py, pw, ph in PLACED)


def place(ref, cx, cy, rot=0, force=False):
    w, h = SIZE[ref]
    if rot % 180:
        w, h = h, w
    if not force and not free(cx, cy, w, h):
        return False
    PLACED.append((cx, cy, w, h))
    return (cx, cy, rot)


FIXED = {
    "U1": (C, C, 0),
    "J1": (C, 12.0, 180),     # mouth now faces -y, off the top flat
    "J2": (C, 78.0, 0),       # mouth faces +y, off the bottom flat (was already right)
    "J3": (79.0, C, 270),     # mouth now faces +x, off the right flat
}
for r in ("U1", "J1", "J2", "J3"):
    place(r, *FIXED[r][:2], rot=FIXED[r][2], force=True)

# functional regions: candidates scanned on a 1 mm grid, first free slot wins
ZONES = [
    ("dec_top",  (30.0, 30.5, 60.0, 35.5),
     ["C1", "C2", "C3", "C4", "C5", "C6", "C30", "C31"]),
    ("dec_bot",  (29.0, 55.0, 61.0, 62.0),
     ["C7", "C8", "C13", "C14", "C15", "C16", "C17", "C18", "C19", "C29", "R8"]),
    ("memory",   (11.0, 25.0, 34.0, 44.0), ["U6", "U2", "U3", "C20", "C21", "C22", "C23"]),
    ("busres",   (11.0, 45.5, 34.0, 57.0),
     ["R1", "R2", "R3", "R4", "R5", "R6", "R7", "R9", "R10", "R17"]),
    ("sensors",  (13.0, 58.0, 36.0, 73.0), ["U5", "U7", "C24", "C25", "C26", "C32", "C34"]),
    ("usb",      (66.0, 28.0, 84.0, 62.0), ["R11", "R12", "R13", "R14", "R15", "R16"]),
    ("wio",      (58.0, 16.0, 72.0, 34.0), ["J5", "R18"]),
    ("debug",    (58.0, 58.0, 76.0, 74.0), ["J4", "D1", "C33"]),
    ("sw",       (48.0, 70.0, 78.0, 79.0), ["SW1", "SW2"]),
]

MOVES = dict(FIXED)
unplaced = []
for name, (x0, y0, x1, y1), refs in ZONES:
    for ref in refs:
        if ref not in SIZE:
            unplaced.append((name, ref, "no footprint"))
            continue
        w, h = SIZE[ref]
        best = None
        yy = y0
        while yy <= y1 and not best:
            xx = x0
            while xx <= x1:
                if free(xx, yy, w, h):
                    best = (round(xx, 2), round(yy, 2))
                    break
                xx += 0.5
            yy += 0.5
        if best:
            MOVES[ref] = (best[0], best[1], 0)
            PLACED.append((best[0], best[1], w, h))
        else:
            unplaced.append((name, ref, "no free slot"))

print("placed:", len(MOVES), "of", len(SIZE) - 4, "movable+fixed")
if unplaced:
    print("UNPLACED:", unplaced)

# ---- write back: only the (at ...) of each footprint changes -------------------
text = RAW
edits = []
for ref, (cx, cy, rot) in MOVES.items():
    if ref not in FP:
        continue
    a, b, blk = FP[ref]
    m = re.search(r'\n\t\t\(at ([-\d.]+) ([-\d.]+)(?: ([-\d.]+))?\)', blk)
    if not m:
        continue
    new = f'\n\t\t(at {cx:g} {cy:g}' + (f' {rot:g}' if rot else '') + ')'
    edits.append((a + m.start(), a + m.end(), new))
for i, j, s in sorted(edits, reverse=True):
    text = text[:i] + s + text[j:]

# ---- outline: strip old Edge.Cuts, insert disc + 3 flats ----------------------
dels = []
for a, b, blk in top_blocks(text):
    if blk.lstrip().startswith('(gr_') and '"Edge.Cuts"' in blk:
        i = a
        while i > 0 and text[i - 1] in ' \t':
            i -= 1
        if i > 0 and text[i - 1] == '\n':
            i -= 1
        dels.append((i, b))
# offsets were computed against the pre-deletion text: apply right-to-left
for i, b in sorted(dels, reverse=True):
    text = text[:i] + text[b:]

SW = 0.05
STROKE = f'(stroke (width {SW}) (type default))'
LINES = [(C - 12.33, C - 36.4, C + 12.33, C - 36.4),      # top flat    (28mm)
         (C + 12.33, C - 36.4, C - 12.33, C + 36.4 * 0 + 0, 0, 0)]
LINES = [(C - 12.33, C - 36.4, C + 12.33, C - 36.4),
         (C - 12.33, C + 36.4, C + 12.33, C + 36.4),
         (C + 38.17, C - 8.0, C + 38.17, C + 8.0)]


def pt(ang):
    return (C + R * math.cos(ang), C + R * math.sin(ang))


# arc(s) as (start, mid, end) sampling the circle between two flat corners
def arc_endpoints(x, y):
    return math.atan2(y - C, x - C)


corners = {
    "A": (C + 12.33, C - 36.4), "B": (C + 38.17, C - 8.0),
    "C_": (C + 38.17, C + 8.0), "D": (C + 12.33, C + 36.4),
    "E": (C - 12.33, C + 36.4), "F": (C - 12.33, C - 36.4),
}
ARCS = []
for p, q, direction in (("A", "B", 1), ("C_", "D", 1), ("E", "F", 1)):
    a0 = arc_endpoints(*corners[p]); a1 = arc_endpoints(*corners[q])
    while a1 <= a0:
        a1 += 2 * math.pi
    if direction < 0:
        a0, a1 = a1, a0
    mid = (a0 + a1) / 2
    ARCS.append((corners[p], pt(mid), corners[q]))

gfx = ""
for i, (s, m, e) in enumerate(ARCS):
    gfx += (f'\t(gr_arc (start {s[0]:.4f} {s[1]:.4f}) (mid {m[0]:.4f} {m[1]:.4f}) '
            f'(end {e[0]:.4f} {e[1]:.4f}) {STROKE} (layer "Edge.Cuts") (uuid "{uuid.uuid4()}"))\n')
for (x0, y0, x1, y1) in LINES:
    gfx += (f'\t(gr_line (start {x0:.4f} {y0:.4f}) (end {x1:.4f} {y1:.4f}) '
            f'{STROKE} (layer "Edge.Cuts") (uuid "{uuid.uuid4()}"))\n')

# 4 x M2.5 NPTH mounting holes on a 50x50 square
holes = ""
for i, (hx, hy) in enumerate(HOLES, 1):
    holes += (f'\t(footprint "MountingHole:MountingHole_2.7mm"\n'
              f'\t\t(layer "F.Cu")\n\t\t(uuid "{uuid.uuid4()}")\n'
              f'\t\t(at {hx:g} {hy:g})\n'
              f'\t\t(property "Reference" "H{i}" (at 0 -2.5 0) (layer "F.SilkS") (effects (font (size 1 1) (thickness 0.15))))\n'
              f'\t\t(property "Value" "MountingHole_2.7mm" (at 0 2.5 0) (layer "F.Fab") (effects (font (size 1 1) (thickness 0.15))))\n'
              f'\t\t(attr exclude_from_pos_files exclude_from_bom)\n'
              f'\t\t(pad "" np_thru_hole circle (at 0 0) (size 2.7 2.7) (drill 2.7) '
              f'(layers "*.Cu" "*.Mask"))\n\t)\n')

close = text.rstrip().rfind(')')
text = text[:close] + gfx + holes + text[close:]
open(PCB, "w", encoding="utf-8").write(text)
print("outline: 3 arcs + 3 lines; holes: 4 @ 50x50; balanced:", text.count('(') == text.count(')'))
print("board area: %.0f mm^2   component area: %.0f mm^2 (%.0f%% fill)"
      % (math.pi * R * R - 90, sum(w * h for w, h in SIZE.values()),
         100 * sum(w * h for w, h in SIZE.values()) / (math.pi * R * R - 90)))
