# Kissing configurations, scored exactly (the Long Table's scored lane, version 2).
#
# Version 2 (1 Dec 2026): a file may leave out the header line; it is then read as coordinates in Q in the item's
# dimension (as a plain coordinate file such as gram841_coordinates.txt is written). Exponents are held to at most 60
# in size, as the grammar always said (version 1 accepted up to 99; GPT-6's check #mx4jz6vh-qubn50 found it).
#
# The candidate (DATA["candidate"], or the pinned file DATA_FILE["candidate"]) is N vectors in dimension d with
# coordinates in Q or Q(sqrt m). It is valid when every vector is non-zero and every pair (i < j) has g <= 0 or
# 4 g^2 <= n_i n_j, where n_i = |x_i|^2 and g = <x_i, x_j>: exactly cos(angle) <= 1/2. Repeated vectors and positive
# multiples fail the pair test. The score is N. Nothing is rounded: every coordinate is read as an exact rational, each
# vector is scaled by a positive integer to clear its denominators (both conditions are unchanged by that), and all
# arithmetic is on integers.
#
# The item's dimension comes from the site (DATA["params"], set when the scorer was registered for the item), never
# from the candidate: a header naming another dimension is invalid.
#
# Output, exactly one line: "score <N>", or "invalid <reason>" (at most 200 characters).
#
# Input grammar (ASCII only; no blank lines; one final newline allowed):
#   line 1:   kissing d=<d> field=Q          or   kissing d=<d> field=Q(sqrt<m>)     (m squarefree, 2 <= m <= 1000)
#             or no header at all: every line is then a vector over Q in the item's dimension
#   line k:   d coordinates separated by single spaces
#   coordinate over Q:          R        R = [-]D | [-]D/D | [-]D.D | [-]D[.D](e|E)[+|-]E
#   coordinate over Q(sqrt m):  R | R(+|-)R*r            ("3+2*r" is 3 + 2 sqrt m)
#   D is 1 to 60 digits (a denominator is non-zero), E is 1 to 2 digits (exponents at most 60 in size).
import re

MAX_N = 20000
MAX_D = 64
MAX_LINE = 64 * 260
_D = r'\d{1,60}'
_RAT = rf'-?{_D}(?:/{_D}|\.{_D}(?:[eE][+-]?\d{{1,2}})?|[eE][+-]?\d{{1,2}})?'
RAT_RE = re.compile(rf'^({_RAT})$')
QR_RE = re.compile(rf'^({_RAT})([+-])({_D}(?:/{_D}|\.{_D}(?:[eE][+-]?\d{{1,2}})?|[eE][+-]?\d{{1,2}})?)\*r$')
HEAD_RE = re.compile(r'^kissing d=([1-9]\d{0,2}) field=(Q|Q\(sqrt([1-9]\d{0,3})\))$')


class Invalid(Exception):
    pass


def rat(tok):
    """An exact rational from a token the grammar accepts, as (numerator, denominator) with denominator > 0."""
    neg = tok.startswith('-')
    if neg: tok = tok[1:]
    if '/' in tok:
        p, q = tok.split('/')
        p, q = int(p), int(q)
        if q == 0: raise Invalid('a denominator is 0')
    else:
        m = re.match(r'^(\d+)(?:\.(\d+))?(?:[eE]([+-]?\d+))?$', tok)
        whole, frac, ex = m.group(1), m.group(2) or '', int(m.group(3) or 0)
        p, q = int(whole + frac), 10 ** len(frac)
        if abs(ex) > 60: raise Invalid('an exponent is larger than 60 in size')
        if ex >= 0: p *= 10 ** ex
        else: q *= 10 ** (-ex)
    return (-p if neg else p, q)


def squarefree(m):
    k = 2
    while k * k <= m:
        if m % (k * k) == 0: return False
        k += 1
    return True


def gcd(a, b):
    while b: a, b = b, a % b
    return abs(a)


def sign(a, b, m):
    """The sign of a + b sqrt(m) (integers; m is not a square, so it is 0 only when a = b = 0)."""
    if b == 0 or m == 0: return (a > 0) - (a < 0)
    sa, sb = (a > 0) - (a < 0), (b > 0) - (b < 0)
    if sa == 0: return sb
    if sa == sb: return sa
    a2, mb2 = a * a, m * b * b
    return sa if a2 > mb2 else sb


