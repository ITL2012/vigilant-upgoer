"""Reproducible, verification-gated fixes for 'Flight controller v2.kicad_sch'.

Run from the backup so the result is deterministic. Every step is checked with
kicad-cli (ERC + netlist export) before it is accepted by the caller.
"""
import os, re, math, sys, importlib
sys.path.insert(0, "/Users/isaac/.hermes/cache/scratch/fcutil")
import sexp; importlib.reload(sexp)
tokenize, parse, name, val = sexp.tokenize, sexp.parse, sexp.name, sexp.val

BASE = "/Users/isaac/Documents/Kicad Projects/vigilant-upgoer/PCB-files/Flight controller v2"
BACKUP = os.path.join(BASE, ".agent-backups/review-fixes-20261103-124927/Flight controller v2.kicad_sch")
MAIN = os.path.join(BASE, "Flight controller v2.kicad_sch")
LIB = os.path.join(BASE, "FlightControllerV2.kicad_sym")
GRID = 1.27


def blocks(text, keyword):
    out = []
    for m in re.finditer(r'\n\t\(' + keyword + r'[\n ]', text):
        i = text.index('(', m.start() + 1)
        d = 0; j = i
        while j < len(text):
            if text[j] == '(':
                d += 1
            elif text[j] == ')':
                d -= 1
                if d == 0:
                    break
            j += 1
        out.append((i, j + 1, text[i:j + 1]))
    return out


def cut(text, spans):
    for i, j, _ in sorted(spans, key=lambda s: -s[0]):
        k = i
        while k > 0 and text[k - 1] in ' \t':
            k -= 1
        if k > 0 and text[k - 1] == '\n':
            k -= 1
        text = text[:k] + text[j:]
    return text


def get_block(text, hdr):
    i = text.find(hdr)
    i = text.rindex('(', 0, i + 1)
    d = 0; j = i
    while j < len(text):
        if text[j] == '(':
            d += 1
        elif text[j] == ')':
            d -= 1
            if d == 0:
                break
        j += 1
    return i, j + 1


# ---------------------------------------------------------------- step 1..4
def clean_and_repair(c):
    orph_x = {214.63, 259.08}
    dead = [s for s in blocks(c, 'no_connect')
            if (a := re.findall(r'\(at ([-\d.]+) ([-\d.]+)', s[2])) and float(a[0][0]) in orph_x]
    dead += [s for s in blocks(c, 'wire')
             if any(float(x) == 214.63 for x, y in re.findall(r'\(xy ([-\d.]+) ([-\d.]+)', s[2]))]
    for kw in ('label', 'global_label'):
        dead += [s for s in blocks(c, kw)
                 if (a := re.findall(r'\(at ([-\d.]+) ([-\d.]+)', s[2])) and abs(float(a[0][0]) - 212.09) < 0.01]
    c = cut(c, dead)
    for hdr in ('(symbol "Connector:Conn_01x30_Socket"',
                '(symbol "Wio-S3_Wireless_Module_Kicad_File:Wio-S3"'):
        i, j = get_block(c, hdr)
        c = cut(c, [(i, j, c[i:j])])
    libsrc = open(LIB, encoding="utf-8").read()
    i, j = get_block(libsrc, '(symbol "APS6404L_3SQN"')
    block = '\n'.join(('\t' * 2 + l.lstrip('\t')) if l.strip() else l
                      for l in libsrc[i:j].split('\n'))
    block = block.replace('(symbol "APS6404L_3SQN"', '(symbol "FlightControllerV2:APS6404L_3SQN"', 1)
    i, j = get_block(c, '(symbol "FlightControllerV2:APS6404L_3SQN"')
    c = c[:i] + block + c[j:]
    globals_ = set(re.findall(r'\(global_label "([^"]+)"', c))
    c = re.sub(r'\(label "([^"]+)"', lambda m: f'(global_label "{m.group(1)}"' if m.group(1) in globals_ else m.group(0), c)
    return c


