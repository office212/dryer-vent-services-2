"""Contour drawings for the ISOBAR theme, computed at build time (marching squares, joined into smooth paths)."""
import math


def _edge(v0, v1, level):
    return (level - v0) / (v1 - v0) if v1 != v0 else .5


def lines(f, w, h, cell=12, x0=0, y0=0):
    """Every whole-number contour of f over the box, as {level: [(points, closed)]}."""
    nx, ny = int(math.ceil(w / cell)) + 1, int(math.ceil(h / cell)) + 1
    g = [[f(x0 + i * cell, y0 + j * cell) for i in range(nx)] for j in range(ny)]
    pts, links = {}, {}
    for j in range(ny - 1):
        for i in range(nx - 1):
            a, b, c, d = g[j][i], g[j][i + 1], g[j + 1][i + 1], g[j + 1][i]
            for lv in range(math.ceil(min(a, b, c, d)), math.floor(max(a, b, c, d)) + 1):
                k = (a >= lv) | (b >= lv) << 1 | (c >= lv) << 2 | (d >= lv) << 3
                if k in (0, 15):
                    continue
                T, R, B, L = (0, i, j), (1, i + 1, j), (0, i, j + 1), (1, i, j)
                up = (a + b + c + d) / 4 >= lv
                segs = {1: [(L, T)], 14: [(L, T)], 2: [(T, R)], 13: [(T, R)], 4: [(R, B)], 11: [(R, B)], 8: [(B, L)], 7: [(B, L)],
                        3: [(L, R)], 12: [(L, R)], 6: [(T, B)], 9: [(T, B)],
                        5: [(L, B), (T, R)] if up else [(L, T), (R, B)], 10: [(L, T), (R, B)] if up else [(L, B), (T, R)]}[k]
                P, K = pts.setdefault(lv, {}), links.setdefault(lv, {})
                for s in segs:
                    for e in s:
                        if e not in P:
                            o, ei, ej = e
                            if o == 0:
                                P[e] = (x0 + (ei + _edge(g[ej][ei], g[ej][ei + 1], lv)) * cell, y0 + ej * cell)
                            else:
                                P[e] = (x0 + ei * cell, y0 + (ej + _edge(g[ej][ei], g[ej + 1][ei], lv)) * cell)
                    K.setdefault(s[0], []).append(s[1])
                    K.setdefault(s[1], []).append(s[0])
    out = {}
    for lv, K in links.items():
        P, seen, chains = pts[lv], set(), []
        for start in [e for e in K if len(K[e]) == 1] + list(K):
            if start in seen:
                continue
            run, cur = [], start
            while cur is not None:
                seen.add(cur)
                run.append(P[cur])
                cur = next((n for n in K[cur] if n not in seen), None)
            chains.append((run, len(K[start]) == 2 and len(run) > 3))
        out[lv] = chains
    return out


def _path(run, closed):
    n = len(run)
    if n < 3 or (closed and n < 6):
        return ''
    mid = lambda p, q: ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2)
    s = lambda v: ('%.1f' % v).rstrip('0').rstrip('.').replace('-0.', '-.') if abs(v) >= .05 else '0'
    rng = range(n) if closed else range(1, n - 1)          # one light smoothing pass takes the grid out of the line
    soft = {i: tuple((run[i - 1][k] + 2 * run[i][k] + run[(i + 1) % n][k]) / 4 for k in (0, 1)) for i in rng}
    run = [soft.get(i, run[i]) for i in range(n)]
    if closed:
        run = run + run[:2]
        cur = mid(run[0], run[1])
    else:
        cur = run[0]
    d, first = 'M%s %s' % (s(cur[0]), s(cur[1])), True
    cx, cy = float(s(cur[0])), float(s(cur[1]))
    for i in range(1, len(run) - 1):
        m = run[i + 1] if (i == len(run) - 2 and not closed) else mid(run[i], run[i + 1])
        a = [s(run[i][0] - cx), s(run[i][1] - cy), s(m[0] - cx), s(m[1] - cy)]
        d += ('q' if first else ' ') + ' '.join(a)
        first = False
        cx, cy = cx + float(a[2]), cy + float(a[3])
    return d + ('z' if closed else '')


def paths(f, w, h, cell=12, index=5):
    """(fine contours, index contours) as two path strings."""
    fine, heavy = [], []
    for lv, chains in sorted(lines(f, w + cell, h + cell, cell, -cell / 2, -cell / 2).items()):
        (heavy if index and lv % index == 0 else fine).extend(_path(*c) for c in chains)
    return ''.join(fine), ''.join(heavy)


def bump(x, y, cx, cy, sx, sy=None):
    return math.exp(-(((x - cx) / sx) ** 2 + ((y - cy) / (sy or sx)) ** 2))