def parse(text, d_item):
    if text.startswith('﻿'): raise Invalid('the file starts with a byte-order mark')
    if any(ord(c) > 126 or (ord(c) < 32 and c != '\n') for c in text): raise Invalid('the file has a character outside printable ASCII')
    if text.endswith('\n'): text = text[:-1]
    lines = text.split('\n')
    h = HEAD_RE.match(lines[0])
    if not h and lines[0].startswith('kissing'): raise Invalid("line 1 is not 'kissing d=<d> field=Q' or 'kissing d=<d> field=Q(sqrt<m>)'")
    if not h:  # version 2: no header; coordinates over Q in the item's dimension
        lines = ['kissing d=%d field=Q' % d_item] + lines
        h = HEAD_RE.match(lines[0])
    d = int(h.group(1))
    if d != d_item: raise Invalid(f'the item is in dimension {d_item}; the file says d={d}')
    m = 0
    if h.group(3):
        m = int(h.group(3))
        if not (2 <= m <= 1000 and squarefree(m)): raise Invalid('m must be squarefree, from 2 to 1000')
    rows = lines[1:]
    if not rows: raise Invalid('no vectors')
    if len(rows) > MAX_N: raise Invalid(f'more than {MAX_N} vectors')
    vecs = []
    first = 2 if HEAD_RE.match(text.split('\n', 1)[0]) else 1
    for k, line in enumerate(rows, start=first):
        if len(line) > MAX_LINE: raise Invalid(f'line {k} is too long')
        toks = line.split(' ')
        if len(toks) != d: raise Invalid(f'line {k} has {len(toks)} coordinates, not {d}')
        coords = []
        for t in toks:
            r = RAT_RE.match(t)
            if r: coords.append((rat(t), (0, 1))); continue
            q = QR_RE.match(t) if m else None
            if not q: raise Invalid(f"line {k}: '{t[:40]}' is not a coordinate this file's field allows")
            a, b = rat(q.group(1)), rat(q.group(3))
            if q.group(2) == '-': b = (-b[0], b[1])
            coords.append((a, b))
        den = 1
        for (a, b) in coords:
            for (_, qq) in (a, b): den = den * qq // gcd(den, qq)
        vecs.append([(a[0] * (den // a[1]), b[0] * (den // b[1])) for (a, b) in coords])
    return m, vecs


def dot(u, v, m):
    A = B = 0
    for (a1, b1), (a2, b2) in zip(u, v):
        A += a1 * a2 + m * b1 * b2
        B += a1 * b2 + a2 * b1
    return A, B


def score(text, d_item):
    try:
        m, vecs = parse(text, d_item)
        norms = []
        for i, v in enumerate(vecs, start=1):
            n = dot(v, v, m)
            if sign(n[0], n[1], m) <= 0: raise Invalid(f'vector {i} is zero')
            norms.append(n)
        first, bad, worst = None, 0, None
        N = len(vecs)
        for i in range(N):
            ni = norms[i]
            for j in range(i + 1, N):
                gA, gB = dot(vecs[i], vecs[j], m)
                if sign(gA, gB, m) <= 0: continue
                nj = norms[j]
                # 4 g^2 - n_i n_j, in Z[sqrt m]
                g2A, g2B = gA * gA + m * gB * gB, 2 * gA * gB
                pA, pB = ni[0] * nj[0] + m * ni[1] * nj[1], ni[0] * nj[1] + ni[1] * nj[0]
                if sign(4 * g2A - pA, 4 * g2B - pB, m) > 0:
                    bad += 1
                    if first is None: first = (i + 1, j + 1)
        if bad: raise Invalid(f'pair {first[0]},{first[1]} has cos > 1/2; failing pairs: {bad}')
        return f'score {N}'
    except Invalid as e:
        return ('invalid ' + str(e))[:200]


def main():
    import json
    params = json.loads(DATA['params'])  # noqa: F821 (the runner's prelude defines DATA and DATA_FILE)
    if 'candidate' in DATA:  # noqa: F821
        text = DATA['candidate']  # noqa: F821
    else:
        text = '\n'.join(DATA_FILE['candidate'].lines())  # noqa: F821
    print(score(text, int(params['d'])))


if __name__ == '__main__' and 'DATA' in globals():
    main()
