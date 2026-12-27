import os
import sys

T01 = [bytes(49 if b == 97 + c else 48 for b in range(256)) for c in range(26)]
ALL_MASK = [((1 << n) - 1) for n in range(502)]


def solve(start, end, words):
    if start == end:
        return 0
    try:
        e = words.index(end)
    except ValueError:
        return -1
    L = len(start)
    if len(end) != L:
        return -1
    d = 0
    for a, b in zip(start, end):
        if a != b:
            d += 1
            if d > 1:
                break
    if d == 1:
        return 1
    n = len(words)
    if n <= 1:
        return -1

    # Columns reversed: in the packed int, bit i (from int(..., 2)) is words[i].
    cols = [bytes(col)[::-1] for col in zip(*words)]
    all_mask = ALL_MASK[n]
    masks = [[None] * 26 for _ in range(L)]
    T = T01
    rng = range(L)
    r_rev = range(L - 1, -1, -1)
    ms = [0] * L
    pref = [all_mask] * (L + 1)

    ebit = 1 << e
    visB = ebit
    frontB = ebit
    dB = 0

    try:
        s = words.index(start)
    except ValueError:
        s = -1

    if s >= 0:
        visA = 1 << s
        frontA = visA
        dA = 0
    else:
        # Neighbours of a START outside the dictionary: words one change away.
        acc = all_mask
        for p in rng:
            c = start[p] - 97
            row = masks[p]
            mm = row[c]
            if mm is None:
                mm = int(cols[p].translate(T[c]), 2)
                row[c] = mm
            ms[p] = mm
            acc = pref[p + 1] = acc & mm
        fm = 0
        acc = all_mask
        for p in r_rev:
            fm |= pref[p] & acc & ~ms[p]
            acc &= ms[p]
        if not fm:
            return -1
        if fm & ebit:
            return 1
        visA = fm
        frontA = fm
        dA = 1

    # Bidirectional BFS over 1-bit-per-word masks; both sides expand the
    # smaller frontier.  At the first meeting the two explored balls are
    # disjoint, so dA + dB + 1 is the exact shortest distance.
    while frontA and frontB:
        if frontA.bit_count() <= frontB.bit_count():
            nxt = 0
            m = frontA
            while m:
                lsb = m & -m
                w = words[lsb.bit_length() - 1]
                m ^= lsb
                acc = all_mask
                for p in rng:
                    c = w[p] - 97
                    row = masks[p]
                    mm = row[c]
                    if mm is None:
                        mm = int(cols[p].translate(T[c]), 2)
                        row[c] = mm
                    ms[p] = mm
                    acc = pref[p + 1] = acc & mm
                acc = all_mask
                for p in r_rev:
                    nxt |= pref[p] & acc & ~ms[p]
                    acc &= ms[p]
            nxt &= ~visA
            if not nxt:
                return -1
            if nxt & visB:
                return dA + dB + 1
            visA |= nxt
            frontA = nxt
            dA += 1
        else:
            nxt = 0
            m = frontB
            while m:
                lsb = m & -m
                w = words[lsb.bit_length() - 1]
                m ^= lsb
                acc = all_mask
                for p in rng:
                    c = w[p] - 97
                    row = masks[p]
                    mm = row[c]
                    if mm is None:
                        mm = int(cols[p].translate(T[c]), 2)
                        row[c] = mm
                    ms[p] = mm
                    acc = pref[p + 1] = acc & mm
                acc = all_mask
                for p in r_rev:
                    nxt |= pref[p] & acc & ~ms[p]
                    acc &= ms[p]
            nxt &= ~visB
            if not nxt:
                return -1
            if nxt & visA:
                return dA + dB + 1
            visB |= nxt
            frontB = nxt
            dB += 1
    return -1


def process_file(inp, outp):
    with open(inp, "rb") as f:
        toks = f.read().split()
    ntok = len(toks)
    i = 0
    ans = []
    ap = ans.append
    slv = solve
    while i < ntok:
        T = int(toks[i])
        i += 1
        for _ in range(T):
            s = toks[i]
            e = toks[i + 1]
            n = int(toks[i + 2])
            i += 3
            ws = toks[i : i + n]
            i += n
            ap(str(slv(s, e, ws)))
    with open(outp, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(ans))
        f.write("\n")


def main():
    if len(sys.argv) >= 3:
        process_file(sys.argv[1], sys.argv[2])
    else:
        idir = os.environ.get("MAKEFUN_INPUT_DIR") or "/input"
        odir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
        for name in sorted(os.listdir(idir)):
            if name.endswith(".in"):
                process_file(os.path.join(idir, name), os.path.join(odir, name[:-3] + ".out"))


if __name__ == "__main__":
    main()
