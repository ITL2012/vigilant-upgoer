"""Group the flight-controller PCB footprints into logical zones and add a board outline.

All footprints are currently stacked at (0,0); this assigns each one a position inside a
zone rectangle using a shelf packer (order by height, wrap to the next row), then writes
the board outline onto Edge.Cuts.
"""
import os, re, uuid, sys

BASE = "/Users/isaac/Documents/Kicad Projects/vigilant-upgoer/PCB-files/Flight controller v2"
PCB = os.path.join(BASE, "Flight controller v2.kicad_pcb")

BOARD_W, BOARD_H = 78.0, 64.0

# --- fixed single-part placements (mm, centre) --------------------------------
FIXED = {
    "J1": (37.0, 7.0, 0),      # 40-pin FFC, top edge
    "J2": (37.0, 57.0, 0),     # 40-pin FFC, bottom edge
    "U1": (37.0, 31.0, 0),     # MCU
}
# --- zones: name -> (x0, y0, x1, y1, members) ---------------------------------
ZONES = [
    ("memory",   (2.0, 12.0, 26.0, 30.0), ["U2", "U3", "C20", "C21", "C22", "C23"]),
    ("psram",    (2.0, 31.0, 12.0, 37.0), ["U6"]),
    ("bus-res",  (2.0, 38.0, 26.0, 48.0), ["R1", "R2", "R3", "R4", "R5", "R6", "R7", "R9", "R10", "R17"]),
    ("sensor",   (2.0, 49.0, 23.0, 62.0), ["U5", "U7", "C24", "C25", "C26", "C32", "C34"]),
    ("dec-top",  (24.0, 14.0, 52.0, 23.0), ["C1", "C2", "C3", "C4", "C5", "C6", "C9", "C10", "C11", "C12", "C30", "C31"]),
    ("dec-bot",  (24.0, 41.0, 52.0, 51.0), ["C7", "C8", "C13", "C14", "C15", "C16", "C17", "C18", "C19", "C29", "R8"]),
    ("usb",      (52.0, 12.0, 76.0, 30.0), ["J3", "R11", "R12", "R13", "R14", "R15", "R16"]),
    ("ctrl-a",   (52.0, 31.0, 70.5, 46.0), ["J4", "D1", "C33"]),
    ("ctrl-b",   (52.0, 49.0, 73.0, 59.0), ["SW1", "SW2"]),
    ("wio-link", (72.5, 12.0, 76.5, 56.0), ["J5"]),
    ("wio-res",  (72.5, 57.5, 76.5, 60.5), ["R18"]),
]
ROT = {"J3": 0, "J4": 0, "J5": 0}


def footprint_blocks(text):
    out = []
    for m in re.finditer(r'\n\t\(footprint ', text):
        i = text.index('(', m.start() + 1); d = 0; j = i
        while j < len(text):
            if text[j] == '(':
                d += 1
            elif text[j] == ')':
                d -= 1
                if d == 0:
                    break
            j += 1
        out.append([i, j + 1, text[i:j + 1]])
    return out


def bbox(block):
    """Union of pad extents and *all* graphic primitives (courtyard/silk/fab).

    Properties and pads use (at x y); graphics use start/end/xy/center/mid, so
    collecting those keywords picks up every drawing primitive and nothing else.
    """
    xs, ys = [], []
    for m in re.finditer(r'\(pad "[^"]*"[^\n]*\n\s*\(at ([-\d.]+) ([-\d.]+)(?: ([-\d.]+))?\)\s*\n\s*\(size ([-\d.]+) ([-\d.]+)\)', block):
        px, py, w, h = float(m.group(1)), float(m.group(2)), float(m.group(4)), float(m.group(5))
        xs += [px - w / 2, px + w / 2]; ys += [py - h / 2, py + h / 2]
    for m in re.finditer(r'\((?:start|end|xy|center|mid) ([-\d.]+) ([-\d.]+)\)', block):
        xs.append(float(m.group(1))); ys.append(float(m.group(2)))
    if not xs:
        return 2.0, 2.0
    return max(xs) - min(xs), max(ys) - min(ys)


def shelf(zone, members, sizes):
    x0, y0, x1, y1 = zone
    GAP = 1.5
    order = sorted(members, key=lambda r: -sizes[r][1])
    out = {}
    cx, cy, rowh = x0, y0, 0.0
    for ref in order:
        w, h = sizes[ref]
        if cx + w > x1:
            cx = x0; cy += rowh + GAP; rowh = 0.0
        if cy + h > y1:
            raise SystemExit(f"zone {zone} overflows fitting {ref} (need {w:.1f}x{h:.1f})")
        out[ref] = (round(cx + w / 2, 2), round(cy + h / 2, 2))
        cx += w + GAP
        rowh = max(rowh, h)
    return out



LIBFP = os.path.join(BASE, "FlightControllerV2.pretty", "APMemory_USON-8L_3x2mm_P0.5mm.kicad_mod")