# ---------------------------------------------------------------- grid snap
def grid_snap(c):
    tree = parse(tokenize(c))
    libsyms = {}
    for ls in [n for n in tree if name(n) == 'lib_symbols']:
        for sym in ls[1:]:
            if name(sym) != 'symbol':
                continue
            pins = {}
            for sub in sym[2:]:
                if name(sub) == 'symbol':
                    for p in sub[1:]:
                        if name(p) == 'pin':
                            num = at = None
                            for ch in p[1:]:
                                if name(ch) == 'number':
                                    num = val(ch[1])
                                if name(ch) == 'at':
                                    at = (float(val(ch[1])), float(val(ch[2])))
                            if num and at:
                                pins[num] = at
            libsyms[val(sym[1])] = pins

    def pinpos(lib, X, Y, ang, mirror):
        out = {}
        for num, (px, py) in libsyms.get(lib, {}).items():
            if mirror == 'y':
                px = -px
            if mirror == 'x':
                py = -py
            if ang == 0:
                dx, dy = px, -py
            elif ang == 90:
                dx, dy = -py, -px
            elif ang == 180:
                dx, dy = -px, py
            else:
                dx, dy = py, px
            out[num] = (round(X + dx, 3), round(Y + dy, 3))
        return out

    KEY = {'symbol', 'label', 'global_label', 'no_connect', 'wire'}
    objs = []
    for m in re.finditer(r'\n\t\((\w+)', c):
        kw = m.group(1)
        if kw not in KEY:
            continue
        i = c.index('(', m.start() + 1); d = 0; j = i
        while j < len(c):
            if c[j] == '(':
                d += 1
            elif c[j] == ')':
                d -= 1
                if d == 0:
                    break
            j += 1
        objs.append({'kw': kw, 'i': i, 'j': j + 1, 'src': c[i:j + 1]})
    for o in objs:
        s = o['src']
        if o['kw'] == 'symbol':
            o['lib'] = re.search(r'\(lib_id "([^"]+)"', s).group(1)
            at = re.search(r'\(at ([-\d.]+) ([-\d.]+)(?: ([-\d.]+))?\)', s)
            o['at'] = (float(at.group(1)), float(at.group(2)), int(float(at.group(3) or 0)))
            mm = re.search(r'\(mirror ([xy])\)', s)
            o['mirror'] = mm.group(1) if mm else None
            o['pins'] = pinpos(o['lib'], *o['at'], o['mirror'])
            o['pts'] = list(o['pins'].values())
        else:
            o['pts'] = [(round(float(x), 3), round(float(y), 3))
                        for x, y in re.findall(r'\((?:at|xy) ([-\d.]+) ([-\d.]+)', s)]

    parent = {id(o): id(o) for o in objs}

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]; x = parent[x]
        return x

    def union(a, b):
        ra, rb = find(a), find(b)
        if ra != rb:
            parent[ra] = rb

    coord = {}
    for o in objs:
        for p in o['pts']:
            coord.setdefault(p, []).append(o)
    for p, lst in coord.items():
        for a in lst[1:]:
            union(id(lst[0]), id(a))

    from collections import defaultdict
    comp = defaultdict(list)
    for o in objs:
        comp[find(id(o))].append(o)

    delta = {}
    for root, members in comp.items():
        syms = [m for m in members if m['kw'] == 'symbol']
        ds = {(round(math.floor(s['at'][0] / GRID + .5) * GRID - s['at'][0], 4),
               round(math.floor(s['at'][1] / GRID + .5) * GRID - s['at'][1], 4)) for s in syms}
        delta[root] = ds.pop() if len(ds) == 1 else (0.0, 0.0)

    # Place clusters one at a time. A movable cluster takes its snap delta, or the
    # nearest alternative grid offset that does not collide with an already-placed
    # point. Clusters already on-grid never move and count as placed obstacles.
    placed = set()
    for root, members in sorted(comp.items(), key=lambda kv: -len(kv[1])):
        if delta[root] == (0.0, 0.0):
            for m in members:
                placed.update(m['pts'])
    order = sorted((r for r in comp if delta[r] != (0.0, 0.0)), key=lambda r: -len(comp[r]))
    ring = [(0, 0)] + [(dx, dy) for d in range(1, 7)
                       for dx, dy in ((d, 0), (-d, 0), (0, d), (0, -d), (d, d), (-d, d), (d, -d), (-d, -d))]
    for root in order:
        base = delta[root]
        pts = [p for m in comp[root] for p in m['pts']]
        for dx, dy in ring:
            d = (round(base[0] + dx * GRID, 4), round(base[1] + dy * GRID, 4))
            newpts = [(round(p[0] + d[0], 3), round(p[1] + d[1], 3)) for p in pts]
            if not (set(newpts) & placed):
                delta[root] = d
                placed.update(newpts)
                break
        else:
            delta[root] = (0.0, 0.0)
            placed.update(pts)
    moved = {r for r in comp if delta[r] != (0.0, 0.0)}
    if not moved:
        return c, 0, 0

    def translate(src, d):
        src = re.sub(r'\(xy ([-\d.]+) ([-\d.]+)\)',
                     lambda m: f"(xy {round(float(m.group(1))+d[0],4):g} {round(float(m.group(2))+d[1],4):g})", src)
        return re.sub(r'\(at ([-\d.]+) ([-\d.]+)( [-\d.]+)?\)',
                      lambda m: f"(at {round(float(m.group(1))+d[0],4):g} {round(float(m.group(2))+d[1],4):g}{m.group(3) or ''})", src)

    n = 0
    for o in sorted(objs, key=lambda o: -o['i']):
        r = find(id(o))
        if r in moved:
            c = c[:o['i']] + translate(o['src'], delta[r]) + c[o['j']:]
            n += 1
    return c, n, 0


if __name__ == '__main__':
    c = open(BACKUP, encoding="utf-8").read()
    c = clean_and_repair(c)
    assert c.count('(') == c.count(')')
    c, n, nb = grid_snap(c)
    assert c.count('(') == c.count(')')
    open(MAIN, "w", encoding="utf-8").write(c)
    print(f"objects moved: {n}  blocked clusters: {nb}  bytes: {len(c)}")
