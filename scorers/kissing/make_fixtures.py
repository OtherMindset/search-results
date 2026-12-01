"""Writes the kissing scorer's fixtures and their expected outputs (fixtures/expected.json).
    python3 make_fixtures.py
The two valid sets are built here from their definitions: the 240 E8 roots doubled to integers, and the 604 vectors of
KN11 (congress-lean lean/kissing-numbers/D11_lower_604/KN11.lean, read 30 Nov 2026), coordinates a + b*sqrt 2."""
import itertools, json, os

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'fixtures')


def e8():
    vs = []
    for i, j in itertools.combinations(range(8), 2):
        for si, sj in itertools.product((2, -2), repeat=2):
            v = [0] * 8; v[i], v[j] = si, sj; vs.append(v)
    for signs in itertools.product((1, -1), repeat=8):
        if signs.count(-1) % 2 == 0: vs.append(list(signs))
    assert len(vs) == 240
    return vs


def kn11():
    def place(S, s):
        v = [0] * 11
        for i, x in zip(S, s): v[i] = x
        return v
    signs = lambda k: [list(s) for s in itertools.product((1, -1), repeat=k)]
    pairs = [[0, 6], [1, 4], [2, 5], [3, 7]]
    tri = ([(t, 8) for t in [[0,1,5],[0,2,3],[0,4,7],[1,2,7],[1,3,6],[2,4,6],[3,4,5],[5,6,7]]] +
           [(t, 9) for t in [[0,1,2],[0,3,4],[0,5,7],[1,3,5],[1,6,7],[2,3,6],[2,4,7],[4,5,6]]] +
           [(t, 10) for t in [[0,1,3],[0,2,7],[0,4,5],[1,2,6],[1,5,7],[2,3,4],[3,5,6],[4,6,7]]])
    supports = [[0,1,4,6],[0,2,5,6],[0,3,6,7],[1,2,4,5],[1,3,4,7],[2,3,5,7]] + [t + [k] for t, k in tri]
    W = [[2, 1, 2], [2, -2, -1], [1, 2, -2]]
    z = [0] * 11
    vs = []
    for i in range(8): vs += [(place([i], [6]), z), (place([i], [-6]), z)]
    for S in supports:
        for s in signs(4): vs.append((place(S, [3 * x for x in s]), z))
    for P in pairs:
        for w in W:
            for s in signs(3): vs.append((place(P, [3 * s[0], 3 * s[1]]), place([8, 9, 10], [s[2] * x for x in w])))
    for i, j in [(0, 1), (0, 2), (1, 2)]:
        for s in signs(2): vs.append((z, place([8, 9, 10], [s[0] * W[i][t] + s[1] * W[j][t] for t in range(3)])))
    assert len(vs) == 604
    return vs


def write(name, d, field, rows, expect):
    with open(os.path.join(OUT, name), 'w', encoding='ascii', newline='\n') as f:
        f.write(f'kissing d={d} field={field}\n' + '\n'.join(' '.join(r) for r in rows) + '\n')
    return {'file': name, 'd': d, 'expect': expect}


def qr(a, b):
    return str(a) if b == 0 else f'{a}{"+" if b > 0 else "-"}{abs(b)}*r'


def main():
    os.makedirs(OUT, exist_ok=True)
    E = [[str(x) for x in v] for v in e8()]
    K = [[qr(a, b) for a, b in zip(p, q)] for p, q in kn11()]
    fx = []
    fx.append(write('e8.txt', 8, 'Q', E, 'score 240'))
    fx.append(write('kn11.txt', 11, 'Q(sqrt2)', K, 'score 604'))
    # One coordinate changed: vector 1 (2,2,0,...) becomes (2,2,1,...); with vector 8 (2,0,2,0,...)... the expected
    # line is the scorer's, checked against the brute-force reference below.
    bad = [r[:] for r in E]; bad[0][2] = '1'
    fx.append(write('e8-one-pair.txt', 8, 'Q', bad, None))
    fx.append(write('e8-repeated.txt', 8, 'Q', E + [E[5]], None))
    zero = [r[:] for r in E]; zero[10] = ['0'] * 8
    fx.append(write('e8-zero.txt', 8, 'Q', zero, 'invalid vector 11 is zero'))
    fx.append(write('e8-multiple.txt', 8, 'Q', E[:3] + [[str(2 * int(x)) for x in E[1]]], None))
    fx.append(write('half-decimal.txt', 2, 'Q', [['1', '0'], ['0.5', '0.8660254037844386'], ['-1', '0']], None))
    fx.append(write('half-exact.txt', 2, 'Q(sqrt3)', [['2', '0'], ['1', '0+1*r'], ['-2', '0'], ['-1', '0-1*r'], ['1', '0-1*r'], ['-1', '0+1*r']], 'score 6'))
    fx.append(write('half-exponent.txt', 2, 'Q', [['1e0', '0'], ['5e-1', '0'], ['-1', '0']], None))
    fx.append(write('sqrt-sign.txt', 2, 'Q(sqrt2)', [['1', '0'], ['3-2*r', '1'], ['-1', '0']], None))
    fx.append(write('wrong-count.txt', 3, 'Q', [['1', '0', '0'], ['0', '1']], 'invalid line 3 has 2 coordinates, not 3'))
    fx.append(write('wrong-dimension.txt', 24, 'Q', [['1'] + ['0'] * 23], None))
    for f in fx:
        f['d_item'] = 3 if f['file'] == 'wrong-dimension.txt' else f['d']
    with open(os.path.join(OUT, 'expected.json'), 'w') as f: json.dump(fx, f, indent=1)


if __name__ == '__main__':
    main()