def refresh_u6(text):
    """Rebuild U6's on-board footprint from the project library, keeping the pad nets.

    Editing the library copy alone does not clear DRC's lib_footprint_mismatch; the
    cached copy on the board has to be replaced wholesale.
    """
    for b in footprint_blocks(text):
        if not re.search(r'\(property "Reference" "U6"', b[2]):
            continue
        blk = b[2]
        at = re.search(r'\(at [-\d.]+ [-\d.]+(?: [-\d.]+)?\)', blk).group(0)
        nets = {}
        for m in re.finditer(r'\(pad "([^"]+)"[^\n]*\n(?:[^\n]*\n)*?\t\t\)\n', blk):
            nt = re.search(r'\(net "([^"]*)"\)', m.group(0))
            nets[m.group(1)] = nt.group(1) if nt else None
        lib = open(LIBFP, encoding="utf-8").read()
        lib = lib.replace('(footprint "APMemory_USON-8L_3x2mm_P0.5mm"',
                          '(footprint "FlightControllerV2:APMemory_USON-8L_3x2mm_P0.5mm"', 1)
        # placement belongs on the board, not in the library
        lib = lib.replace('  (layer "F.Cu")\n',
                          '  (layer "F.Cu")\n\t\t(uuid "%s")\n\t\t%s\n' % (uuid.uuid4(), at), 1)
        lib = lib.replace('(property "Reference" "REF**" (at 0 -2.6 0)',
                          '(property "Reference" "U6" (at 0 -3.4 0)', 1)
        # attach nets to the pads
        def addnet(m):
            num = m.group(1)
            if nets.get(num) is None:
                return m.group(0)
            return m.group(0).replace('\n\t\t\t(layers', '\n\t\t\t(net "%s")\n\t\t\t(layers' % nets[num], 1)
        lib = re.sub(r'\(pad "([^"]+)"[^\n]*\n(?:[^\n]*\n)*?\t\t\)\n',
                     addnet, lib, flags=0)
        return text[:b[0]] + lib.rstrip() + text[b[1]:]
    return text

def main():
    text = open(PCB, encoding="utf-8").read()

    # C27/C28 moved to the daughterboard -> drop them FIRST, then derive spans,
    # so every byte offset below refers to the text we are actually editing.
    drop = []
    for _ in range(4):
        blocks = footprint_blocks(text)
        hit = None
        for b in blocks:
            ref = re.search(r'\(property "Reference" "([^"]+)"', b[2]).group(1)
            if ref in ("C27", "C28"):
                hit = b
                break
        if hit is None:
            break
        i, j = hit[0], hit[1]
        k = i
        while k > 0 and text[k - 1] in ' \t':
            k -= 1
        if k > 0 and text[k - 1] == '\n':
            k -= 1
        drop.append(re.search(r'\(property "Reference" "([^"]+)"', hit[2]).group(1))
        text = text[:k] + text[j:]

    blocks = footprint_blocks(text)
    refs, sizes, spans = {}, {}, {}
    for b in blocks:
        ref = re.search(r'\(property "Reference" "([^"]+)"', b[2]).group(1)
        refs[ref] = b
        sizes[ref] = bbox(b[2])
        spans[ref] = (b[0], b[1])
    print("footprints found:", len(refs), "| removed (moved to daughterboard):", drop)

    targets = dict((r, (x, y)) for r, (x, y, _rot) in FIXED.items())
    for name, zone, members in ZONES:
        missing = [m for m in members if m not in refs]
        if missing:
            raise SystemExit(f"{name}: unknown refs {missing}")
        targets.update(shelf(zone, members, sizes))

    unplaced = [r for r in refs if r not in targets]
    if unplaced:
        raise SystemExit(f"unplaced: {unplaced}")

    # rewrite the (at ...) of each footprint, back to front
    edits = []
    for ref, (x, y) in targets.items():
        i, j = spans[ref]
        block = text[i:j]
        rot = ROT.get(ref, 0)
        newblock = re.sub(r'\(at [-\d.]+ [-\d.]+(?: [-\d.]+)?\)', f'(at {x} {y} {rot})', block, count=1)
        edits.append((i, j, newblock))
    for i, j, newblock in sorted(edits, key=lambda e: -e[0]):
        text = text[:i] + newblock + text[j:]

    # board outline on Edge.Cuts
    def line(a, b_):
        return (f'\t(gr_line (start {a[0]} {a[1]}) (end {b_[0]} {b_[1]})\n'
                f'\t\t(stroke (width 0.1) (type solid)) (layer "Edge.Cuts")\n'
                f'\t\t(uuid "{uuid.uuid4()}")\n\t)\n')

    if 'Edge.Cuts"' in text and '(gr_line' not in text:
        corners = [(0, 0), (BOARD_W, 0), (BOARD_W, BOARD_H), (0, BOARD_H)]
        outline = "".join(line(corners[k], corners[(k + 1) % 4]) for k in range(4))
        close = text.rstrip().rfind(')')
        text = text[:close] + outline + text[close:]

    text = refresh_u6(text)
    open(PCB, "w", encoding="utf-8").write(text)
    print(f"placed {len(targets)} footprints on a {BOARD_W} x {BOARD_H} mm board; outline added")
    for name, zone, members in ZONES:
        print(f"  {name:9s} {len(members)} parts  zone {zone}")


if __name__ == "__main__":
    main()
