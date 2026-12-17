import os

# Translation tables: open cells -> 1, walls/newlines -> 0 (for the list BFS),
# and open cells -> '1', walls/newlines -> '0' (for the bitset BFS).
_TO01 = bytes(1 if i not in (35, 10) else 0 for i in range(256))
_TOASCII = bytes(49 if i not in (35, 10) else 48 for i in range(256))


def _bfs(g, front, e, w, d):
    """Level-by-level BFS on a list grid (1 = unvisited open, 0 = wall/seen).

    The grid carries a guard row of zeros above and below and the newline
    column acts as a wall, so neighbour indices never wrap or leave range.
    """
    while front:
        d += 1
        nxt = []
        app = nxt.append
        for x in front:
            n = x - 1
            if g[n]:
                if n == e:
                    return d
                g[n] = 0
                app(n)
            n = x + 1
            if g[n]:
                if n == e:
                    return d
                g[n] = 0
                app(n)
            n = x - w
            if g[n]:
                if n == e:
                    return d
                g[n] = 0
                app(n)
            n = x + w
            if g[n]:
                if n == e:
                    return d
                g[n] = 0
                app(n)
        front = nxt
    return -1


def _solve_python(m, w, s, e):
    g = list(b"\0" * w + m.translate(_TO01) + b"\0" * w)
    g[s + w] = 0
    return _bfs(g, [s + w], e + w, w, 0)


def _solve(m):
    total = len(m)
    c = m.find(b"\n")
    if c < 0:
        c = total
    w = c + 1
    s = m.find(b"S")
    e = m.find(b"E")
    sr, sc = divmod(s, w)
    er, ec = divmod(e, w)
    dman = abs(sr - er) + abs(sc - ec)
    walls = m.count(b"#")
    if walls == 0:
        return dman
    # Dense / corridor-like mazes and short or thin ones favour the plain
    # list BFS; open mazes with a wide frontier favour whole-grid bitset
    # expansion (one big-int step per BFS level, all in C).
    if walls * 5 >= total * 2 or dman < 80 or (total - walls) * 1625 < total * dman:
        return _solve_python(m, w, s, e)

    # Bitset BFS. Bit position of a cell mirrors its index in m; orient the
    # integer so S sits on the high-bit side, letting the ints shrink as
    # the search advances. The newline column is a zero bit, so horizontal
    # shifts cannot wrap between rows.
    rev = s > e
    bits = m.translate(_TOASCII)
    if rev:
        bits = bits[::-1]
        sbit = 1 << s
        ebit = 1 << e
    else:
        sbit = 1 << (total - 1 - s)
        ebit = 1 << (total - 1 - e)
    open_int = int(bits, 2)
    avail = open_int ^ sbit
    f = sbit
    d = 0
    probe = 48
    while f:
        d += 1
        f = ((f << 1) | (f >> 1) | (f << w) | (f >> w)) & avail
        if f & ebit:
            return d
        avail ^= f
        if d == probe:
            visited = open_int ^ avail
            if visited.bit_count() >= max(400, total // 380):
                continue  # wide frontier: stay with the bitset
            # Narrow frontier (corridor / twisted path): hand the exact
            # BFS state over to the list BFS, which is far cheaper per
            # level there. Visited cells are few at this point.
            g = list(b"\0" * w + m.translate(_TO01) + b"\0" * w)
            front = []
            if rev:
                v = visited
                while v:
                    lsb = v & -v
                    g[lsb.bit_length() - 1 + w] = 0
                    v ^= lsb
                while f:
                    lsb = f & -f
                    front.append(lsb.bit_length() - 1 + w)
                    f ^= lsb
            else:
                base = w + total - 1
                v = visited
                while v:
                    lsb = v & -v
                    g[base - (lsb.bit_length() - 1)] = 0
                    v ^= lsb
                while f:
                    lsb = f & -f
                    front.append(base - (lsb.bit_length() - 1))
                    f ^= lsb
            return _bfs(g, front, e + w, w, d)
    return -1


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR") or "/input"
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    name = None
    for entry in os.listdir(in_dir):
        if entry.endswith(".in"):
            name = entry
            break
        if name is None:
            name = entry
    with open(os.path.join(in_dir, name), "rb") as fh:
        data = fh.read()
    answers = [_solve(m) for m in data.split(b"\n\n") if m]
    out_name = name[:-3] + ".out" if name.endswith(".in") else name + ".out"
    with open(os.path.join(out_dir, out_name), "wb") as fh:
        fh.write(("\n".join(map(str, answers)) + "\n").encode())


main()
