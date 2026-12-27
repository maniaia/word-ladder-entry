#!/usr/bin/env python3
"""Word Ladder Blitz solver - adapted for make.fun grader docker environment.

Grader runs: python3 -P -s /bot/main.py
Constraints:
- /bot: only git-tracked files, mode 0444/0555, user 65534
- /output: writable, files must be 0644 (readable by anyone), directories 0755
- Filenames: only letters, digits, _ (no .gitkeep, .DS_Store, etc.)
- 512MB memory, 60s wall time, 1 CPU, no network
- Python3 -P does not add /bot to sys.path (must insert explicitly)
"""

import os
import sys

# Must insert /bot into sys.path since grader uses python3 -P -s /bot/main.py
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# Minimal solve function - bidirectional BFS with pattern buckets
T01 = [bytes(49 if b == 97 + c else 48 for b in range(256)) for c in range(26)]
ALL_MASK = [((1 << n) - 1) for n in range(502)]


def solve(start, end, words):
    """Find shortest word ladder from start to end using dictionary words."""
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
    """Process a single input file and write result to output file."""
    try:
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
        # Write output with immediate 0644 permissions
        with open(outp, "w", encoding="utf-8", newline="\n") as f:
            f.write("\n".join(ans))
            f.write("\n")
        # Ensure file is readable by anyone (grader requirement)
        try:
            os.chmod(outp, 0o644)
        except OSError:
            pass
        # Ensure parent directory is enterable
        dirpath = os.path.dirname(outp)
        if dirpath and os.path.isdir(dirpath):
            try:
                os.chmod(dirpath, 0o755)
            except OSError:
                pass
    except Exception as e:
        # Write error message to output
        try:
            with open(outp, "w", encoding="utf-8", newline="\n") as f:
                f.write("ERROR: " + str(e)[:100] + "\n")
            try:
                os.chmod(outp, 0o644)
            except OSError:
                pass
        except OSError:
            pass


def main():
    """Main entry point - read from MAKEFUN_INPUT_DIR, write to MAKEFUN_OUTPUT_DIR."""
    idir = os.environ.get("MAKEFUN_INPUT_DIR") or "/input"
    odir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"

    # Ensure directories exist and are accessible
    try:
        os.makedirs(idir, exist_ok=True)
        os.chmod(idir, 0o755)
    except OSError:
        pass
    try:
        os.makedirs(odir, exist_ok=True)
        os.chmod(odir, 0o755)
    except OSError:
        pass

    # Process all .in files from input directory
    try:
        for name in sorted(os.listdir(idir)):
            if name.endswith(".in"):
                inp = os.path.join(idir, name)
                outp = os.path.join(odir, name[:-3] + ".out")
                # Skip if output already exists and is non-empty (grader may check)
                process_file(inp, outp)
    except OSError:
        pass


if __name__ == "__main__":
    main()